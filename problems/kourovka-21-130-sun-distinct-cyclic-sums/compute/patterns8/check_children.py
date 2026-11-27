"""Independent local completeness check of enum.c's orbit list (used for n=9 where the full independent
BFS is too slow in Python).  The list is complete iff it contains {} and is closed under
P -> closure(P + r).  For a random sample of orbits P (plus the empty pattern) we compute every child
with the independent SNF closure of indep_bfs.py and check (nauty certificate) that it is in the list;
also check the 'maximal' flag.
usage: python check_children.py n orbits.txt nsample nproc seed
"""
import sys, hashlib, random, time
from multiprocessing import Pool

n = int(sys.argv[1])
sys.argv = [sys.argv[0], str(n)] + sys.argv[2:]
import indep_bfs as IB  # noqa: E402  (reads n from argv[1])


def h(P):
    k = IB.cert(P)
    return hashlib.sha1(repr(k[0]).encode() + k[1]).digest()


def parse(l):
    p = l.split()
    return int(p[3]), frozenset(tuple(map(int, t)) for t in p[4:])


def hash_line(l):
    return h(parse(l)[1])


def check(l):
    mx, P = parse(l)
    hs = []
    for r in IB.RELS:
        if r in P:
            continue
        C = IB.closure(list(P) + [r])
        if C is None:
            continue
        hs.append(h(C))
    return mx, hs


if __name__ == '__main__':
    fn, ns, npr, seed = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    t0 = time.time()
    lines = open(fn).read().splitlines()[1:]
    with Pool(npr) as pool:
        S = set(pool.map(hash_line, lines, chunksize=256))
        print(f"{len(S)} distinct certificates for {len(lines)} listed orbits ({time.time()-t0:.0f}s)", flush=True)
        random.seed(seed)
        samp = [l for l in lines if l.split()[0] == '0'] + random.sample(lines, min(ns, len(lines)))
        bad = 0; badmx = 0; nch = 0
        for mx, hs in pool.imap_unordered(check, samp, chunksize=8):
            nch += len(hs)
            bad += sum(1 for x in hs if x not in S)
            if bool(mx) != (len(hs) == 0):
                badmx += 1
    print(f"checked {len(samp)} orbits, {nch} children: missing children={bad}, maximal-flag errors={badmx}, time={time.time()-t0:.0f}s")
