"""Like check_children.py but runs over ALL orbits (in file order), printing running tallies every
2000 orbits so a time-limited run leaves a usable partial result.
usage: python check_children_all.py n orbits.txt nproc"""
import sys, time
from multiprocessing import Pool
n = int(sys.argv[1])
import check_children as CC  # noqa: E402  (sets up indep_bfs with argv[1] = n)

if __name__ == '__main__':
    fn, npr = sys.argv[2], int(sys.argv[3])
    t0 = time.time()
    lines = open(fn).read().splitlines()[1:]
    with Pool(npr) as pool:
        S = set(pool.map(CC.hash_line, lines, chunksize=256))
        print(f"{len(S)} certificates ({time.time()-t0:.0f}s)", flush=True)
        bad = badmx = nch = done = 0
        for mx, hs in pool.imap(CC.check, lines, chunksize=16):
            done += 1; nch += len(hs)
            bad += sum(1 for x in hs if x not in S)
            badmx += (bool(mx) != (len(hs) == 0))
            if done % 2000 == 0 or done == len(lines):
                print(f"orbits 1..{done} (file order) checked: children={nch} missing={bad} "
                      f"maxflag_err={badmx} t={time.time()-t0:.0f}s", flush=True)
