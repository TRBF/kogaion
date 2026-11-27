"""Greedy with forced-precedence graph and cycle avoidance.
State: list L (placed). Forced edges among unplaced: for placed a<b: y=3b-2a must precede x=2b-a
(if both unplaced).  L can be completed to a 4AP-free list only if this finite graph stays acyclic
(a cycle = a set of integers none of which can ever be placed).
place(t): place prerequisites first; before appending t, compute the edges t would create; if one of
them closes a cycle, first place the edge's source (or target) and retry."""
import sys, random
sys.setrecursionlimit(1000000)

class State:
    def __init__(s):
        s.L = []; s.pos = {}
        s.pre = {}   # x -> set of y (unplaced) that must precede x
        s.suc = {}   # y -> set of x
    def add_edge(s, y, x):
        s.pre.setdefault(x, set()).add(y); s.suc.setdefault(y, set()).add(x)
    def reaches(s, src, dst, limit=10**6):
        # path src -> ... -> dst along suc edges
        st = [src]; seen = {src}
        while st:
            u = st.pop()
            if u == dst: return True
            for w in s.suc.get(u, ()):
                if w not in seen:
                    seen.add(w); st.append(w)
        return False
    def new_edges(s, t):
        out = []
        pos = s.pos
        for a in s.L:
            x = 2 * t - a; y = 3 * t - 2 * a
            if x not in pos and y not in pos and x != t and y != t:
                out.append((y, x))
        return out
    def commit(s, t):
        for (y, x) in s.new_edges(t):
            s.add_edge(y, x)
        s.pos[t] = len(s.L); s.L.append(t)
        # t no longer constrains anyone as a node: remove edges t->x (satisfied)
        for x in s.suc.pop(t, ()):
            s.pre[x].discard(t)
        assert not s.pre.get(t)
        s.pre.pop(t, None)

def place(s, t, stack, rng, maxdepth):
    if t in s.pos: return
    if t in stack: raise RuntimeError(('cycle-in-dfs', t))
    if len(stack) > maxdepth: raise RuntimeError(('depth', t))
    stack.add(t)
    while True:
        pre = [y for y in s.pre.get(t, ()) if y not in s.pos]
        if pre:
            place(s, min(pre, key=abs), stack, rng, maxdepth); continue
        bad = None
        for (y, x) in s.new_edges(t):
            # adding y->x closes a cycle iff x reaches y already
            if s.reaches(x, y):
                bad = (y, x); break
        if bad is None: break
        y, x = bad
        place(s, y, stack, rng, maxdepth)
    stack.discard(t)
    s.commit(t)

if __name__ == "__main__":
    N = int(sys.argv[1]); seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    rng = random.Random(seed)
    s = State()
    tg = [0] + [sg * i for i in range(1, N) for sg in (1, -1)]
    try:
        for t in tg:
            place(s, t, set(), rng, 5000)
    except RuntimeError as e:
        print('FAIL', e.args[0], 'placed', len(s.L))
    cov = 0
    while cov in s.pos and -cov in s.pos: cov += 1
    print('len', len(s.L), 'covers [-%d,%d]' % (cov - 1, cov - 1), 'max', max(map(abs, s.L)))
    print(s.L[:80])
    from lib import has_mono4
    print('mono4 check (first 4000):', has_mono4(s.L[:4000]))
    import json
    json.dump(s.L, open('greedy2_list.json', 'w'))
