// vitest global setup: a throwaway Postgres cluster for the function tests (or KOGAION_TEST_DSN, which must name a
// *_ci database because the tests truncate every table). Mirrors tests/api/conftest.py.
import { execFileSync, spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, rmSync } from "node:fs";
import { createServer } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import type { TestProject } from "vitest/node";

declare module "vitest" {
  export interface ProvidedContext { dsn: string }
}

function which(cmd: string): string | null {
  const r = spawnSync("which", [cmd], { encoding: "utf8" });
  return r.status === 0 ? r.stdout.trim() : null;
}

async function freePort(): Promise<number> {
  return new Promise((resolve, reject) => {
    const s = createServer();
    s.listen(0, "127.0.0.1", () => {
      const port = (s.address() as { port: number }).port;
      s.close(() => resolve(port));
    });
    s.on("error", reject);
  });
}

export default async function setup(project: TestProject): Promise<(() => void) | void> {
  const live = process.env.KOGAION_TEST_DSN;
  if (live) {
    const dbname = live.split("?")[0].split("/").at(-1) ?? "";
    if (!dbname.endsWith("_ci")) throw new Error(`KOGAION_TEST_DSN must name a *_ci database, got ${dbname}`);
    project.provide("dsn", live);
    return;
  }
  const initdb = which("initdb"), pgCtl = which("pg_ctl");
  if (!initdb || !pgCtl) throw new Error("postgres binaries (initdb, pg_ctl) not installed; or set KOGAION_TEST_DSN to a *_ci database");
  const dir = mkdtempSync(join(process.env.TMPDIR ?? tmpdir(), "kogaion-pg-"));
  const data = join(dir, "data"), sock = join(dir, "sock");
  mkdirSync(sock);
  execFileSync(initdb, ["-D", data, "-U", "kog", "-A", "trust", "--no-sync"], { stdio: "pipe" });
  const port = await freePort();
  execFileSync(pgCtl, ["-D", data, "-o", `-p ${port} -k ${sock} -F`, "-l", join(dir, "log"), "-w", "start"], { stdio: "pipe" });
  project.provide("dsn", `postgresql://kog@127.0.0.1:${port}/postgres`);
  return () => {
    spawnSync(pgCtl, ["-D", data, "-m", "immediate", "stop"], { stdio: "pipe" });
    rmSync(dir, { recursive: true, force: true });
  };
}
