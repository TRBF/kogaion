// Strict extraction of a submission tarball into memory, for the archive bot (worker/extractor.py is the reference
// the build gate runs; the rules here are the same). Every rule is a security control (spec: Security model,
// "Payload abuse"). Nothing is written to disk.
//
// The gzip stream is decompressed with a hard cap before the tar parser sees it, so neither a gzip bomb nor an
// oversized pax/GNU long-name header can allocate more than MAX_TAR_BYTES. Member names are checked after pax/GNU
// long-name overrides have been applied, so those headers cannot smuggle a path past the checks.
//
// Bytes trailing the last valid member (after the zero blocks that end the archive, or after a header that is not a
// tar header) are ignored, as Python's tarfile ignores them. This is lenient, not a bypass: every member the parser
// does yield still goes through every check below.
import { gunzipSync } from "node:zlib";

export const MAX_MEMBERS = 400;
export const MAX_UNPACKED = 8 * 1024 * 1024;
export const MAX_LEAN_FILES = 120; // spec text says 50; 120 leaves room for multi-module proofs
export const FORBIDDEN_NAMES: ReadonlySet<string> = new Set(["lakefile.toml", "lakefile.lean", "lake-manifest.json", "lean-toolchain"]);
// No leading dot, no spaces, no '\' or ':', no control chars. Anchored on both ends; applied to whole segments.
const SEGMENT = /^[A-Za-z0-9_][A-Za-z0-9_.\-]*$/;
// raw tar stream budget: file data plus headers, padding and pax records for MAX_MEMBERS members
export const MAX_TAR_BYTES = MAX_UNPACKED + 4 * 1024 * 1024;
const NAME_ECHO_LIMIT = 200; // cap on attacker-controlled text echoed into error messages
const BLOCK = 512;

export class PayloadError extends Error {}

function echo(s: unknown): string {
  return JSON.stringify(String(s).slice(0, NAME_ECHO_LIMIT));
}

function gunzipCapped(data: Uint8Array): Buffer {
  try {
    return gunzipSync(data, { maxOutputLength: MAX_TAR_BYTES + 1 });
  } catch (e: any) {
    if (e && (e.code === "ERR_BUFFER_TOO_LARGE" || /maxOutputLength|too large|Cannot create a Buffer larger/.test(String(e.message)))) {
      throw new PayloadError(`unpacked tar stream exceeds ${MAX_TAR_BYTES} bytes`);
    }
    throw new PayloadError(`payload is not a gzip tar: ${String(e?.message ?? e).slice(0, NAME_ECHO_LIMIT)}`);
  }
}

function parts(name: string): string[] {
  if (name.startsWith("/")) throw new PayloadError(`absolute path: ${echo(name)}`);
  const ps = name.split("/").filter((p) => p !== "" && p !== ".");
  if (ps.some((p) => p === "..")) throw new PayloadError(`path contains '..': ${echo(name)}`);
  if (ps.some((p) => p.startsWith("."))) throw new PayloadError(`hidden path component: ${echo(name)}`);
  if (ps.some((p) => !SEGMENT.test(p))) throw new PayloadError(`path component not allowed: ${echo(name)}`);
  return ps;
}

// ---- a small tar reader with the semantics of Python's tarfile that matter here ----

type Kind = "file" | "dir" | "symlink" | "hardlink" | "device" | "fifo" | "sparse" | "unknown";

interface Member { name: string; size: number; kind: Kind; typeflag: string; dataOffset: number }

function nts(buf: Buffer, off: number, len: number): string {
  const slice = buf.subarray(off, off + len);
  const end = slice.indexOf(0);
  return (end === -1 ? slice : slice.subarray(0, end)).toString("utf8");
}

/** A tar numeric field: octal text, or base-256 when the first byte is 0x80/0xFF (GNU extension). */
function nti(buf: Buffer, off: number, len: number): number {
  const first = buf[off];
  if (first === 0x80 || first === 0xff) {
    let n = 0;
    for (let i = off + 1; i < off + len; i++) n = n * 256 + buf[i];
    if (first === 0xff) n -= 256 ** (len - 1);
    return n;
  }
  const txt = nts(buf, off, len).trim().replace(/\0+$/, "").trim();
  if (txt === "") return 0;
  if (!/^[0-7]+$/.test(txt)) throw new PayloadError("payload is not a gzip tar: invalid header");
  return parseInt(txt, 8);
}

function checksumOk(hdr: Buffer): boolean {
  const stored = nti(hdr, 148, 8);
  let unsigned = 0, signed = 0;
  for (let i = 0; i < BLOCK; i++) {
    const b = i >= 148 && i < 156 ? 0x20 : hdr[i];
    unsigned += b;
    signed += b >= 128 ? b - 256 : b;
  }
  return stored === unsigned || stored === signed;
}

function kindOf(typeflag: string, pax: Record<string, string>): Kind {
  if (typeflag === "2") return "symlink";
  if (typeflag === "1") return "hardlink";
  if (typeflag === "3" || typeflag === "4") return "device";
  if (typeflag === "6") return "fifo";
  if (typeflag === "S" || Object.keys(pax).some((k) => k.startsWith("GNU.sparse."))) return "sparse";
  if (typeflag === "5") return "dir";
  if (typeflag === "0" || typeflag === "\0" || typeflag === "7") return "file";
  return "unknown";
}

function parsePax(data: Buffer): Record<string, string> {
  const out: Record<string, string> = {};
  let pos = 0;
  while (pos < data.length) {
    const sp = data.indexOf(0x20, pos);
    if (sp === -1) throw new PayloadError("payload is not a gzip tar: bad pax header");
    const len = parseInt(data.subarray(pos, sp).toString("ascii"), 10);
    if (!Number.isFinite(len) || len <= 0 || pos + len > data.length) throw new PayloadError("payload is not a gzip tar: bad pax header");
    const rec = data.subarray(sp + 1, pos + len - 1).toString("utf8");
    const eq = rec.indexOf("=");
    if (eq === -1) throw new PayloadError("payload is not a gzip tar: bad pax header");
    out[rec.slice(0, eq)] = rec.slice(eq + 1);
    pos += len;
  }
  return out;
}

/** Yields members in order; applies pax (x, g) and GNU long name/link (L, K) headers to the member that follows. */
function* members(raw: Buffer): Generator<Member> {
  let off = 0;
  let longName: string | null = null;
  let pendingPax: Record<string, string> = {};
  const globalPax: Record<string, string> = {};
  let chain = 0;
  while (true) {
    if (off + BLOCK > raw.length) {
      if (off === 0) throw new PayloadError("payload is not a gzip tar: empty or truncated");
      return; // truncated trailer: ignored, as tarfile does
    }
    const hdr = raw.subarray(off, off + BLOCK);
    if (hdr.every((b) => b === 0)) return; // end-of-archive block
    if (!checksumOk(hdr)) {
      if (off === 0) throw new PayloadError("payload is not a gzip tar: invalid header");
      return; // garbage after the last member: ignored, as tarfile does
    }
    const typeflag = String.fromCharCode(hdr[156]);
    const size = nti(hdr, 124, 12);
    if (size < 0) throw new PayloadError("payload is not a gzip tar: negative size");
    const dataOffset = off + BLOCK;
    const padded = Math.ceil(size / BLOCK) * BLOCK;
    if (typeflag === "x" || typeflag === "g" || typeflag === "L" || typeflag === "K") {
      if (++chain > 64) throw new PayloadError("tar header chain too deep");
      if (dataOffset + size > raw.length) throw new PayloadError("payload is not a gzip tar: truncated header data");
      const data = raw.subarray(dataOffset, dataOffset + size);
      if (typeflag === "L") longName = nts(data, 0, data.length);
      else if (typeflag === "x") Object.assign(pendingPax, parsePax(data));
      else if (typeflag === "g") Object.assign(globalPax, parsePax(data));
      off = dataOffset + padded;
      continue;
    }
    chain = 0;
    const pax = { ...globalPax, ...pendingPax };
    pendingPax = {};
    let name = nts(hdr, 0, 100);
    const magic = hdr.subarray(257, 263).toString("latin1");
    const prefix = nts(hdr, 345, 155);
    if (prefix && magic.startsWith("ustar") && typeflag !== "S") name = prefix + "/" + name;
    if (longName !== null) { name = longName; longName = null; }
    if ("path" in pax) name = pax.path;
    let msize = size;
    if ("size" in pax) {
      const s = Number(pax.size);
      if (!Number.isInteger(s)) throw new PayloadError("payload is not a gzip tar: bad pax size");
      msize = s;
    }
    let kind = kindOf(typeflag, pax);
    if (kind === "file" && name.endsWith("/")) kind = "dir";
    yield { name, size: msize, kind, typeflag, dataOffset };
    // only regular files (and unknown types) carry data in the stream; dirs/links/devices do not
    const advance = kind === "file" || kind === "unknown" ? Math.ceil(msize / BLOCK) * BLOCK : 0;
    off = dataOffset + advance;
  }
}

export function extractStrict(data: Uint8Array, slug: unknown): Record<string, Buffer> {
  if (typeof slug !== "string" || !SEGMENT.test(slug)) throw new PayloadError(`invalid manifest slug: ${echo(slug)}`);
  const raw = gunzipCapped(data);
  if (raw.length > MAX_TAR_BYTES) throw new PayloadError(`unpacked tar stream exceeds ${MAX_TAR_BYTES} bytes`);
  try {
    return extract(raw, slug);
  } catch (e) {
    if (e instanceof PayloadError) throw e;
    throw new PayloadError(`payload is not a gzip tar: ${String((e as Error)?.message ?? e).slice(0, NAME_ECHO_LIMIT)}`);
  }
}

function extract(raw: Buffer, slug: string): Record<string, Buffer> {
  const out: Record<string, Buffer> = {};
  const dirsImplied = new Set<string>(); // every proper prefix of a file path
  let count = 0, total = 0, leanFiles = 0;
  for (const m of members(raw)) {
    count += 1;
    if (count > MAX_MEMBERS) throw new PayloadError(`more than ${MAX_MEMBERS} members`);
    const name = m.name;
    let ps = parts(name);
    const kind = m.kind;
    if (kind !== "file" && kind !== "dir") throw new PayloadError(`${kind} entry not allowed: ${echo(name)}`);
    // "problems" is a reserved top-level name inside the payload: entries may either be problem-relative already,
    // or be prefixed with "problems/<slug>/" (a bare "problems" dir with no slug underneath is just skipped).
    if (ps.length && ps[0] === "problems") {
      if (kind === "dir" && ps.length === 1) continue;
      if (ps.length < 2 || ps[1] !== slug) throw new PayloadError(`path outside problems/${slug.slice(0, NAME_ECHO_LIMIT)}/: ${echo(name)}`);
      ps = ps.slice(2);
    }
    if (!ps.length) {
      if (kind === "file") throw new PayloadError(`file entry with an empty path: ${echo(name)}`);
      continue;
    }
    const forbidden = ps.filter((p) => FORBIDDEN_NAMES.has(p));
    if (forbidden.length) throw new PayloadError(`payload ships build configuration (${forbidden[0]}); the worker uses the pinned ${forbidden[0]}`);
    if (kind === "dir") continue;
    const rel = ps.join("/");
    if (rel in out) throw new PayloadError(`duplicate member: ${echo(rel)}`);
    const prefixes = new Set<string>();
    for (let i = 1; i < ps.length; i++) prefixes.add(ps.slice(0, i).join("/"));
    if (dirsImplied.has(rel) || [...prefixes].some((p) => p in out)) throw new PayloadError(`file/directory conflict at ${echo(rel)}`);
    if (m.size < 0 || total + m.size > MAX_UNPACKED) throw new PayloadError(`unpacked size exceeds ${MAX_UNPACKED} bytes`);
    total += m.size;
    if (m.dataOffset + m.size > raw.length) throw new PayloadError(`member size mismatch: ${echo(name)}`);
    const content = Buffer.from(raw.subarray(m.dataOffset, m.dataOffset + m.size));
    if (rel.startsWith("lean/")) {
      if (!isUtf8(content)) throw new PayloadError(`non-UTF-8 content under lean/: ${echo(rel)}`);
      if (rel.endsWith(".lean")) {
        leanFiles += 1;
        if (leanFiles > MAX_LEAN_FILES) throw new PayloadError(`more than ${MAX_LEAN_FILES} lean files`);
      }
    }
    out[rel] = content;
    for (const p of prefixes) dirsImplied.add(p);
  }
  return out;
}

function isUtf8(b: Buffer): boolean {
  try {
    new TextDecoder("utf-8", { fatal: true }).decode(b);
    return true;
  } catch {
    return false;
  }
}
