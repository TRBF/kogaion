"""Orrick-Solomon conjectured spectrum of 0-1 order 11 (= normalized +-1 order 12),
as recorded in ../lit_check.md (archived spectrum12.html, 3 Aug 2009)."""
SPEC = "[0,738] [740,765] [767,769] [771,774] [776,777] [779,780] [783,786] [788,789] [792,793] 795 [797,798] [800,801] 805 807 810 816 [818,819] 825 [832,833] 837 840 848 864 873 882 891 896 945 972 1024 1053 1215 1458"
def conj_set():
    s = set()
    for tok in SPEC.replace(", ", ",").split():
        if tok.startswith("["):
            a, b = tok[1:-1].split(",")
            s.update(range(int(a), int(b) + 1))
        else:
            s.add(int(tok))
    return s
CONJ = conj_set()
# known complete spectra (Orrick-Solomon page) for validation, +-1 orders 8 and 10
SPEC8 = set(range(0, 19)) | {20, 24, 32}
SPEC10 = set(range(0, 103)) | {104, 105, 108, 110, 112, 116, 117, 120, 125, 128, 144}
if __name__ == "__main__":
    print(len(CONJ), len([v for v in CONJ if v > 0]), len([v for v in range(739, 1458) if v not in CONJ]))
