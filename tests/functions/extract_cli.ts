// Test helper: run the TypeScript extractor on a gzip tarball from stdin and print the outcome as JSON, so
// tests/worker/test_extractor_parity.py can compare it with the Python reference (worker/extractor.py) on the same inputs.
//   node tests/functions/extract_cli.ts <slug> < payload.tgz
import { readFileSync } from "node:fs";
import { PayloadError, extractStrict } from "../../functions/api/extractor.ts";

const slug = process.argv[2] ?? "";
const data = readFileSync(0);
try {
  const files = extractStrict(data, slug);
  const out: Record<string, string> = {};
  for (const [k, v] of Object.entries(files)) out[k] = Buffer.from(v).toString("base64");
  process.stdout.write(JSON.stringify({ ok: true, files: out }));
} catch (e) {
  if (e instanceof PayloadError) process.stdout.write(JSON.stringify({ ok: false, error: e.message }));
  else { process.stdout.write(JSON.stringify({ ok: false, crash: String((e as Error)?.stack ?? e) })); process.exitCode = 3; }
}
