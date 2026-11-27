"""Greedy prerequisite construction: x is placeable iff for every placed pair a<b (occurrence order)
with 2b-a = x, the 4th term 2x-b is already placed.  Invariant => no monotone 4-AP ever.
place(t): recursively place blockers first (DFS); detect cycles."""
import sys
sys.setrecursionlimit(100000)
class G:
    def __init__(self, order_key=None):
        self.L = []; self.pos = {}
    def blockers(self, x):
        pos = self.pos; out = []
        for b, pb in pos.items():
            a = 2 * b - x
            pa = pos.get(a)
            if pa is not None and pa < pb:
                y = 2 * x - b
                if y not in pos: out.append(y)
        return out
    def place(self, t, stack, limit):
        if t in self.pos: return True
        if t in stack: raise RuntimeError(('cycle', t, list(stack)[-10:]))
        if len(stack) > limit: raise RuntimeError(('depth', t, len(stack)))
        stack[t] = 1
        while True:
            bl = self.blockers(t)
            if not bl: break
            bl.sort(key=abs)
            self.place(bl[0], stack, limit)
        del stack[t]
        self.pos[t] = len(self.L); self.L.append(t)
        return True

if __name__ == "__main__":
    N = int(sys.argv[1])
    g = G()
    tg = [0] + [s * i for i in range(1, N) for s in (1, -1)]
    try:
        for t in tg:
            g.place(t, {}, 2000)
    except RuntimeError as e:
        print("FAIL", e.args[0], "len", len(g.L))
    print(len(g.L), g.L[:60])
    from lib import has_mono4
    print("mono4:", has_mono4(g.L[:3000]))
