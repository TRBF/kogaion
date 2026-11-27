#!/usr/bin/env python3
"""Dispatch SmallGroups sweep for Kourovka 14.74 across worker GAP processes.
Usage: python3 driver.py [NPROC] [PHASE]   PHASE in {main, 1536}
Checkpoint: each job writes out/job_XXXX.txt ending in DONE; done jobs are skipped on rerun."""
import subprocess, sys, os, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
GAP = "/data/code/conjecturesgobrr/tools/gap.sh"
NPROC = int(sys.argv[1]) if len(sys.argv) > 1 else 6
PHASE = sys.argv[2] if len(sys.argv) > 2 else "main"
SPECIAL = {  # documented sub-ranges (from SmallGroupsInformation); complement is reducible (Gallagher)
  768: [(1083473, 1090235)], 1152: [(153313, 157877)], 1280: [(1116309, 1116461)],
  1792: [(1083473, 1083553)], 1920: [(236345, 241004)],
}
counts = {}
for line in open(os.path.join(HERE, "counts.txt")):
    n, c, pp = line.split(); counts[int(n)] = (int(c), pp == "true")
ranges = []
if PHASE == "main":
    for n in sorted(counts):
        c, pp = counts[n]
        if pp or n == 1536: continue
        for lo, hi in SPECIAL.get(n, [(1, c)]):
            ranges.append((n, lo, hi))
    CH = 1500
else:
    ranges = [(1536, 408544626, 408641062)]
    CH = 1000
jobs, cur, w = [], [], 0
for n, lo, hi in ranges:
    a = lo
    while a <= hi:
        b = min(hi, a + CH - 1 - w)
        cur.append((n, a, b)); w += b - a + 1; a = b + 1
        if w >= CH: jobs.append(cur); cur, w = [], 0
if cur: jobs.append(cur)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
def run(idx):
    job = jobs[idx]
    out = os.path.join(HERE, "out", f"{PHASE}_{idx:05d}.txt")
    if os.path.exists(out) and open(out).read().endswith("DONE\n"): return
    js = "[" + ",".join(f"[{n},{a},{b}]" for n, a, b in job) + "]"
    t = time.time()
    r = subprocess.run(["timeout", "7200", GAP, "-o", "700m", "-c", f'JOBS:={js};;OUT:="{out}";;',
                        os.path.join(HERE, "worker.g")], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    with open(os.path.join(HERE, "driver.log"), "a") as f:
        f.write(f"{PHASE} job {idx} {job[0]}..{job[-1]} rc={r.returncode} {time.time()-t:.1f}s {r.stderr.strip()[:300]}\n")
print(len(jobs), "jobs", flush=True)
with ThreadPoolExecutor(NPROC) as ex: list(ex.map(run, range(len(jobs))))
print("all done", flush=True)
