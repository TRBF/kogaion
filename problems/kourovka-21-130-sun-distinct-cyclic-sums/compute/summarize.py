"""Parse all ./sun outputs and print markdown summary tables."""
import re, glob, collections
files = ["le35.out", "exh_Z37.out", "exh_Z39.out"] + sorted(glob.glob("ext/*.out"))
pat = re.compile(r"^(\w+)\[([\dx]+)\] k=(\d+) cnt=(\d+) fail=(\d+) avg=([\d.]+) max=(\d+) arg=(\S*)")
tot = collections.defaultdict(lambda: collections.Counter())
fails = collections.Counter()
perk = collections.defaultdict(dict)   # (G) -> k -> (cnt, avg, max, arg) aggregated over modes
for f in files:
    for line in open(f):
        m = pat.match(line)
        if m:
            mode, G, k, cnt, fl, avg, mx, arg = m.groups()
            k, cnt, fl, avg, mx = int(k), int(cnt), int(fl), float(avg), int(mx)
            tot[G][mode] += cnt; fails[G] += fl
            c0, s0, m0, a0 = perk[G].get(k, (0, 0.0, 0, ""))
            perk[G][k] = (c0 + cnt, s0 + avg * cnt, max(m0, mx), arg if mx >= m0 else a0)
        if "FAILURE" in line: print("FAILURE LINE", f, line.strip())
def gkey(G): 
    p = list(map(int, G.split("x"))); n = 1
    for x in p: n *= x
    return (n, len(p))
print("| G | exh (all subsets, up to symmetry) | ksub (small A) | dsub (A=G\\D, small D) | rand | structured | failures |")
print("|---|---|---|---|---|---|---|")
for G in sorted(tot, key=gkey):
    t = tot[G]
    print(f"| {G} | {t['exh']+t['exh2']:,} | {t['ksub']:,} | {t['dsub']:,} | {t['rand']:,} | {t['stdin']:,} | {fails[G]} |")
print()
print("Search cost (DFS nodes) per |A|: avg / max, selected groups")
for G in ["35", "39", "3x3x3", "53", "7x7", "3x15", "49"]:
    if G not in perk: continue
    ks = sorted(perk[G]); n = gkey(G)[0]
    row = []
    for k in ks:
        c, s, mx, a = perk[G][k]
        row.append(f"{k}:{s/c:.0f}/{mx}")
    print(f"- {G}: " + "  ".join(row))
print()
print("Hardest instance (max nodes) per group:")
for G in sorted(perk, key=gkey):
    k, (c, s, mx, a) = max(perk[G].items(), key=lambda kv: kv[1][2])
    print(f"- {G}: |A|={k}, nodes={mx}, A={{{a.rstrip(',')}}}" if k < 20 else f"- {G}: |A|={k}, nodes={mx}, G\\A={{{','.join(str(x) for x in sorted(set(range(gkey(G)[0])) - set(map(int, a.rstrip(',').split(',')))))}}}")
