// A small ustar writer for the tests (gzip-compressed), with the entry kinds the extractor must reject.
import { gzipSync } from "node:zlib";

export type Entry =
  | { name: string; data: Uint8Array | string }
  | { name: string; kind: "dir" | "sym" | "hard" | "chr" | "blk" | "fifo" | "sparse"; target?: string };

const TYPE: Record<string, string> = { file: "0", dir: "5", sym: "2", hard: "1", chr: "3", blk: "4", fifo: "6", sparse: "S" };

function octal(n: number, width: number): Buffer {
  return Buffer.from(n.toString(8).padStart(width - 1, "0") + "\0", "ascii");
}

export function header(name: string, size: number, typeflag: string, linkname = "", magic = "ustar\0", version = "00"): Buffer {
  const h = Buffer.alloc(512);
  h.write(name, 0, 100, "utf8");
  octal(0o644, 8).copy(h, 100);
  octal(0, 8).copy(h, 108);
  octal(0, 8).copy(h, 116);
  octal(size, 12).copy(h, 124);
  octal(0, 12).copy(h, 136);
  h.fill(0x20, 148, 156); // checksum placeholder
  h.write(typeflag, 156, 1, "ascii");
  h.write(linkname, 157, 100, "utf8");
  h.write(magic, 257, 6, "latin1");
  h.write(version, 263, 2, "ascii");
  let sum = 0;
  for (const b of h) sum += b;
  Buffer.from(sum.toString(8).padStart(6, "0") + "\0 ", "ascii").copy(h, 148);
  return h;
}

export function tar(entries: Entry[]): Buffer {
  const parts: Buffer[] = [];
  for (const e of entries) {
    if ("data" in e) {
      const data = typeof e.data === "string" ? Buffer.from(e.data, "utf8") : Buffer.from(e.data);
      parts.push(header(e.name, data.length, TYPE.file), data);
      const rem = data.length % 512;
      if (rem) parts.push(Buffer.alloc(512 - rem));
    } else {
      parts.push(header(e.name, 0, TYPE[e.kind], e.target ?? ""));
    }
  }
  parts.push(Buffer.alloc(1024));
  return Buffer.concat(parts);
}

export function tgz(entries: Entry[]): Buffer {
  return gzipSync(tar(entries));
}

export function tgzFiles(files: Record<string, Uint8Array | string>): Buffer {
  return tgz(Object.entries(files).map(([name, data]) => ({ name, data })));
}
