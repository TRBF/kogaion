"""Independent re-check + tally of Gram candidates produced by ./gram.

usage: python analyze.py n T outprefix file1 [file2 ...]
 - re-parses every candidate line "v g12 g13 g23 ...", rebuilds G,
 - re-checks (exact Python ints): symmetric, diag n, entry residues mod 4 consistent
   with a 2-class partition, |g| <= n-2, all leading minors > 0, det G == (v*2^(n-1))^2,
 - tallies values v; writes outprefix.nonconj.txt (candidates with v not in the known/
   conjectured spectrum, these need a non-decomposition proof) and outprefix.conj.txt,
   and outprefix.summary.json.
"""
import sys, json, hashlib
from conj import CONJ, SPEC8, SPEC10


def bareiss_leading(M):
    """returns list of leading principal minors d_1..d_n (exact, fraction free)"""
    n = len(M)
    a = [row[:] for row in M]
    prev = 1
    minors = []
    for k in range(n):
        piv = a[k][k]
        minors.append(piv)
        if piv == 0:
            return minors + [0] * (n - k - 1)
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = piv * a[i][j] - a[i][k] * a[k][j]
                assert num % prev == 0
                a[i][j] = num // prev
        prev = piv
    return minors


def main():
    n = int(sys.argv[1]); T = int(sys.argv[2]); pref = sys.argv[3]
    files = sys.argv[4:]
    known = {12: CONJ, 8: SPEC8, 10: SPEC10}[n]
    tally = {}
    seen = set()
    dup = 0
    nonconj = open(pref + ".nonconj.txt", "w")
    conjf = open(pref + ".conj.txt", "w")
    h = hashlib.sha256()
    total = 0
    meta = []
    for fn in files:
        for line in open(fn):
            if line.startswith("#"):
                meta.append(line.strip())
                continue
            total += 1
            parts = list(map(int, line.split()))
            v = parts[0]
            G = [[0] * n for _ in range(n)]
            p = 1
            for j in range(1, n):
                for i in range(j):
                    G[i][j] = G[j][i] = parts[p]; p += 1
            for i in range(n):
                G[i][i] = n
            # residue structure: classes via g mod 4
            same_res = n % 4
            cls = [None] * n
            cls[0] = 0
            for j in range(1, n):
                cls[j] = 0 if G[0][j] % 4 == same_res else 1
            for i in range(n):
                for j in range(n):
                    if i != j:
                        assert abs(G[i][j]) <= n - 2 and G[i][j] % 2 == 0
                        exp = same_res if cls[i] == cls[j] else (n + 2) % 4
                        assert G[i][j] % 4 == exp, (fn, line)
            mins = bareiss_leading(G)
            assert all(d > 0 for d in mins), "not PD"
            assert mins[-1] == (v << (n - 1)) ** 2, "det mismatch"
            assert v >= T
            key = line.strip()
            if key in seen:
                dup += 1
                continue
            seen.add(key)
            h.update((key + "\n").encode())
            tally[v] = tally.get(v, 0) + 1
            (conjf if v in known else nonconj).write(key + "\n")
    nonconj.close(); conjf.close()
    vals = sorted(tally)
    known_above = sorted(x for x in known if x >= T)
    missing = [x for x in known_above if x not in tally]
    summ = {
        "n": n, "T": T, "files": files, "candidates_total_lines": total,
        "distinct_lines": len(seen), "exact_duplicates": dup, "sha256_sorted_input_order": h.hexdigest(),
        "tally": {str(k): tally[k] for k in vals},
        "values_known_or_conjectured_found": [x for x in vals if x in known],
        "values_not_in_known_list": [x for x in vals if x not in known],
        "known_values_ge_T_missing_from_candidates": missing,
        "n_nonconj_candidates": sum(tally[x] for x in vals if x not in known),
    }
    json.dump(summ, open(pref + ".summary.json", "w"), indent=1)
    print(json.dumps({k: summ[k] for k in ["candidates_total_lines", "distinct_lines", "values_not_in_known_list",
                                             "known_values_ge_T_missing_from_candidates", "n_nonconj_candidates"]}))


if __name__ == "__main__":
    main()
