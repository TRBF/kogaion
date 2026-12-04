#!/usr/bin/env python3
"""Build the frozen claim packet problems/<slug>/claim.md that every §6 verifier works from.

Usage:
  claim_packet.py <slug> --attempt attempts/<NN>.md [--compute compute/report.md]
                  --type COMPUTATION|THEOREM [--no-upsert] [--root DIR]
  (a pure computation with no attempts/ file may pass --compute alone)

The packet is assembled from sections COPIED VERBATIM out of files the solver, computer,
scout and lit-checker wrote; the orchestrator never rewrites a claim. A section is the text
from a line starting with `## <prefix>` up to the next `## ` line. claim.md has exactly six
sections:

  ## Claim         <- attempt `## What was actually proved`, else (with --compute) report `## What was computed`
  ## Argument      <- attempt `## Argument`, else (with --compute) report `## Method` + `## Files` + `## Results`
  ## Statement     <- statement.md `## Exact statement` and, if present, `## Interpretation`
  ## Source        <- statement.md lines starting with the word Source (`**Source:**`, `- **Source`, ...) plus their URLs
  ## Certificates  <- `- <path> sha256:<hex> size:<bytes>` for every compute/ file with a certificate
                      extension (.drat .lrat .cnf .json .txt.gz .csv) that the attempt or report names;
                      may be empty (lint reads emptiness to decide whether RECOMPUTE is required for a THEOREM)
  ## Known range   <- lit_check.md field `BEST KNOWN BOUNDS ...` up to the next ALL-CAPS field, or `(none recorded)`

Copied bodies are byte-exact (only trailing newlines are normalised); headings inside a copied
block are demoted one level so the packet's `## ` headings are exactly the six above. Output is
deterministic, so the sha256 printed as `claim_sha256 <hex>` identifies the claim: a verifier
report whose header carries a different hash is void (ORCHESTRATOR §6.0). Unless --no-upsert,
the ledger record gets `claim_sha256`, `claim_type` and a note. Exit 2 on a missing section.
"""
import argparse, hashlib, os, re, sys

CERT_EXT = (".drat", ".lrat", ".cnf", ".json", ".txt.gz", ".csv")
URL = re.compile(r"https?://[^\s)>\]]+")
SOURCE_LINE = re.compile(r"^(?:- )?\**Source")  # `**Source:**`, `- **Source`, `Source:` ...
# an ALL-CAPS lit_check field: leading `#`/`*` stripped, then >=2 words of capitals/digits/punctuation
# with at least one word of three capitals, up to a colon or end of line; `- item` lines never match.
CAPS_FIELD = re.compile(r"^[#*\s]*(?=(?:[^a-z:\n]*\b[A-Z]{3,}\b))[A-Z][A-Z0-9 ,/&'()_\-]*(?::|\*|\s*$)")


def die(msg):
    print(f"claim_packet: {msg}", file=sys.stderr)
    sys.exit(2)


def section(text, prefix):
    """Body of the first section whose heading line starts with `## <prefix>`; (heading, body) or None."""
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith("## " + prefix):
            body = []
            for nxt in lines[i + 1:]:
                if nxt.startswith("## "):
                    break
                body.append(nxt)
            return line.rstrip("\n"), "".join(body)
    return None


def block(body):
    return body.rstrip("\n") + "\n\n"


def demoted(found):
    """A copied section with its own heading, one level down, so claim.md keeps exactly six `## ` headings."""
    heading, body = found
    return "#" + heading + "\n" + block(body)


def known_range(lit_text):
    lines = lit_text.splitlines()
    for i, line in enumerate(lines):
        if re.match(r"^[#*\s]*BEST KNOWN BOUNDS", line):
            out = [("#" + line) if line.startswith("## ") else line]  # keep claim.md's `## ` headings to the six
            for nxt in lines[i + 1:]:
                if nxt.startswith("## ") or CAPS_FIELD.match(nxt):
                    break
                out.append(nxt)
            return "\n".join(out)
    return "(none recorded)"


def certificates(pdir, mention_text):
    """`- <relative path> sha256 size` for every certificate-extension file under compute/ named in the text."""
    comp = os.path.join(pdir, "compute")
    rows = []
    for dirpath, _, files in os.walk(comp):
        for fn in files:
            if not fn.endswith(CERT_EXT) or fn not in mention_text:
                continue
            full = os.path.join(dirpath, fn)
            h = hashlib.sha256()
            with open(full, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            rel = os.path.relpath(full, pdir).replace(os.sep, "/")
            rows.append(f"- {rel} sha256:{h.hexdigest()} size:{os.path.getsize(full)}")
    return sorted(rows)


def resolve(pdir, root, p):
    for cand in (os.path.join(pdir, p), os.path.join(root, p), p):
        if os.path.isfile(cand):
            return os.path.abspath(cand)
    die(f"file not found: {p} (relative to problems/<slug>/)")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def build(root, slug, attempt, compute, claim_type):
    pdir = os.path.join(root, "problems", slug)
    if not os.path.isdir(pdir):
        die(f"no problems/{slug}/ under {root}")
    stmt_path = os.path.join(pdir, "statement.md")
    if not os.path.isfile(stmt_path):
        die(f"problems/{slug}/statement.md is missing")
    attempt_path = resolve(pdir, root, attempt) if attempt else None
    attempt_text = read(attempt_path) if attempt else ""
    report_text = read(resolve(pdir, root, compute)) if compute else ""
    stmt_text = read(stmt_path)
    lit_path = os.path.join(pdir, "lit_check.md")
    lit_text = read(lit_path) if os.path.isfile(lit_path) else ""
    rel = lambda p: os.path.relpath(p, pdir).replace(os.sep, "/")
    attempt_rel = rel(attempt_path) if attempt else None

    # 1. Claim
    found = section(attempt_text, "What was actually proved")
    origin = f"{attempt_rel} `{found[0]}`" if found else None
    if not found and compute:
        found = section(report_text, "What was computed")
        origin = f"{compute} `{found[0]}`" if found else None
    if not found or not found[1].strip():
        die("no `## What was actually proved` section in the attempt"
            + (" and no `## What was computed` in the compute report" if compute else " (pass --compute for a computational claim)"))
    claim = block(found[1])
    origins = [f"Claim <- {origin}"]

    # 2. Argument
    found = section(attempt_text, "Argument")
    if found and found[1].strip():
        argument = block(found[1])
        origins.append(f"Argument <- {attempt_rel} `{found[0]}`")
    elif compute:
        parts = [section(report_text, p) for p in ("Method", "Files", "Results")]
        parts = [p for p in parts if p and p[1].strip()]
        if not parts:
            die("attempt has no `## Argument` and the compute report has none of `## Method`, `## Files`, `## Results`")
        argument = "".join(demoted(p) for p in parts)
        origins.append(f"Argument <- {compute} " + " + ".join(f"`{p[0]}`" for p in parts))
    else:
        die("attempt has no `## Argument` section (pass --compute to use the compute report's Method/Files/Results)")

    # 3. Statement
    exact = section(stmt_text, "Exact statement")
    if not exact or not exact[1].strip():
        die("statement.md has no `## Exact statement` section")
    statement = demoted(exact)
    interp = section(stmt_text, "Interpretation")
    if interp and interp[1].strip():
        statement += demoted(interp)

    # 4. Source
    src_lines = [l for l in stmt_text.splitlines() if SOURCE_LINE.match(l)]
    urls = []
    for l in src_lines:
        for u in URL.findall(l):
            u = u.rstrip(".,;")
            if u not in urls:
                urls.append(u)
    if not src_lines:
        print("claim_packet: warning: statement.md has no Source line; FIDELITY will return CANNOT_VERIFY", file=sys.stderr)
        source = "(no Source line in statement.md)\n\n"
    else:
        source = "\n".join(src_lines) + "\n" + ("".join(f"- URL: {u}\n" for u in urls)) + "\n"

    # 5. Certificates (files named in the attempt or the compute report)
    certs = certificates(pdir, attempt_text + "\n" + report_text)
    cert_block = ("\n".join(certs) + "\n\n") if certs else "(none)\n\n"

    # 6. Known range
    kr = block(known_range(lit_text))

    inputs = " + ".join(x for x in (attempt_rel, compute) if x)
    text = (f"# Claim packet: {slug}\n"
            f"<!-- built by scripts/claim_packet.py from {inputs}; claim_type: {claim_type}.\n"
            f"     {'; '.join(origins)}; Statement, Source <- statement.md; Known range <- lit_check.md.\n"
            f"     Sections are copied verbatim; do not edit: the ledger records this file's sha256. -->\n\n"
            f"## Claim\n{claim}"
            f"## Argument\n{argument}"
            f"## Statement\n{statement}"
            f"## Source\n{source}"
            f"## Certificates\n{cert_block}"
            f"## Known range\n{kr}")
    return pdir, text.rstrip("\n") + "\n", inputs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--attempt", help="path relative to problems/<slug>/, e.g. attempts/01.md")
    ap.add_argument("--compute", help="compute report, e.g. compute/report.md (may stand alone for a pure computation)")
    ap.add_argument("--type", required=True, choices=["COMPUTATION", "THEOREM"], dest="claim_type")
    ap.add_argument("--no-upsert", action="store_true", help="write claim.md and print the hash only")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    help="repo root (the directory containing ORCHESTRATOR.md)")
    a = ap.parse_args()
    if not a.attempt and not a.compute:
        ap.error("at least one of --attempt / --compute is required")
    root = os.path.abspath(a.root)

    pdir, text, inputs = build(root, a.slug, a.attempt, a.compute, a.claim_type)
    data = text.encode("utf-8")
    with open(os.path.join(pdir, "claim.md"), "wb") as f:
        f.write(data)
    sha = hashlib.sha256(data).hexdigest()
    print(f"claim_sha256 {sha}")

    if not a.no_upsert:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import ledger
        ledger.ROOT = root
        ledger.LEDGER = os.path.join(root, "ledger.jsonl")
        ledger.STATUS = os.path.join(root, "STATUS.md")
        ledger.upsert({"slug": a.slug, "claim_sha256": sha, "claim_type": a.claim_type,
                       "note": f"claim packet built from {inputs}"})
        print(f"ledger: claim_sha256 and claim_type={a.claim_type} upserted for {a.slug}")


if __name__ == "__main__":
    main()
