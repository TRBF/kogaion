"""Independent triangulation enumerator (verifier).  Method: Dyck words <-> full binary trees (preorder) <->
full parenthesizations of the product e_0 e_1 ... e_{N-2}, where e_i is the polygon side (i,i+1) of the convex N-gon
with vertices 0..N-1 (root side (0,N-1)).  A bracketed sub-product covering sides a..b (a<b) is the chord (a,b+1);
the chords other than the root (0,N-1) are the N-3 diagonals.  Dyck words are generated iteratively (no recursion,
no memoisation), parsed with an explicit stack.  Each output is then checked to be N-3 pairwise non-crossing
diagonals, all outputs distinct, count == Catalan(N-2)  ==> the output is exactly T_N (a set of N-3 pairwise
non-crossing diagonals is a triangulation and every triangulation has exactly N-3 diagonals).
Writes tri_N{N}.txt: line k = space separated diagonals 'a-b' of triangulation k, and diag index file."""
import sys, itertools
from math import comb

def dyck_words(m):
    # all words in {1,0}^(2m) with m ones, every prefix #1 >= #0  (iterate over combinations of positions of 1s)
    for ones in itertools.combinations(range(2*m), m):
        w = [0]*(2*m)
        for p in ones: w[p] = 1
        h = 0; ok = True
        for x in w:
            h += 1 if x else -1
            if h < 0: ok = False; break
        if ok: yield w

def word_to_diagonals(w, N):
    # preorder of full binary tree: 1 = internal node, 0 = leaf, final leaf appended.
    seq = w + [0]
    # explicit-stack parse: each internal node collects its two children; leaves get consecutive side indices
    leaf = 0
    stack = []   # entries: [num_children_done, lo, hi]
    chords = []
    root_interval = None
    for x in seq:
        if x == 1:
            stack.append([0, None, None]); continue
        # leaf: interval (leaf, leaf)
        iv = (leaf, leaf); leaf += 1
        while True:
            if not stack: root_interval = iv; break
            top = stack[-1]
            if top[0] == 0: top[0] = 1; top[1] = iv[0]; break
            # second child completes the node
            stack.pop(); node = (top[1], iv[1]); chords.append((node[0], node[1]+1)); iv = node
    assert leaf == N-1 and root_interval == (0, N-2), (leaf, root_interval)
    diags = sorted(c for c in chords if c != (0, N-1))
    return diags

def crosses(d, e):
    (a, b), (c, f) = d, e
    return (a < c < b < f) or (c < a < f < b)

def enumerate_T(N):
    out = [tuple(word_to_diagonals(w, N)) for w in dyck_words(N-2)]
    for t in out:
        assert len(t) == N-3
        for (a, b) in t: assert 0 <= a < b < N and 2 <= b-a and (a, b) != (0, N-1)
        for d, e in itertools.combinations(t, 2): assert not crosses(d, e)
    assert len(set(out)) == len(out) == comb(2*(N-2), N-2)//(N-1)
    return sorted(out)

if __name__ == "__main__":
    for N in map(int, sys.argv[1:]):
        T = enumerate_T(N)
        with open(f"tri_N{N}.txt", "w") as f:
            for t in T: f.write(" ".join(f"{a}-{b}" for a, b in t) + "\n")
        print(f"N={N}: {len(T)} triangulations (= Catalan({N-2})) written", flush=True)
