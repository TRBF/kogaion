"""Greedy v3: forced-precedence graph + cycle avoidance with a candidate pool.
Every appended element is placeable (no unplaced prerequisite) and creates no cycle, so the
invariant 'graph acyclic' holds; the run fails only if no admissible candidate can be found
(we then report the local obstruction)."""
import sys, random, json
from greedy2 import State

def ancestors(s, t):
    seen = {t}; st = [t]
    while st:
        u = st.pop()
        for y in s.pre.get(u, ()):
            if y not in seen: seen.add(y); st.append(y)
    return seen

def admissible(s, c):
    if c in s.pos: return False, None
    if any(y not in s.pos for y in s.pre.get(c, ())): return False, None
    for (y, x) in s.new_edges(c):
        if s.reaches(x, y): return False, (y, x)
    return True, None

def run(N, maxpool=4000, rule='abs', seed=0, maxlen=10**9):
    rng = random.Random(seed)
    s = State()
    tg = [0] + [sg * i for i in range(1, N) for sg in (1, -1)]
    for t in tg:
        if len(s.L) >= maxlen: break
        steps = 0
        while t not in s.pos:
            anc = ancestors(s, t)
            pool = set(a for a in anc if all(y in s.pos for y in s.pre.get(a, ())))
            tried = set(); placed = False
            frontier = sorted(pool, key=abs)
            while frontier and len(tried) < maxpool:
                c = frontier.pop(0)
                if c in tried or c in s.pos: continue
                tried.add(c)
                ok, bad = admissible(s, c)
                if ok:
                    s.commit(c); placed = True; break
                if bad is not None:
                    for z in bad:
                        if z not in tried and z not in s.pos:
                            # z itself may need prerequisites: add its source ancestors
                            for a in ancestors(s, z):
                                if a not in tried and a not in s.pos and all(y in s.pos for y in s.pre.get(a, ())):
                                    frontier.append(a)
                    frontier.sort(key=abs)
            if not placed:
                return s, ('stuck', t, len(tried))
            steps += 1
    return s, None

if __name__ == "__main__":
    N = int(sys.argv[1])
    s, err = run(N)
    cov = 0
    while cov in s.pos and -cov in s.pos: cov += 1
    print('err', err, 'len', len(s.L), 'covers [-%d,%d]' % (cov - 1, cov - 1), 'max', max(map(abs, s.L)))
    print(s.L[:100])
    from lib import has_mono4
    print('mono4:', has_mono4(s.L[:5000]))
    json.dump(s.L, open('greedy3_list.json', 'w'))
