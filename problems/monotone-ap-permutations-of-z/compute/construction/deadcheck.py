"""Independent deadness check: build forced-precedence graph y->x (y=3b-2a must precede x=2b-a)
for all placed pairs a<b with x,y unplaced; report a directed cycle if any (=> prefix can never be
completed to a 4AP-free list of Z)."""
import sys, json
from greedy import G
from lib import has_mono4
def forced_graph(L):
    pos = {v: i for i, v in enumerate(L)}
    suc = {}
    for i, a in enumerate(L):
        for b in L[i + 1:]:
            x = 2 * b - a; y = 3 * b - 2 * a
            if x not in pos and y not in pos:
                suc.setdefault(y, set()).add(x)
    return suc
def find_cycle(suc):
    color = {}; parent = {}
    for s in list(suc):
        if s in color: continue
        stack = [(s, iter(suc.get(s, ())))]; color[s] = 1
        while stack:
            u, it = stack[-1]
            nxt = next(it, None)
            if nxt is None:
                color[u] = 2; stack.pop(); continue
            if color.get(nxt) == 1:
                cyc = [nxt]; 
                for (w, _) in reversed(stack):
                    cyc.append(w)
                    if w == nxt: break
                return cyc[::-1]
            if nxt not in color:
                color[nxt] = 1; stack.append((nxt, iter(suc.get(nxt, ()))))
    return None
if __name__ == "__main__":
    g = G()
    tg = [0] + [s * i for i in range(1, 200) for s in (1, -1)]
    try:
        for t in tg: g.place(t, {}, 2000)
    except RuntimeError as e:
        pass
    L = g.L
    print('prefix length', len(L), 'mono4 inside:', has_mono4(L))
    cyc = find_cycle(forced_graph(L))
    print('cycle (each must precede the next):', cyc)
    json.dump(L, open('greedy_dead_prefix.json', 'w'))
