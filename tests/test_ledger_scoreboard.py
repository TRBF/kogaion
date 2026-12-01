import pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_scoreboard_lists_results():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "ledger.py"), "scoreboard"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "| status | problem |" in r.stdout
    assert "lattice-sensitivity-zd-colorings" in r.stdout
    assert "CANDIDATE" not in r.stdout and "OPEN |" not in r.stdout


def test_readme_markers_updated(tmp_path):
    sys.path.insert(0, str(ROOT / "scripts"))
    import ledger
    readme = tmp_path / "README.md"
    readme.write_text("head\n<!-- scoreboard:start -->\nSTALE_PLACEHOLDER_ROW\n<!-- scoreboard:end -->\ntail\n")
    ledger.update_readme(str(readme))
    txt = readme.read_text()
    assert "STALE_PLACEHOLDER_ROW" not in txt
    assert "lattice-sensitivity-zd-colorings" in txt
    assert txt.startswith("head\n<!-- scoreboard:start -->\n") and txt.endswith("<!-- scoreboard:end -->\ntail\n")


def test_export_site_json(tmp_path):
    import json
    sys.path.insert(0, str(ROOT / "scripts"))
    import ledger
    out = tmp_path / "ledger.json"
    ledger.export_site(path=str(out))
    d = json.loads(out.read_text())
    assert d["counts"]["SOLVED_FORMAL"] >= 1
    slugs = [p["slug"] for p in d["problems"]]
    n_formal = d["counts"]["SOLVED_FORMAL"]
    assert all(p["status"] == "SOLVED_FORMAL" for p in d["problems"][:n_formal])  # SOLVED_FORMAL sorts first
    assert "lattice-sensitivity-zd-colorings" in slugs[:n_formal]
    p = next(p for p in d["problems"] if p["slug"] == "rectangle-free-grid-5-coloring")
    assert p["statement"].startswith("Consider a $k$-coloring")
    assert p["N"] == 3.0 and isinstance(p["history"], list) and p["history"]
