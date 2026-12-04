import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_ledger_loads():
    sys.path.insert(0, str(ROOT / "scripts"))
    import ledger
    recs = ledger.load()
    # a shared-ledger verdict may lower a local status (last ledger line wins), so pin a stable formal result
    assert "ctln-proper-sources-die" in recs
    assert recs["ctln-proper-sources-die"]["status"] == "SOLVED_FORMAL"


def test_no_absolute_machine_paths():
    import subprocess

    bad = []
    skip_parts = {".lake", "gap", "cadical", "kissat", "drat-trim", "nauty2_8_9", "__pycache__", "superpowers"}
    for sub in ["plugin", "gemini-plugin", "scripts", "docs", "tools"]:
        base = ROOT / sub
        if not base.exists():
            continue
        result = subprocess.run(
            ["git", "ls-files", "-z"],
            cwd=base,
            capture_output=True,
            check=True,
            text=True
        )
        tracked_files = [f for f in result.stdout.split('\0') if f]
        for file_str in tracked_files:
            p = base / file_str
            if not p.is_file() or p.suffix not in {".md", ".py", ".sh"}:
                continue
            if skip_parts & set(p.relative_to(ROOT).parts):
                continue
            txt = p.read_text(errors="ignore")
            if "/data/code/" in txt or "/home/trbf" in txt:
                bad.append(str(p.relative_to(ROOT)))
    for name in ["ORCHESTRATOR.md", "README.md", "CLAUDE.md", "GEMINI.md"]:
        p = ROOT / name
        if p.exists():
            txt = p.read_text(errors="ignore")
            if "/data/code/" in txt or "/home/trbf" in txt:
                bad.append(name)
    assert bad == [], f"absolute machine paths in: {bad}"
