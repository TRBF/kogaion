"""Core tools: 2-adic order on Z, monotone 4-AP checker, safety of prefixes w.r.t. a 2-adic tail."""
def lowbit(x):
    return (x & -x).bit_length() - 1

def tri(m, n):
    """m <| n  (Ho's order extended to Z via two's complement / 2-adic digits):
    at the lowest differing bit k, m has bit 1."""
    k = lowbit(m ^ n)
    return (m >> k) & 1 == 1

def key2(x, nbits=64):
    """sort key realizing <| on |x| < 2^(nbits-1): reversed bit string, complemented."""
    s = 0
    for i in range(nbits):
        s = (s << 1) | (1 - ((x >> i) & 1))
    return s

def mono4(L):
    """all monotone 4-APs (as index-ordered value tuples) in finite list L."""
    pos = {v: i for i, v in enumerate(L)}
    out = []
    n = len(L)
    for i in range(n):
        a = L[i]
        for j in range(i + 1, n):
            b = L[j]; r = b - a
            c = b + r; pc = pos.get(c)
            if pc is None or pc < j: continue
            d = c + r; pd = pos.get(d)
            if pd is None or pd < pc: continue
            out.append((a, b, c, d))
    return out

def has_mono4(L):
    pos = {v: i for i, v in enumerate(L)}
    n = len(L)
    for i in range(n):
        a = L[i]
        for j in range(i + 1, n):
            b = L[j]; r = b - a
            pc = pos.get(b + r)
            if pc is None or pc < j: continue
            pd = pos.get(b + 2 * r)
            if pd is not None and pd > pc: return (a, b, b + r, b + 2 * r)
    return None

def unsafe(P, tail=tri):
    """Return a witness 4-AP in the completion C(P) = P followed by Z\\P ordered by `tail`
    (tail must be a 3AP-free order satisfying a<b iff c<d for 4APs a,b,c,d, e.g. tri),
    or None if C(P) is 4AP-free."""
    pos = {v: i for i, v in enumerate(P)}
    n = len(P)
    for i in range(n):
        a = P[i]
        for j in range(i + 1, n):
            b = P[j]; r = b - a; c = b + r; d = c + r
            pc = pos.get(c)
            if pc is not None:
                if pc < j: continue
                pd = pos.get(d)
                if pd is None or pd > pc: return (a, b, c, d)
            else:
                if d in pos: continue
                if tail(c, d): return (a, b, c, d)
    return None
