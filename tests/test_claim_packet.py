"""scripts/claim_packet.py: build problems/<slug>/claim.md from verbatim sections (ORCHESTRATOR §6.0).

The packet is what every §6 verifier role (FIDELITY / STEPS / RECOMPUTE) receives instead of the
solving process, so its sections must be byte-exact copies and its sha256 must be stable.
"""
import hashlib, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
CP = ROOT / "scripts" / "claim_packet.py"

STATEMENT = """# toy

**Slug:** `toy`  
**Source:** Erdős problem #999, https://www.erdosproblems.com/999  
**Source type:** user-supplied via /attack  
**Recorded:** 2026-12-05

## Exact statement (verbatim from source)

Every even integer n > 2 is a sum of two primes.

## Interpretation
Primes may coincide (4 = 2 + 2).

## Notability evidence
(to be filled by lit-checker)
"""

ARGUMENT = """## Argument (full detail, [GAP] markers)
Let n be even, n > 2. Enumerate pairs (p, n - p) for p <= n/2.
[GAP] the general case is not handled; only n <= 1000 was checked, see cert.drat.
"""

PROVED = """## What was actually proved (precise)
The statement of statement.md for all even 4 <= n <= 1000 (a special case).
"""

ATTEMPT_FULL = "# Attempt 01\n\n## Strategy\nbrute force\n\n" + ARGUMENT + "\n" + PROVED + "\n## Confidence\n(none)\n"

COMPUTE = """# Compute report

## What was computed (exact ranges; each definition quoted from the source next to the code object)
Goldbach pairs for every even 4 <= n <= 1000 ("sum of two primes": p + q = n, p, q prime).

## Method, files, commands, runtime per size
`python3 compute/goldbach.py 1000` writes `compute/cert.drat` and `compute/pairs.csv`; 0.2 s.

## Files
- compute/cert.drat
- compute/pairs.csv

## Results (tables)
| n range | checked | failures |
| 4..1000 | 499 | 0 |

## Caveats
none
"""

LIT_CHECK = """PROBLEM: toy
STATUS: OPEN
BEST KNOWN BOUNDS/PARTIAL RESULTS: verified up to 4e18 (Oliveira e Silva, Herzog, Pardi 2014);
  ternary Goldbach is a theorem (Helfgott 2013).
NOVELTY CLASS: classical
"""


HEADINGS = ["Claim", "Argument", "Statement", "Source", "Certificates", "Known range"]
NEXT = r"(?=^## (?:" + "|".join(re.escape(h) for h in HEADINGS) + r")\b|\Z)"


def section(text, heading):
    """Body of claim.md's `## <heading>` section, up to the next of the six packet headings."""
    m = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)" + NEXT, text, re.S | re.M)
    assert m, f"section '{heading}' missing from claim.md:\n{text}"
    return m.group(1)


def verbatim(got, want):
    """Byte-exact copy, allowing only for blank lines at the section boundary."""
    return got.strip("\n") == want.strip("\n")


def scaffold(tmp_path, attempt=ATTEMPT_FULL, compute=None, lit_check=None, certs=()):
    (tmp_path / "ORCHESTRATOR.md").write_text("x")
    pdir = tmp_path / "problems" / "toy"
    (pdir / "attempts").mkdir(parents=True)
    (pdir / "compute").mkdir()
    (pdir / "statement.md").write_text(STATEMENT)
    (pdir / "attempts" / "01.md").write_text(attempt)
    if compute is not None:
        (pdir / "compute" / "report.md").write_text(compute)
    if lit_check is not None:
        (pdir / "lit_check.md").write_text(lit_check)
    for name, body in certs:
        (pdir / "compute" / name).write_bytes(body)
    (tmp_path / "ledger.jsonl").write_text(json.dumps({"slug": "toy", "status": "UNVERIFIED", "t": "2026-12-05"}) + "\n")
    return pdir


def run(args, root, upsert=False):
    cmd = [sys.executable, str(CP), "toy", *args, "--root", str(root)]
    if not upsert:
        cmd.append("--no-upsert")
    return subprocess.run(cmd, capture_output=True, text=True)


def test_six_sections_verbatim_and_stable_sha(tmp_path):
    pdir = scaffold(tmp_path, lit_check=LIT_CHECK)
    r = run(["--attempt", "attempts/01.md", "--type", "THEOREM"], tmp_path)
    assert r.returncode == 0, r.stderr + r.stdout
    claim = pdir / "claim.md"
    assert claim.exists()
    text = claim.read_text()
    heads = [l[3:].strip() for l in text.splitlines() if re.match(r"^## (" + "|".join(HEADINGS) + r")\b", l)]
    assert heads == HEADINGS, heads
    # 1. Claim <- "## What was actually proved", byte-exact
    assert verbatim(section(text, "Claim"), PROVED.split("\n", 1)[1])
    # 2. Argument <- attempt's "## Argument", byte-exact including the [GAP] marker
    assert verbatim(section(text, "Argument"), ARGUMENT.split("\n", 1)[1])
    # 3. Statement <- Exact statement + Interpretation
    st = section(text, "Statement")
    assert "Every even integer n > 2 is a sum of two primes." in st
    assert "Primes may coincide (4 = 2 + 2)." in st
    assert "Notability evidence" not in st and "to be filled" not in st
    # 4. Source <- the statement.md Source line(s) with their URL
    src = section(text, "Source")
    assert "Erdős problem #999" in src and "https://www.erdosproblems.com/999" in src
    assert "Recorded" not in src
    # 5. Certificates: nothing on disk -> empty section allowed
    assert not [l for l in section(text, "Certificates").splitlines() if l.startswith("- ")]
    # 6. Known range <- lit_check BEST KNOWN BOUNDS up to the next ALL-CAPS field
    kr = section(text, "Known range")
    assert "verified up to 4e18" in kr and "Helfgott 2013" in kr
    assert "NOVELTY CLASS" not in kr and "STATUS: OPEN" not in kr
    # the printed hash is the hash of the file, and the build is deterministic
    m = re.search(r"^claim_sha256 ([0-9a-f]{64})$", r.stdout, re.M)
    assert m, r.stdout
    assert m.group(1) == hashlib.sha256(claim.read_bytes()).hexdigest()
    r2 = run(["--attempt", "attempts/01.md", "--type", "THEOREM"], tmp_path)
    assert r2.returncode == 0, r2.stderr
    assert re.search(r"^claim_sha256 ([0-9a-f]{64})$", r2.stdout, re.M).group(1) == m.group(1)
    assert hashlib.sha256(claim.read_bytes()).hexdigest() == m.group(1)
    # --no-upsert: the ledger is untouched
    assert len((tmp_path / "ledger.jsonl").read_text().strip().splitlines()) == 1


def test_known_range_placeholder_without_lit_check(tmp_path):
    scaffold(tmp_path)
    r = run(["--attempt", "attempts/01.md", "--type", "THEOREM"], tmp_path)
    assert r.returncode == 0, r.stderr
    assert section((tmp_path / "problems" / "toy" / "claim.md").read_text(), "Known range").strip() == "(none recorded)"


def test_missing_argument_without_compute_fails(tmp_path):
    attempt = "# Attempt 01\n\n## Strategy\nx\n\n" + PROVED
    scaffold(tmp_path, attempt=attempt)
    r = run(["--attempt", "attempts/01.md", "--type", "THEOREM"], tmp_path)
    assert r.returncode != 0
    assert "Argument" in (r.stderr + r.stdout)
    assert not (tmp_path / "problems" / "toy" / "claim.md").exists()


def test_missing_claim_section_fails(tmp_path):
    attempt = "# Attempt 01\n\n" + ARGUMENT  # no "What was actually proved", no --compute
    scaffold(tmp_path, attempt=attempt)
    r = run(["--attempt", "attempts/01.md", "--type", "THEOREM"], tmp_path)
    assert r.returncode != 0
    assert "What was actually proved" in (r.stderr + r.stdout) or "What was computed" in (r.stderr + r.stdout)


def test_compute_fallback_and_certificates(tmp_path):
    attempt = "# Attempt 01\n\n## Strategy\nsee compute/report.md\n"  # neither Claim nor Argument section
    drat = b"1 2 0\nd 1 2 0\n"
    csv = b"n,p,q\n4,2,2\n"
    pdir = scaffold(tmp_path, attempt=attempt, compute=COMPUTE,
                    certs=[("cert.drat", drat), ("pairs.csv", csv), ("unmentioned.json", b"{}"), ("notes.md", b"x")])
    r = run(["--attempt", "attempts/01.md", "--compute", "compute/report.md", "--type", "COMPUTATION"], tmp_path)
    assert r.returncode == 0, r.stderr + r.stdout
    text = (pdir / "claim.md").read_text()
    # Claim <- "## What was computed"
    assert 'Goldbach pairs for every even 4 <= n <= 1000 ("sum of two primes"' in section(text, "Claim")
    # Argument <- Method + Files + Results, concatenated verbatim; not Caveats
    arg = section(text, "Argument")
    assert "`python3 compute/goldbach.py 1000`" in arg
    assert "- compute/cert.drat" in arg
    assert "| 4..1000 | 499 | 0 |" in arg
    assert "Caveats" not in arg and "none" not in arg.splitlines()
    # Certificates: every mentioned file with an allowed extension, with sha256 and size; unmentioned and .md excluded
    certs = [l for l in section(text, "Certificates").splitlines() if l.startswith("- ")]
    assert len(certs) == 2, certs
    for name, body in (("cert.drat", drat), ("pairs.csv", csv)):
        line = next(l for l in certs if name in l)
        assert re.search(rf"\S*{re.escape(name)} sha256:{hashlib.sha256(body).hexdigest()} size:{len(body)}$", line), line
    assert "unmentioned.json" not in text and "notes.md" not in text


def test_upsert_records_hash_and_type(tmp_path):
    pdir = scaffold(tmp_path)
    r = run(["--attempt", "attempts/01.md", "--type", "THEOREM"], tmp_path, upsert=True)
    assert r.returncode == 0, r.stderr + r.stdout
    lines = (tmp_path / "ledger.jsonl").read_text().strip().splitlines()
    assert len(lines) == 2, lines
    rec = json.loads(lines[-1])
    assert rec["slug"] == "toy"
    assert rec["claim_sha256"] == hashlib.sha256((pdir / "claim.md").read_bytes()).hexdigest()
    assert rec["claim_type"] == "THEOREM"
    assert "attempts/01.md" in rec["note"]
    assert "status" not in rec, "the packet builder never changes a status"
    real = ROOT / "ledger.jsonl"  # absent in a sparse install
    if real.exists():
        assert "claim packet built from attempts/01.md" not in real.read_text(), "must not write the real ledger"
