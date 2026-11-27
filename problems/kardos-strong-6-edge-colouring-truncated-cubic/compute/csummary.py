"""Aggregate tcol CLASS lines: per n, counts by (bridged, bipartite, claw-free) and result."""
import glob, re, collections, sys
dirs = {n: f'cruns/n{n}_*.err' for n in (4,6,8,10,12,14,16,18,20)}
dirs[22] = 'cruns22/*.err'
print("| n | #G | complete chunks | bridgeless: OK / FAIL | bridged: OK / FAIL | bipartite OK/FAIL | bridgeless claw-free OK/FAIL | other bridgeless (non-bip, claw) OK/FAIL | SAT fallbacks |")
print("|---|---|---|---|---|---|---|---|---|")
for n, pat in dirs.items():
    files = glob.glob(pat); C = collections.Counter(); tot = 0; done = 0; sc = 0
    for f in files:
        s = open(f).read()
        if 'secs' not in s: continue
        done += 1
        for m in re.finditer(r'CLASS bridged=(\d) bip=(\d) clawfree=(\d) OK=(\d+) FAIL=(\d+) HARD=(\d+)', s):
            b, bp, cf, ok, fl, hd = map(int, m.groups())
            assert hd == 0
            C[(b, bp, cf, 'OK')] += ok; C[(b, bp, cf, 'FAIL')] += fl
        m = re.search(r'TOTAL (\d+)', s); tot += int(m.group(1))
        m = re.search(r'SATCALLS (\d+)', s); sc += int(m.group(1)) if m else 0
    def S(pred, r): return sum(v for k, v in C.items() if pred(k) and k[3] == r)
    cols = [lambda k: k[0] == 0, lambda k: k[0] == 1, lambda k: k[1] == 1, lambda k: k[0] == 0 and k[2] == 1, lambda k: k[0] == 0 and k[1] == 0 and k[2] == 0]
    print(f"| {n} | {tot} | {done}/{len(files) if n!=22 else 240} | " + " | ".join(f"{S(p,'OK')} / {S(p,'FAIL')}" for p in cols) + f" | {sc} |")
