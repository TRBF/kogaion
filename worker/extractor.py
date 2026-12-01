"""Strict extraction of a submission tarball into memory. Every rule here is a security control
(spec: Security model, "Payload abuse"). Standard library only; nothing is written to disk.

The gzip stream is decompressed with a hard cap *before* tarfile sees it, so neither a gzip bomb
nor an oversized pax/GNU long-name header (which tarfile would read whole into memory) can
allocate more than MAX_TAR_BYTES. Member names are checked after tarfile has applied pax/GNU
long-name overrides, so those headers cannot smuggle a path past the checks.

Bytes trailing the last valid tar member (i.e. after the two zero blocks that end the archive,
still inside the MAX_TAR_BYTES-capped stream) are silently ignored by tarfile. This is lenient,
not a bypass: every member tarfile *does* yield still goes through every check below."""
import gzip, io, re, tarfile, zlib

MAX_MEMBERS = 400
MAX_UNPACKED = 8 * 1024 * 1024
MAX_LEAN_FILES = 120   # spec text says 50; the hypercube fixture's import closure is 60 modules (CertK* excluded); 120 is headroom
FORBIDDEN_NAMES = {"lakefile.toml", "lakefile.lean", "lake-manifest.json", "lean-toolchain"}
# No leading dot, no spaces, no '\' or ':', no control chars. Always use fullmatch (never match):
# with match(), '$' matches just before a trailing '\n', so "foo\n" would wrongly pass as "foo".
SEGMENT = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.\-]*")
# raw tar stream budget: file data plus headers, padding and pax records for MAX_MEMBERS members
MAX_TAR_BYTES = MAX_UNPACKED + 4 * 1024 * 1024
_CHUNK = 64 * 1024
_NAME_ECHO_LIMIT = 200   # cap on attacker-controlled text echoed into error messages

class PayloadError(Exception):
    pass

def _echo(s) -> str:
    """repr() of s, truncated so a pathological (e.g. multi-MB pax-overridden) name or slug
    can't blow up an error message."""
    return repr(str(s)[:_NAME_ECHO_LIMIT])

def _kind(m: tarfile.TarInfo) -> str:
    if m.issym(): return "symlink"
    if m.islnk(): return "hardlink"
    if m.ischr() or m.isblk(): return "device"
    if m.isfifo(): return "fifo"
    if m.issparse(): return "sparse"
    if m.isdir(): return "dir"
    if m.isfile(): return "file"
    return "unknown"

def _gunzip_capped(data: bytes) -> bytes:
    out = bytearray()
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(data), mode="rb") as gz:
            while True:
                chunk = gz.read(_CHUNK)
                if not chunk:
                    break
                out += chunk
                if len(out) > MAX_TAR_BYTES:
                    raise PayloadError(f"unpacked tar stream exceeds {MAX_TAR_BYTES} bytes")
    except (OSError, EOFError, zlib.error, ValueError) as e:
        raise PayloadError(f"payload is not a gzip tar: {str(e)[:_NAME_ECHO_LIMIT]}")
    return bytes(out)

def _parts(name: str) -> list[str]:
    if name.startswith("/"):
        raise PayloadError(f"absolute path: {_echo(name)}")
    parts = [p for p in name.split("/") if p not in ("", ".")]
    if any(p == ".." for p in parts):
        raise PayloadError(f"path contains '..': {_echo(name)}")
    if any(p.startswith(".") for p in parts):
        raise PayloadError(f"hidden path component: {_echo(name)}")
    if any(not SEGMENT.fullmatch(p) for p in parts):
        raise PayloadError(f"path component not allowed: {_echo(name)}")
    return parts

def extract_strict(data: bytes, slug: str) -> dict[str, bytes]:
    if not isinstance(slug, str) or not SEGMENT.fullmatch(slug):
        raise PayloadError(f"invalid manifest slug: {_echo(slug)}")
    raw = _gunzip_capped(data)
    try:
        return _extract(raw, slug)
    except (tarfile.TarError, EOFError, OSError, zlib.error, ValueError, UnicodeError) as e:
        raise PayloadError(f"payload is not a gzip tar: {str(e)[:_NAME_ECHO_LIMIT]}")
    except (RecursionError, MemoryError):
        # a long chain of GNU long-name / pax 'x' headers makes tarfile's header resolution
        # recurse once per header (TarInfo._proc_gnulong / _proc_pax calls _fromtarfile
        # recursively); a long enough chain exceeds the interpreter's recursion limit well
        # before MAX_TAR_BYTES is reached.
        raise PayloadError("tar header chain too deep")

def _extract(raw: bytes, slug: str) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    dirs_implied: set[str] = set()   # every proper prefix of a file path
    members = total = lean_files = 0
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as tar:
        for m in tar:
            members += 1
            if members > MAX_MEMBERS:
                raise PayloadError(f"more than {MAX_MEMBERS} members")
            name = m.name
            parts = _parts(name)
            kind = _kind(m)
            if kind not in ("file", "dir"):
                raise PayloadError(f"{kind} entry not allowed: {_echo(name)}")
            # "problems" is a reserved top-level name inside the payload: entries may either be
            # problem-relative already, or be prefixed with "problems/<slug>/" (a bare "problems"
            # dir with no slug underneath is just skipped below, not an error).
            if parts and parts[0] == "problems":
                if kind == "dir" and len(parts) == 1:
                    continue
                if len(parts) < 2 or parts[1] != slug:
                    raise PayloadError(f"path outside problems/{slug[:_NAME_ECHO_LIMIT]}/: {_echo(name)}")
                parts = parts[2:]
            if not parts:
                if kind == "file":
                    raise PayloadError(f"file entry with an empty path: {_echo(name)}")
                continue
            forbidden = [p for p in parts if p in FORBIDDEN_NAMES]
            if forbidden:
                raise PayloadError(f"payload ships build configuration ({forbidden[0]}); the worker uses the pinned {forbidden[0]}")
            if kind == "dir":
                continue
            rel = "/".join(parts)
            if rel in out:
                raise PayloadError(f"duplicate member: {_echo(rel)}")
            prefixes = {"/".join(parts[:i]) for i in range(1, len(parts))}
            if rel in dirs_implied or prefixes & out.keys():
                raise PayloadError(f"file/directory conflict at {_echo(rel)}")
            if m.size < 0 or total + m.size > MAX_UNPACKED:
                raise PayloadError(f"unpacked size exceeds {MAX_UNPACKED} bytes")
            total += m.size
            f = tar.extractfile(m)
            content = f.read(m.size + 1) if f else b""
            if len(content) != m.size:
                raise PayloadError(f"member size mismatch: {_echo(name)}")
            if rel.startswith("lean/"):
                try:
                    content.decode("utf-8")
                except UnicodeDecodeError:
                    raise PayloadError(f"non-UTF-8 content under lean/: {_echo(rel)}")
                if rel.endswith(".lean"):
                    lean_files += 1
                    if lean_files > MAX_LEAN_FILES:
                        raise PayloadError(f"more than {MAX_LEAN_FILES} lean files")
            out[rel] = content
            dirs_implied |= prefixes
    return out
