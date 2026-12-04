"""Independent Python check of a GKC_FAIL line set (generic enumeration, lexicographic edge order with closing checks
from verify_kc_cex.realizations). Usage: verify_gkc_fail.py file [maxlines]"""
import sys, re
from verify_kc_cex import parse_g6, comp, realizations
k = 0; agree = 0
for l in open(sys.argv[1]):
    m = re.match(r"GKC_FAIL g=\d+ (\S+) b'=\{([^}]*)\} x=(\d+) d=(\d) missing_w=([\d,]+) nreal=(\d+)", l)
    if not m: continue
    s = m.group(1); n, E = parse_g6(s); b = [0]*n
    for kv in m.group(2).split(','):
        v, c = kv.split(':'); b[int(v)] = int(c)
    x, d = int(m.group(3)), int(m.group(4))
    R = list(realizations(n, E, b)); cov = set()
    for f in R: cov |= comp(n, E, f, x, d)
    miss = sorted(w for w in range(n) if b[w] == 0 and w not in cov)
    claimed = sorted(int(t) for t in m.group(5).split(',') if t)
    ok = (miss == claimed and len(R) == int(m.group(6)))
    agree += ok; k += 1
    print(s, m.group(2), x, d, 'missing', miss, 'nreal', len(R), 'AGREE' if ok else 'DISAGREE', flush=True)
    if len(sys.argv) > 2 and k >= int(sys.argv[2]): break
print('checked', k, 'agree', agree)
