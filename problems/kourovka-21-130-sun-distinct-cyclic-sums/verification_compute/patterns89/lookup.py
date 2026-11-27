"""usage: python lookup.py n mine_n.txt nproc file1 [file2 ...]  (files = grp output, hex labelled masks)
checks: closure(mask)==mask (real sets give closed consistent patterns), canonical form in orbit list. streams."""
import sys
from multiprocessing import Pool
from common import Ctx
n = int(sys.argv[1]); C = Ctx(n)
def proc(h):
    m = int(h, 16); cl = C.closure(m)
    return (cl == m, C.canon(m))
if __name__ == '__main__':
    orb = {int(l.split()[0], 16): int(l.split()[2]) for l in open(sys.argv[2])}
    tot_hit = set()
    with Pool(int(sys.argv[3])) as pool:
        for fn in sys.argv[4:]:
            notclosed = missing = cnt = 0; hit = set()
            with open(fn) as f:
                for ok, k in pool.imap_unordered(proc, (l.strip() for l in f), chunksize=1024):
                    cnt += 1; notclosed += (not ok)
                    if k in orb: hit.add(k)
                    else: missing += 1
            tot_hit |= hit
            print(f"{fn}: labelled={cnt} not_closed={notclosed} missing_from_orbits={missing} orbits_hit={len(hit)} maximal_hit={sum(orb[k] for k in hit)}", flush=True)
    print(f"total orbits hit {len(tot_hit)} of {len(orb)}; maximal hit {sum(orb[k] for k in tot_hit)}")
