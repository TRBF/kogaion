"""Core: non-nested matchings on ordered points 1..m.
A non-nested matching = edges (i_1,j_1),...,(i_n,j_n) with i_1<...<i_n, j_1<...<j_n, i_k<j_k, endpoints distinct.
Scanning left->right, open lefts are closed in FIFO order (k-th left with k-th right)."""
import itertools
from functools import lru_cache

def edge_index(m):
    idx = {}
    c = 0
    for i in range(1, m+1):
        for j in range(i+1, m+1):
            c += 1
            idx[(i, j)] = c
    return idx

def find_nn_matching(m, n, adj):
    """adj[i] = set of j (both directions) in the colour class. Returns list of edges of a
    non-nested n-matching or None. DFS over vertices with FIFO queue of open lefts."""
    # memo of failed states: (v, queue tuple, closed)
    failed = set()
    sys_path = []
    def dfs(v, queue, closed):
        if closed == n:
            return True
        # remaining vertices m-v+1 must suffice: need (n-closed) closes, queue lefts already open
        need_new = n - closed - len(queue)
        rem = m - v + 1
        if need_new < 0:
            # too many open: still may be fine (we can't drop opens; opens must all close? no)
            pass
        # opens must be closed eventually only if we count them; an unmatched open is not allowed,
        # so require: all opened lefts get closed. closes needed = len(queue)+max(0,need_new) ; opens needed=max(0,need_new)
        if len(queue) > n - closed:
            return False
        if rem < len(queue) + 2*max(0, need_new):
            return False
        key = (v, queue, closed)
        if key in failed:
            return False
        # option close
        if queue and v in adj[queue[0]]:
            sys_path.append((queue[0], v))
            if dfs(v+1, queue[1:], closed+1):
                return True
            sys_path.pop()
        # option open
        if need_new > 0 and adj[v]:
            if dfs(v+1, queue + (v,), closed):
                return True
        # skip
        if dfs(v+1, queue, closed):
            return True
        failed.add(key)
        return False
    if dfs(1, (), 0):
        return list(sys_path)
    return None

def colour_classes(m, col):
    """col: dict (i,j)->0/1. returns adjacency per colour"""
    adj = [[set() for _ in range(m+2)] for _ in range(2)]
    for (i, j), c in col.items():
        adj[c][i].add(j); adj[c][j].add(i)
    return adj

def is_nonnested_matching(edges):
    pts = [p for e in edges for p in e]
    if len(set(pts)) != len(pts):
        return False
    for (a, b), (c, d) in itertools.combinations(edges, 2):
        a, b = min(a, b), max(a, b); c, d = min(c, d), max(c, d)
        if (a < c < d < b) or (c < a < b < d):
            return False
    return True

# ---- C-accelerated finder (nnfind.so), same semantics as find_nn_matching ----
import ctypes, os as _os
_lib = ctypes.CDLL(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'nnfind.so'))
_lib.nn_find.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(ctypes.c_int)]
def find_nn_matching_c(m, n, adj):
    arr = (ctypes.c_uint32 * m)()
    for i in range(1, m+1):
        b = 0
        for j in adj[i]: b |= 1 << (j-1)
        arr[i-1] = b
    out = (ctypes.c_int * (2*n))()
    if _lib.nn_find(m, n, arr, out):
        return [(out[2*k]+1, out[2*k+1]+1) for k in range(n)]
    return None
