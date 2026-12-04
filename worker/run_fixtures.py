#!/usr/bin/env python3
"""Adversarial and positive fixture suite for the worker. Runs the same `process()` as the runner, no API involved.
On a machine with podman and the deps mount (the worker host): `python3 -m worker.run_fixtures [--only NAME] [--write-results]`.
Needs KOGAION_LEAN_ROOT and KOGAION_DEPS_DIR (and the optional names) in the environment; KOGAION_API_URL/KEY may be dummies.
Fixture layout and schema: worker/fixtures/README.md. Standard library only."""
import argparse, fnmatch, glob, gzip, hashlib, importlib.util, io, json, os, subprocess, sys, tarfile, time, uuid
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from worker.config import from_env  # noqa: E402
from worker.pipeline import InfraError, Job, process  # noqa: E402

FIXTURES = ROOT / "worker" / "fixtures"

@dataclass
class Fixture:
    name: str
    dir: Path
    manifest: dict
    expect: dict
    stage: str
    spec: dict

def load_fixtures(root: Path | None = None) -> list[Fixture]:
    root = FIXTURES if root is None else root
    out = []
    for p in sorted(root.glob("*/fixture.json")):
        spec = json.loads(p.read_text(encoding="utf-8"))
        out.append(Fixture(p.parent.name, p.parent, spec["manifest"], spec["expect"], spec.get("stage", "sandbox"), spec))
    return out

def pack(members) -> bytes:
    """Deterministic gzip tar: fixed mtimes, owners and modes, gzip header mtime 0, no file name in the gzip header.
    `members` is an iterable of TarInfo objects or (name, bytes) pairs, written in the given order."""
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", fileobj=buf, mode="wb", mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as t:
            for m in members:
                if isinstance(m, tarfile.TarInfo):
                    m.mtime, m.uid, m.gid, m.uname, m.gname = 0, 0, 0, "", ""
                    t.addfile(m)
                    continue
                name, data = m
                ti = tarfile.TarInfo(name)
                ti.size, ti.mtime, ti.mode, ti.uid, ti.gid, ti.uname, ti.gname = len(data), 0, 0o644, 0, 0, "", ""
                t.addfile(ti, io.BytesIO(data))
    return buf.getvalue()

def build_payload(fx: Fixture, repo_root: Path = ROOT) -> bytes:
    if "builder" in fx.spec:
        spec = importlib.util.spec_from_file_location(f"fixture_{fx.name}", fx.dir / fx.spec["builder"])
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.build()
    files = {}
    pdir = fx.dir / fx.spec.get("payload", "payload")
    if pdir.is_dir():
        for f in sorted(pdir.rglob("*")):
            if f.is_file():
                files[f.relative_to(pdir).as_posix()] = f.read_bytes()
    for src in fx.spec.get("sources", []):
        paths = sorted(glob.glob(str(repo_root / src["glob"]), recursive=True))
        if not paths:
            raise FileNotFoundError(f"{fx.name}: source glob {src['glob']!r} matches nothing")
        excl = src.get("exclude", [])
        for path in paths:
            if any(fnmatch.fnmatchcase(os.path.basename(path), pat) for pat in excl):
                continue
            rel = Path(os.path.relpath(path, repo_root)).as_posix()
            if not rel.startswith(src["strip"]):
                raise ValueError(f"{fx.name}: {rel} does not start with {src['strip']!r}")
            files[src["prefix"] + rel[len(src["strip"]):]] = Path(path).read_bytes()
    return pack(sorted(files.items()))

def fixture_job(fx: Fixture, payload: bytes) -> Job:
    sid = str(uuid.uuid5(uuid.NAMESPACE_URL, "kogaion-fixture:" + fx.name))
    return Job(sid, "fixture", fx.manifest, payload, hashlib.sha256(payload).hexdigest(), "fixture-lease")

def expected(fx: Fixture) -> str:
    e = fx.expect
    return e["build_verdict"] if "build_verdict" in e else " or ".join(e["build_verdict_in"])

def check_expect(fx: Fixture, r) -> list[str]:
    """Empty list = the result is what the fixture expects."""
    e, bad = fx.expect, []
    if "build_verdict" in e and r.build_verdict != e["build_verdict"]:
        bad.append(f"verdict {r.build_verdict} != {e['build_verdict']}")
    if "build_verdict_in" in e and r.build_verdict not in e["build_verdict_in"]:
        bad.append(f"verdict {r.build_verdict} not in {e['build_verdict_in']}")
    if e.get("not_pass") and r.build_verdict == "pass":
        bad.append("verdict is pass")
    if "axioms" in e and sorted(r.axioms) != sorted(e["axioms"]):
        bad.append(f"axioms {sorted(r.axioms)} != {sorted(e['axioms'])}")
    if "checked_statement_contains" in e and e["checked_statement_contains"] not in r.checked_statement:
        bad.append(f"checked_statement lacks {e['checked_statement_contains']!r}")
    if "log_contains" in e and e["log_contains"] not in r.log:
        bad.append(f"log lacks {e['log_contains']!r}")
    if "log_contains_any" in e and not any(x in r.log for x in e["log_contains_any"]):
        bad.append(f"log lacks any of {e['log_contains_any']!r}")
    return bad

def worker_commit() -> str:
    """`git rev-parse HEAD` of the worker checkout, best effort."""
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10)
        return out.stdout.strip() if out.returncode == 0 and out.stdout.strip() else "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"

def deps_listing_sha256(deps_dir: Path) -> str:
    """sha256 over the sorted `relative/path size` lines of every file under the deps dir: identifies which
    toolchain/packages/lean4checker tree the run used. Best effort."""
    lines = []
    for dirpath, dirnames, filenames in os.walk(deps_dir):
        dirnames.sort()
        for n in filenames:
            full = os.path.join(dirpath, n)
            try:
                size = os.lstat(full).st_size
            except OSError:
                size = -1
            lines.append(f"{os.path.relpath(full, deps_dir)} {size}")
    return hashlib.sha256("\n".join(sorted(lines)).encode()).hexdigest()

def main(argv=None, exec_fn=None) -> int:
    """`exec_fn` is for tests (a fake podman); None means the real one."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", metavar="NAME", help="run only this fixture")
    ap.add_argument("--write-results", action="store_true", help="write worker/fixtures/RESULTS.md")
    a = ap.parse_args(argv)
    env = {**os.environ}
    env.setdefault("KOGAION_API_URL", "http://unused")
    env.setdefault("KOGAION_WORKER_KEY", "unused")
    cfg = from_env(env)
    cfg.job_dir.mkdir(parents=True, exist_ok=True)
    fixtures = [fx for fx in load_fixtures(FIXTURES) if not a.only or fx.name == a.only]
    if a.only and not fixtures:
        print(f"no fixture named {a.only!r}", file=sys.stderr)
        return 2
    rows, failed = [], 0
    for fx in fixtures:
        t0 = time.time()
        try:
            job = fixture_job(fx, build_payload(fx))
            r = process(job, cfg) if exec_fn is None else process(job, cfg, exec_fn=exec_fn)
        except InfraError as e:   # not the fixture's verdict: record it, count it as a mismatch, run the rest
            failed += 1
            rows.append((fx.name, fx.stage, expected(fx), "infra", f"{time.time() - t0:.0f}s", f"infra: {e}"[:300].replace("|", "/").replace("\n", " ")))
            print(f"{fx.name:32} {fx.stage:8} {'infra':22} {rows[-1][4]:>6}  infra: {e}", flush=True)
            continue
        problems = check_expect(fx, r)
        if fx.name == "fail_eval_write_deps" and (cfg.deps_dir / "pwned").exists():
            problems.append("/deps/pwned exists: the read-only mount did not hold")
        failed += bool(problems)
        status = "ok" if not problems else "; ".join(problems).replace("|", "/")
        rows.append((fx.name, fx.stage, expected(fx), r.build_verdict, f"{time.time() - t0:.0f}s", status))
        print(f"{fx.name:32} {fx.stage:8} {r.build_verdict:22} {rows[-1][4]:>6}  {status}", flush=True)
        if problems:
            print("  --- log tail ---\n" + "\n".join("  " + l for l in r.log.splitlines()[-25:]), flush=True)
    if a.write_results:
        from worker.config import read_pins, toolchain_string
        md = ["# Worker fixture results", "",
              f"Date: {time.strftime('%Y-%m-%d')}. Toolchain: {toolchain_string(read_pins(cfg.lean_root))}.", "",
              f"Worker commit: `{worker_commit()}`. Image: `{cfg.podman_image}`. "
              f"Deps listing sha256: `{deps_listing_sha256(cfg.deps_dir)}` (sorted `path size` lines under {cfg.deps_dir}).", "",
              "| fixture | stage | expected | actual | time | result |", "|---|---|---|---|---|---|"]
        md += [f"| {n} | {s} | `{e}` | `{v}` | {t} | {res} |" for n, s, e, v, t, res in rows]
        out = FIXTURES / "RESULTS.md"
        out.write_text("\n".join(md) + "\n", encoding="utf-8")
        print(f"wrote {out}")
    print(f"{len(rows) - failed}/{len(rows)} fixtures as expected")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
