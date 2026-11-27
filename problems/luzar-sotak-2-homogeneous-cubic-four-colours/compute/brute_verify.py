#!/usr/bin/env python3
"""Independent check (no SAT, no networkx): backtracking search for 2-homogeneous colourings.
Own graph6 decoder. Colours assigned in BFS order with canonical new-colour rule
(colour <= max used + 1), so k=n search is exhaustive for 'any number of colours'.
Usage: brute_verify.py n  -> compares h with results_n{n}.json counts (h-multiset) per graph."""
import sys, subprocess, json
from collections import Counter
GENG = "/data/code/conjecturesgobrr/tools/nauty2_8_9/geng"

def g6_decode(s):
    b = [ord(ch) - 63 for ch in s]
    n = b[0]; bits = []
    for x in b[1:]:
        for i in range(5, -1, -1):
            bits.append((x >> i) & 1)
    adj = [[] for _ in range(n)]; t = 0
    for j in range(1, n):
        for i in range(j):
            if bits[t]:
                adj[i].append(j); adj[j].append(i)
            t += 1
    return adj

def has_colouring(adj, k):
    n = len(adj)
    order = [0]; seen = {0}
    for v in order:
        for u in adj[v]:
            if u not in seen:
                seen.add(u); order.append(u)
    col = [-1] * n
    def ok_local(v):
        # check properness of v and neighbourhood constraints of every w adjacent to v
        for u in adj[v]:
            if col[u] == col[v]:
                return False
        for w in adj[v]:
            cs = [col[x] for x in adj[w] if col[x] >= 0]
            s = set(cs)
            if len(s) > 2:
                return False
            if len(cs) == 3 and len(s) != 2:
                return False
        return True
    def rec(i, mx):
        if i == n:
            return True
        v = order[i]
        for c in range(min(mx + 2, k)):
            col[v] = c
            if ok_local(v) and rec(i + 1, max(mx, c)):
                return True
        col[v] = -1
        return False
    return rec(0, -1)

def h_of(adj):
    n = len(adj)
    for k in range(3, n + 1):
        if has_colouring(adj, k):
            return k
    return 'inf'

if __name__ == "__main__":
    n = int(sys.argv[1])
    out = subprocess.run([GENG, "-cq", "-d3", "-D3", str(n)], capture_output=True, text=True).stdout.split()
    cnt = Counter(str(h_of(g6_decode(g))) for g in out)
    d = json.load(open(f"results_n{n}.json"))
    sat = Counter()
    for key, v in d["counts"].items():
        sat[key.split('|')[0]] += v
    print(n, "brute:", dict(cnt), "sat:", dict(sat), "MATCH" if cnt == sat else "MISMATCH")
