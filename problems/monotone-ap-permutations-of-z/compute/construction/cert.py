"""Binary-tail certificates (Thompson 2026, Def. 3), in the reformulation:
 P certified  iff
  (C1) every 3-AP a<b<c (occurrence order) inside P has d=2c-b in P, placed before c;
  (C2) for every free old pair a<b (2b-a, 3b-2a both not in P), with k=v2(b-a), node (k, a mod 2^k):
       the binary order must put b's child first; all such prescriptions at a node agree.
If certified, P followed by Z\\P in the binary order is a 4AP-free total order of Z."""
def v2(x): return (x & -x).bit_length() - 1

def check(P, Z=True):
    """returns (ok, reason, prefs) ; prefs: dict node->preferred bit. If Z is False, restrict to N0
    (values <0 are treated as nonexistent)."""
    pos = {v: i for i, v in enumerate(P)}
    S = pos
    prefs = {}
    n = len(P)
    for i in range(n):
        a = P[i]
        for j in range(i + 1, n):
            b = P[j]; r = b - a; c = b + r; d = c + r
            if c in S:
                if S[c] < j: continue
                if d in S and S[d] < S[c]: continue
                if not Z and d < 0: continue
                return False, ('C1', a, b, c, d), None
            if d in S: continue
            if not Z and (c < 0 or d < 0): continue
            k = v2(r); node = (k, a % (1 << k)); want = (b >> k) & 1
            if prefs.setdefault(node, want) != want:
                return False, ('C2', a, b, node), None
    return True, None, prefs
