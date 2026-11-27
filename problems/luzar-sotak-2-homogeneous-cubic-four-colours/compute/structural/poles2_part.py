"""Like poles2.py but for a single m and a geng res/mod split.  Usage: poles2_part.py m res mod"""
import sys, json
from common import *
from poles2 import pole_patterns
m, res, mod = map(int, sys.argv[1:4])
e = (3 * m - 2) // 2
out = []
for g in geng(m, ["-d2", "-D3"], [f"{e}:{e}", f"{res}/{mod}"]):
    adj = g6_to_adj(g)
    ports = [v for v in range(m) if len(adj[v]) == 2]
    R = pole_patterns(adj, ports); R4 = pole_patterns(adj, ports, 4)
    out.append({'g6': g, 'm': m, 'ports': ports, 'adjacent_ports': ports[1] in adj[ports[0]],
                'Real': sorted(R), 'Real4': sorted(R4)})
json.dump(out, open(f"poles2_m{m}_{res}of{mod}.json", "w"))
print("done", m, res, mod, len(out))
