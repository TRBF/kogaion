import ctypes, os, itertools, math
import pynauty
W = 6
lib = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'libclos.so'))
U = ctypes.c_uint64 * W

class Ctx:
    def __init__(self, n):
        self.n = n
        self.NR = lib.setup(n)
        self.rels = []
        buf = (ctypes.c_int * 4)()
        for i in range(self.NR):
            lib.relinfo(i, buf); self.rels.append(tuple(buf))
        self.rid = {}
        for i, (a, b, c, d) in enumerate(self.rels):
            e1, e2 = frozenset((a, b)), frozenset((c, d))
            self.rid[frozenset((e1, e2))] = i
        self.out = (ctypes.c_uint64 * (W * self.NR))()

    def key(self, a, b, c, d):
        return self.rid[frozenset((frozenset((a, b)), frozenset((c, d))))]

    def tomask(self, idxs):
        m = 0
        for i in idxs: m |= 1 << i
        return m

    def idxs(self, m):
        out = []
        while m:
            l = m & -m; out.append(l.bit_length() - 1); m ^= l
        return out

    def children(self, m):
        P = U(*[(m >> (64 * w)) & 0xFFFFFFFFFFFFFFFF for w in range(W)])
        k = lib.children(P, self.out)
        res = []
        for j in range(k):
            v = 0
            for w in range(W):
                v |= self.out[j * W + w] << (64 * w)
            res.append(v)
        return res

    def closure(self, m):
        P = U(*[(m >> (64 * w)) & 0xFFFFFFFFFFFFFFFF for w in range(W)])
        o = U()
        if not lib.closure(P, o): return None
        v = 0
        for w in range(W): v |= o[w] << (64 * w)
        return v

    def graph(self, m):
        n = self.n; ids = self.idxs(m)
        nv = n + 2 * len(ids)
        adj = {v: [] for v in range(nv)}
        for t, r in enumerate(ids):
            a, b, c, d = self.rels[r]
            h1, h2 = n + 2 * t, n + 2 * t + 1
            adj[h1] += [a, b, h2]; adj[h2] += [c, d]
        cols = [set(range(n))] + ([set(range(n, nv))] if ids else [])
        return pynauty.Graph(nv, directed=False, adjacency_dict=adj, vertex_coloring=cols), ids

    def canon(self, m):
        if m == 0: return 0
        g, ids = self.graph(m)
        lab = pynauty.canon_label(g)
        pos = [0] * self.n
        for i in range(self.n): pos[lab[i]] = i
        assert sorted(lab[:self.n]) == list(range(self.n))
        out = 0
        for r in ids:
            a, b, c, d = self.rels[r]
            out |= 1 << self.key(pos[a], pos[b], pos[c], pos[d])
        return out

    def aut(self, m):
        if m == 0: return math.factorial(self.n)
        g, _ = self.graph(m)
        gs, ge = pynauty.autgrp(g)[1:3]
        return round(gs * 10 ** ge)
