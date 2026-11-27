#!/usr/bin/env python3
"""Summarize out/<N>_<MODE>_*.done files. Usage: summarize.py N MODE [expected_ids_file_or_range lo-hi,...]"""
import sys, glob, collections
N = int(sys.argv[1]); mode = sys.argv[2]
rows = {}
for f in glob.glob(f"out/{N}_{mode}_*.done"):
    for line in open(f):
        t = line.split()
        i = int(t[0]); rows[i] = t
print(f"order {N} mode {mode}: {len(rows)} groups scanned, id range {min(rows)}..{max(rows)}")
if len(sys.argv) > 3:
    want = set()
    for r in sys.argv[3].split(','):
        a, b = map(int, r.split('-')); want |= set(range(a, b+1))
    missing = sorted(want - set(rows)); print("missing ids:", len(missing), missing[:20])
c = collections.Counter(); eq = []; viol = 0
for i, t in sorted(rows.items()):
    B = int(t[5]); s = int(t[6]); flag = t[7] if len(t) > 7 else ""
    if s == -3:
        c["extraspecial (skipped; Aut not a p-group by Winter 1972)"] += 1
    elif s == -2:
        c["abelian (skipped; excluded by theory)"] += 1
    elif s == -1:
        assert B > N; c["gt (certified by lower bound B>|G|, AutPGrp not run)"] += 1
    else:
        if B > s: viol += 1
        c["lt" if s < N else ("eq" if s == N else "gt (AutPGrp)")] += 1
        if s == N: eq.append((i, t[1], t[2], t[3], t[4], flag))
    if flag == "ISO": print("*** HIT ***", t)
for k, v in sorted(c.items()): print(f"  {k}: {v}")
print("  lower-bound violations (B > |Aut|):", viol)
print("  groups with |Aut(G)| = |G|: (id, abelian, class, rank, log_p|Z|, flag)")
for e in eq: print("   ", e)
lt = [i for i, t in rows.items() if int(t[6]) >= 0 and int(t[6]) < N]
print("  ids with |Aut|<|G|:", sorted(lt)[:50])
