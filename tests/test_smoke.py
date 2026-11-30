import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_ledger_loads():
    sys.path.insert(0, str(ROOT / "scripts"))
    import ledger
    recs = ledger.load()
    assert "lattice-sensitivity-zd-colorings" in recs
    assert recs["lattice-sensitivity-zd-colorings"]["status"] == "SOLVED_FORMAL"


def test_no_absolute_machine_paths():
    bad = []
    skip_parts = {".lake", "gap", "cadical", "kissat", "drat-trim", "nauty2_8_9", "__pycache__", "superpowers"}
    for sub in [".claude", "scripts", "docs", "tools"]:
        base = ROOT / sub
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if not p.is_file() or p.suffix not in {".md", ".py", ".sh"}:
                continue
            if skip_parts & set(p.relative_to(ROOT).parts):
                continue
            txt = p.read_text(errors="ignore")
            if "/data/code/" in txt or "/home/trbf" in txt:
                bad.append(str(p.relative_to(ROOT)))
    for name in ["ORCHESTRATOR.md", "README.md", "CLAUDE.md"]:
        p = ROOT / name
        if p.exists():
            txt = p.read_text(errors="ignore")
            if "/data/code/" in txt or "/home/trbf" in txt:
                bad.append(name)
    assert bad == [], f"absolute machine paths in: {bad}"
