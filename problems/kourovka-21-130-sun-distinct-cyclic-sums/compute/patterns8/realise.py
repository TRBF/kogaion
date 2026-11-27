"""Independent check of every orbit representative in <prefix>.orbits.txt (different code path from enum.c):
  1. Smith normal form (exact Python ints) of the relation matrix of P gives Z^n / span_Z(P)
     = Z^f + (+) Z/d_i.  Tensoring with Z[1/2] drops the 2-parts of the d_i (odd order!), and the free
     part Z^f is sent to Z_p^f for a prime p.  This yields a FINITE ODD-ORDER abelian group H and a
     candidate set A = images of e_1..e_n.
  2. Recompute the relation pattern of A in H by plain group arithmetic and require it to equal P
     exactly, with the n elements distinct.  Success certifies: P is realised by an actual set in a
     finite odd-order abelian group (hence P is closed and consistent).
  3. Find a good cycle of A by plain backtracking in H (independent of the cycle masks in enum.c).
     For orbits with few good cycles also count all good cycles and compare with enum.c's count.
usage: python realise.py <orbits.txt> [nproc] [count_threshold]
"""
import sys, itertools
from multiprocessing import Pool

PRIMES = [1000003, 1000033, 1000037, 2147483647]


def snf_V(M, n):
    """Return (diag list d, V) with U*M*V = D (D diagonal), V unimodular n x n (column operations)."""
    A = [row[:] for row in M]
    m = len(A)
    V = [[int(i == j) for j in range(n)] for i in range(n)]

    def colop_swap(i, j):
        for row in A:
            row[i], row[j] = row[j], row[i]
        for row in V:
            row[i], row[j] = row[j], row[i]

    def colop_add(dst, src, q):  # col dst += q * col src
        for row in A:
            row[dst] += q * row[src]
        for row in V:
            row[dst] += q * row[src]

    d = []
    t = 0
    while t < min(m, n):
        # find nonzero entry with smallest |.| in submatrix
        best = None
        for i in range(t, m):
            for j in range(t, n):
                if A[i][j] and (best is None or abs(A[i][j]) < best[0]):
                    best = (abs(A[i][j]), i, j)
        if best is None:
            break
        _, i, j = best
        A[t], A[i] = A[i], A[t]
        colop_swap(t, j)
        while True:
            done = True
            p = A[t][t]
            for i in range(t + 1, m):
                if A[i][t]:
                    q = A[i][t] // p
                    A[i] = [a - q * b for a, b in zip(A[i], A[t])]
                    if A[i][t]:
                        done = False
            for j in range(t + 1, n):
                if A[t][j]:
                    q = A[t][j] // p
                    colop_add(j, t, -q)
                    if A[t][j]:
                        done = False
            if done:
                # divisibility condition not needed for our purpose (any diagonal form works)
                break
            # move smallest nonzero in row t / col t to pivot
            best = (abs(A[t][t]), t, t)
            for i in range(t + 1, m):
                if A[i][t] and abs(A[i][t]) < best[0]:
                    best = (abs(A[i][t]), i, t)
            for j in range(t + 1, n):
                if A[t][j] and abs(A[t][j]) < best[0]:
                    best = (abs(A[t][j]), t, j)
            _, i, j = best
            A[t], A[i] = A[i], A[t]
            colop_swap(t, j)
        d.append(abs(A[t][t]))
        t += 1
    return d, V


def odd_part(x):
    while x % 2 == 0:
        x //= 2
    return x


def realise(n, rels, p):
    M = []
    for (a, b, c, e) in rels:
        v = [0] * n
        v[a] += 1; v[b] += 1; v[c] -= 1; v[e] -= 1
        M.append(v)
    if M:
        d, V = snf_V(M, n)
    else:
        d, V = [], [[int(i == j) for j in range(n)] for i in range(n)]
    r = len(d)
    mods = []
    for i in range(n):
        if i < r:
            mods.append(odd_part(d[i]))
        else:
            mods.append(p)
    # element j = row j of V, reduced
    elems = [tuple(V[j][i] % mods[i] for i in range(n) if mods[i] != 1) for j in range(n)]
    gm = [x for x in mods if x != 1]
    return gm, elems


def pattern_of(n, gm, elems):
    def add(x, y):
        return tuple((a + b) % m for a, b, m in zip(x, y, gm))
    S = set()
    for e1, e2 in itertools.combinations(list(itertools.combinations(range(n), 2)), 2):
        a, b = e1; c, d = e2
        if len({a, b, c, d}) < 4:
            continue
        if add(elems[a], elems[b]) == add(elems[c], elems[d]):
            S.add((a, b, c, d))
    return S


def good_cycles(n, gm, elems, count_all):
    def add(x, y):
        return tuple((a + b) % m for a, b, m in zip(x, y, gm))
    cnt = 0
    seq = [0]
    used = [False] * n
    used[0] = True
    sums = set()
    first = None

    def bt():
        nonlocal cnt, first
        if len(seq) == n:
            s = add(elems[seq[-1]], elems[seq[0]])
            if s not in sums and seq[1] < seq[-1]:
                cnt += 1
                if first is None:
                    first = list(seq)
                return not count_all
            return False
        for v in range(1, n):
            if not used[v]:
                s = add(elems[seq[-1]], elems[v])
                if s in sums:
                    continue
                used[v] = True; seq.append(v); sums.add(s)
                stop = bt()
                sums.discard(s); seq.pop(); used[v] = False
                if stop:
                    return True
        return False
    bt()
    return cnt, first


def work(args):
    lineno, n, line, thr = args
    parts = line.split()
    size, aut, ngood, maximal = map(int, parts[:4])
    rels = [tuple(int(ch) for ch in tok) for tok in parts[4:]]
    assert len(rels) == size
    P = set(rels)
    for p in PRIMES:
        gm, elems = realise(n, rels, p)
        if len(set(elems)) == n and pattern_of(n, gm, elems) == P:
            break
    else:
        return (lineno, 'UNREALISED', None)
    if any(m % 2 == 0 for m in gm):
        return (lineno, 'EVEN', None)
    count_all = ngood <= thr
    cnt, first = good_cycles(n, gm, elems, count_all)
    if first is None:
        return (lineno, 'NOGOOD', (gm, elems))
    if count_all and cnt != ngood:
        return (lineno, 'COUNTMISMATCH', (cnt, ngood))
    return (lineno, 'OK', (gm, ngood, maximal, count_all))


if __name__ == '__main__':
    fn = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    thr = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    lines = open(fn).read().splitlines()
    n = int(lines[0].split('n=')[1].split()[0])
    tasks = [(i, n, l, thr) for i, l in enumerate(lines[1:], 1)]
    bad = 0; counted = 0; groups = {}
    with Pool(nproc) as pool:
        for lineno, st, info in pool.imap_unordered(work, tasks, chunksize=64):
            if st != 'OK':
                bad += 1
                print('PROBLEM', lineno, st, info, flush=True)
            else:
                if info[3]:
                    counted += 1
                key = len(info[0])
                groups[key] = groups.get(key, 0) + 1
    print(f'{fn}: orbits={len(tasks)} problems={bad} full-good-count-crosschecked={counted} '
          f'(realising groups by number of cyclic factors: {dict(sorted(groups.items()))})')
