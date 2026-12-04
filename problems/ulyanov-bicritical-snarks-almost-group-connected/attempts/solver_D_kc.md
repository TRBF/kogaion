# Attempt: Strategy D (prove KC for class-2 cubic graphs by minimal counterexample / distance induction)

## Summary (3 lines)
Attempted: Conjecture KC as a theorem about all connected class-2 cubic graphs, using cut reductions and an induction on d(z,{x,y}) modelled on A's Theorem D.
Proved: (1) KC whenever d(z,{x,y}) ≤ 2, in every cubic graph where c(1_x+1_y) is admissible. As a corollary, in every class-2 cubic G with G−x−y colourable, all Z2^2- and Z4-boundaries supported on {x,y,z} are admissible when d(z,{x,y}) ≤ 2. (2) An extension lemma (Lemma E) that gives KC at distance 3 along any path that starts with the defect's singleton edge. (3) An exact graph criterion (Lemma SF) for when a prescribed edge at x can be that singleton edge. Computation: KC holds in all connected class-2 simple cubic graphs with n ≤ 16, and with n = 18 if the background run finishes (see §7). Two natural strengthenings are false: "path-KC" and "single-matching cover".
Verdict: PARTIAL. KC in general (distance ≥ 3) is not proved. The distance induction stalls at distance 3 (exact obstruction in §4). SF, which would close distance 3 for bicritical snarks, is supported by computation but unproved.

## Statement as attacked (verbatim)
From attempts/critic_round1.md and attempts/solver_C_reduction.md:

> **Conjecture KC (Kempe cover).** If G is a class-2 cubic graph, G-x-y is 3-edge-colourable and z ∉ {x,y}, then there exist a realization f0 of c(1_x+1_y) and d ≠ c with z ∈ K_d(f0).

Here:
- K_d(f0) is the component containing x (equivalently y, by C's Lemma 5(a)) of H_d(f0), the spanning subgraph of edges e with f0(e) ≠ d.
- A realization of b is a nowhere-zero f: E → Z2^2 with ∂f = b.
- G must be **connected**. If G = Petersen ⊔ K4 with x,y in the Petersen component and z in K4, KC fails trivially, and so does admissibility of {x,y,z}, since the K4 component would carry a single nonzero boundary value. All results below assume G connected where it matters.

Role (C's Lemma 5(b) + Lemma 4): KC(x,y;z) implies that every Z2^2- and every Z4-boundary with support exactly {x,y,z} is admissible.

Conventions:
- Colours are K = Z2^2∖{0} = {1,2,3}, with p+q equal to the third colour for p ≠ q.
- A vertex is *rainbow* if its three edges have three distinct colours.
- For a realization f of c(1_x+1_y), every v ∉ {x,y} is rainbow. Each of x and y has pattern (c;s,s) (singleton c-edge, two s-edges, s ≠ c) or (c,c,c) (F3 / A's Lemma 0).
- H_d(f) has degree 2 at rainbow vertices and degree 1 or 3 at x and y (C, Lemma 5(a)).
- Every component of H_d(f) other than K_d(f) avoids x and y and is a cycle alternating the two colours ≠ d.
- Swapping two colours on such a cycle, or on a component of H_c(f) (colours ≠ c; there x and y have even degree 0 or 2, and a swap turns (c;s,s) into (c;s',s')), gives another realization of the same c(1_x+1_y). Call these *admissible switches*.

## Argument

### 1. Theorem D2: KC at distance ≤ 2 (any cubic graph)

**Theorem D2.** Let G be a simple cubic graph, x ≠ y, and suppose f is a realization of c(1_x+1_y) (for example, G class 2 and G−x−y colourable: Theorem 1 of C / Theorem A of A). Let z ∉ {x,y} with d(z,{x,y}) ≤ 2. Then there exist a realization f' of c(1_x+1_y) and d ∈ K∖{c} with z ∈ K_d(f'). Moreover, f' is f or f with one admissible switch.

*Proof.* K_d(f) contains both x and y, so the roles of x and y are symmetric. Assume d(z,x) ≤ 2.

**(i) z ~ x.** Choose d ∉ {c, f(xz)}. Then xz ∈ H_d(f), so z ∈ K_d(f). (This is C's Theorem 6.)

**(ii) d(z,x) = 2.** Let w be a common neighbour of x and z.
- If w = y, then z ~ y and (i) applies with x and y swapped. So assume w ∉ {x,y}.
- Then w is rainbow. Write a = f(xw), b = f(wz), t = f(ww3), where w3 is the third neighbour of w; {a,b,t} = K.
- **Case c ≠ t.** Then c ∈ {a,b}. Put d := t. Then d ≠ c and d ∉ {a,b}, so the path x–w–z lies in H_d(f) and z ∈ K_d(f).
- **Case c = t.** Let W be the component of H_a(f) containing w. Its edge set is coloured b and c, and it contains wz and ww3.
  - If W contains x or y, then W = K_a(f), since the component of x in H_a(f) contains y. So z ∈ K_a(f), and a ≠ c because a ≠ t = c.
  - Otherwise every vertex of W is rainbow with degree 2 in H_a(f). So W is a cycle alternating b and c, with no vertex in {x,y}. Let f' be f with b ↔ c swapped on E(W).
  - f' is nowhere-zero, and each vertex of W still sees three distinct colours. No edge at x or y changes, because x,y ∉ V(W). Hence ∂f' = ∂f = c(1_x+1_y).
  - x ∉ V(W), so xw ∉ E(W) and f'(xw) = a. Also f'(wz) = c and f'(ww3) = b.
  - Put d := b. Then d ≠ c, and the colours a and c on x–w–z both differ from d. So z ∈ K_b(f'). □

**Corollary D2'.** Let G be a connected class-2 cubic graph, and let G−x−y be 3-edge-colourable. Then for every z with d(z,{x,y}) ≤ 2, every Z2^2-boundary and every Z4-boundary with support exactly {x,y,z} is admissible.
*Proof.* Theorem D2 gives KC(x,y;z). Then apply C's Lemma 5(b), which uses C's Lemma 4 (value- and group-independence for 3-supports). □

Novelty: A's Theorem D (distance 2) needs G−w−y colourable, where w is the middle vertex. D2' needs only the given pair {x,y}, so it holds in arbitrary class-2 graphs, which is what KC is about. For bicritical snarks, D2' adds nothing beyond A's Theorems C and D combined with C's Lemma 4.

### 2. Lemma E (extension by one edge past a path that starts with the singleton)

**Lemma E.** Let f realize c(1_x+1_y). Let x–w–v–z be a path with v ∉ {x,y}, z ∉ {x,y,w}, and f(xw) = c (so xw is x's singleton c-edge, or x has pattern (c,c,c)). Then KC(x,y;z) holds, witnessed by f or by f with one admissible switch.

*Proof.*
- w ≠ y? If w = y, then z ~ v ~ y, so d(z,y) ≤ 2 and D2 applies. So assume w ∉ {x,y}.
- w is rainbow with f(xw) = c. Put d' := f(wv) ≠ c and d := c+d', the third colour. The path x–w–v uses colours c and d', so it lies in H_d(f).
- v is rainbow, its edges coloured d' (to w), c and d. If f(vz) ≠ d, then z ∈ K_d(f).
- So suppose f(vz) = d. Let R be the component of H_{d'}(f) (colours c,d) containing vz.
  - If R contains x or y, then R = K_{d'}(f) and z ∈ K_{d'}(f), with d' ≠ c.
  - Otherwise R is a c/d-alternating cycle avoiding x and y.
- R does not contain w. If it did, it would use w's c-edge xw, so x ∈ V(R), which was excluded. R also does not contain wv, which is coloured d'.
- Let f' be f with c ↔ d swapped on R. This is an admissible switch, so f' realizes c(1_x+1_y).
- f'(xw) = c and f'(wv) = d' (both edges are off R), and f'(vz) = c. So x–w–v–z lies in H_d(f'), and z ∈ K_d(f'). □

**Corollary E'.** Let m be a neighbour of x, and suppose some realization f of c(1_x+1_y) has f(xm) = c. Then KC(x,y;z) holds for every z ∉ {x,y} that is at distance ≤ 2 from m.
*Proof.* Distance 0: z = m ~ x, so (i) of D2 applies. Distance 1: z ~ m. If z ~ x, (i) applies. Otherwise pick d ∉ {c, f(mz)}; x–m–z is c, f(mz), so z ∈ K_d(f). (If m = y the claim is D2.) Distance 2: apply Lemma E with w = m. □

### 3. Lemma SF (when can a prescribed edge at x be the singleton)

Say SF(x,y;xm) holds if some realization f of c(1_x+1_y) has f(xm) = c.

**Lemma SF.** Let G be cubic and not 3-edge-colourable, x ≁ y, N(x) = {a,b,m}. Then SF(x,y;xm) holds iff the multigraph H := (G − x − y) + ab is 3-edge-colourable. Here ab is a new edge, parallel to an existing one if a ~ b.

*Proof.*
(⇒) Let f be a realization with f(xm) = c. Then π_f(x) = e_c (A's parity-vector notation), and e_{f(xa)} + e_{f(xb)} = π_f(x) + e_c = 0, so f(xa) = f(xb) =: s. Restrict f to G−x−y and give ab the colour s. At a, the colours in H are its colours in G with xa (colour s) replaced by ab (colour s), minus any edge to y. These are distinct because a is rainbow in G. The same holds at b, and every other vertex keeps a subset of its rainbow colours.

(⇐) Let ψ be a proper colouring of H with ψ(ab) = s. Define f on G:
- f = ψ on E(G−x−y), and f(xa) = f(xb) = s;
- for each vertex u ∉ {x,y}, give the remaining edges from u to {x,y} (xm and the edges at y) the colours missing at u in H, bijectively. The number of missing colours equals the number of such edges, because ab replaces xa at a and xb at b.

Now every u ∉ {x,y} is rainbow. x has colours (s, s, f(xm)), so π_f(x) = e_{f(xm)} ≠ 𝟙. By the parity lemma (A's Lemma 1), and since n−2 is even, π_f(y) = π_f(x). So ∂f = c(1_x+1_y) with c = f(xm). □

Consequence: in G, SF(x,y;xm) for every neighbour m of x would give KC(x,y;z) for every z with d(z,x) ≤ 3, by Corollary E' (every such z is within distance 2 of some neighbour of x). This is the hypothesis A asked for ("the defect's singleton edge can be chosen").

**Conjecture SF (bicritical).** In a bicritical snark, (G−x−y)+ab is 3-edge-colourable for every non-adjacent pair x,y and every pair {a,b} ⊂ N(x).
- Evidence: all ordered pairs and all edges in the bicritical snarks with 10, 18 (both), 20, 22 (both), and 26 vertices (#5, #17): 0 failures (`D_scratch/sf_test.py`).
- **False for general class-2 graphs:** it fails for colourable pairs in non-bicritical 20-vertex snarks and in bridged 14-vertex class-2 graphs. So SF is not a route to general KC.
- If true: KC holds for d(z,{x,y}) ≤ 3 in bicritical snarks, hence 3-supports with minimum pairwise distance ≤ 3 are admissible (both groups).

### 4. Where the distance induction stalls (exact obstruction at distance 3)

Let x–w–v–z be a shortest path, with d(z,{x,y}) = 3 and f a realization. If f(xw) = c, Lemma E finishes. Otherwise x has pattern (c;s,s) with f(xw) = s. Let s' be the colour ≠ c,s.

- **Case C, f(wv) = s'.** Then w's third edge ww3 has colour c. The c/s' chain through w either is K_s(f), so v ∈ K_s(f), or it is a cycle. Switching that cycle gives f(wv) = c, which is Case B.
- **Case B, f(wv) = c.** Then x–w–v lies in H_{s'}(f), and v's edges are coloured c, s, s'.
  - If f(vz) = s, then z ∈ K_{s'}(f).
  - If f(vz) = s', let W be the s/s' component (a component of H_c) through vz.
  - B1: if w ∉ W, switching W gives f(vz) = s and z ∈ K_{s'}.
  - **B2: w ∈ W.** Then W uses xw and ww3, so W passes through x.
  - Let R' be the c/s' component through wv. If R' = K_s(f), then z ∈ K_s. Otherwise switching R' returns to Case C with f(vz) = c, and switching the c/s' cycle through w undoes the R' switch.
  - So the elementary moves at w and v cycle through B2 → C → B2. Escaping needs a switch on a chain that meets the path elsewhere, after which W is re-routed through R'. I could not control this. **[GAP]**

This agrees with the data:
- "Path-KC" fails already for shortest paths of length 2–3 in non-bicritical class-2 graphs (§7). That is, sometimes no realization makes a given shortest path a 2-coloured Kempe segment. Theorem D2 escapes this only through the alternative "W = K_a", which reaches z by another route.
- "Single-matching cover" also fails (§7): for a fixed defect matching M = f^{-1}(c), steering the trail only by recolouring the cycles of the complementary 2-factor does not always reach z. Every proof must sometimes change M.
- A's n = 26 locked colourings show that single switches near z do not suffice.

### 5. Cut reductions (plan step (i))
Not carried out. Two facts:
- (a) Bicritical snarks are already cyclically 4-edge-connected with girth ≥ 5 (Nedela–Škoviera / Máčajová–Škoviera), so reductions across 2- and 3-edge-cuts cannot by themselves contribute to Problem 7.1.
- (b) A minimal-counterexample proof of general KC would still need an argument for the cyclically 4-connected case. The obvious descent there, deleting an edge and suppressing its ends, leaves the class-2 world for critical snarks: Ĝ_e is colourable for every edge of a critical snark.

So the minimal-counterexample frame gives no extra leverage in the case that matters, and I spent the effort on the distance induction instead. **[GAP: cut reductions not proved]**

### 6. Graph-theoretic reformulations used (proved; for orientation)
- Realizations of c(1_x+1_y) in which x and y have pattern (c;s,s) correspond exactly to:
  - a perfect matching M (= f^{-1}(c)) whose complementary 2-factor F has exactly two odd cycles, C_x ∋ x and C_y ∋ y, with all other cycles even;
  - together with an alternating colouring of each cycle (two choices per cycle; on C_x and C_y the unique non-alternation sits at x, resp. y).
- Proof: rainbow vertices force each cycle avoiding x,y to alternate, so it is even. A cycle through both x and y would be even and could be recoloured properly, making G colourable. Conversely, colour M with c and colour the cycles as described.
- K_d(f) is then the component of x in M ∪ N, where N is the set of d'-coloured edges of F. The single-matching experiment (§7) tests whether choosing N alone suffices. It does not always.

## What was actually proved (precise)
1. **Theorem D2.** For every simple cubic G and x ≠ y such that c(1_x+1_y) has a realization: KC(x,y;z) holds for every z ∉ {x,y} with d(z,{x,y}) ≤ 2.
2. **Corollary D2'.** If G is a connected class-2 cubic graph and G−x−y is colourable, then every Z2^2- and Z4-boundary with support {x,y,z}, d(z,{x,y}) ≤ 2, is admissible.
3. **Lemma E / Corollary E'.** If some realization has x's singleton c-edge on xm, then KC(x,y;z) holds for every z within distance 2 of m.
4. **Lemma SF.** For non-adjacent x,y: SF(x,y;xm) ⇔ (G−x−y)+ab is 3-edge-colourable, where N(x) = {a,b,m}.

Not proved: KC for d(z,{x,y}) ≥ 3, SF for bicritical snarks, and any cut reduction.

## What blocks the rest
- The distance step needs control of Kempe chains that leave the local picture. The B2 ↔ C loop in §4 is the exact local obstruction at distance 3.
- Every local closure rule I tested fails somewhere:
  - path-KC fails;
  - single-matching cover fails;
  - single switches at z fail (A, n = 26);
  - SF fails in non-bicritical class-2 graphs.
- So a proof of KC must change the defect matching M globally.
- For bicritical snarks, the cleanest missing piece is Conjecture SF, a pure 3-edge-colourability statement about (G−x−y)+ab. I found no derivation from the colourability of the graphs G−u−v.

## Useful lemmas (independently checkable)
Theorem D2, Lemma E, Corollary E', Lemma SF (proofs above). They are also appended to `problems/<slug>/lemmas.md`.

## Computational evidence
All code is in `attempts/D_scratch/`. Run with `.venv/bin/python`; it needs a nauty `geng` binary in env `GENG`. The tools/ copy is a Linux ELF, so geng was rebuilt locally. Peak RAM is small.
- `kc_lib.py`: enumeration of realizations (colourings of G−x−y plus extension) and Kempe components.
- `kc_small.py n`: KC on **all connected simple class-2 cubic graphs** on n vertices, all colourable pairs, all z.
  - n = 10: 2 graphs, 70 pairs; n = 12: 5 graphs, 203 pairs; n = 14: 34 graphs, 1734 pairs; n = 16: 212 graphs, 13186 pairs.
  - **0 failures** (`kc16.txt`). n = 18: `kc18.txt` (run in progress at time of writing; see final line of file).
  - These graphs include bridges, 2- and 3-edge-cuts and triangles, so KC needs no connectivity beyond connectedness here.
- `verify_dist2.py`: literal implementation of the proofs of Theorem D2 and Lemma E, with an assertion for every realization (capped per pair) and every applicable configuration.
  - Run on Petersen, a bicritical 18-vertex snark, a non-bicritical 20-vertex snark, and 4 bridged class-2 graphs on 14 vertices.
  - All passed, including 720–4476 "switch" branches and 19k–40k Lemma E checks per graph.
- `sf_equiv.py`: Lemma SF checked as an equivalence (both truth values occur) on Petersen, a non-bicritical 20-vertex snark and two 14-vertex class-2 graphs. All OK.
- `sf_test.py`: Conjecture SF holds in bicritical snarks n = 10, 18 (2), 20, 22 (2), 26 (#5, #17). It fails in Generated_graphs.20 #0, #3 and in 14-vertex bridged graphs.
- `pathkc.py`: path-KC (some realization makes a given shortest path a 2-coloured Kempe segment). In bicritical snarks it fails only for lengths 4–5 (n = 18: 50 of 1550; n = 20: 40 of 1245). In a non-bicritical 20-vertex snark (colourable pairs only) it fails for lengths 2–6.
- `single_M.py`: single-matching cover. It fails in 2 of 285 matchings (bicritical n = 22, #0) and 1 of 135 (n = 26, #5). It holds in the n = 10, 18, 20 samples.

## Claims
- **PROVED (any cubic graph with a realization of c(1_x+1_y)):** KC(x,y;z) for d(z,{x,y}) ≤ 2 (Theorem D2).
- **PROVED (connected class-2 cubic G, G−x−y colourable):** 3-supports {x,y,z} with d(z,{x,y}) ≤ 2 are admissible for Z2^2 and Z4 (Corollary D2').
- **PROVED:** Lemma E / Corollary E' (distance-3 extension when the singleton edge is on the path) and Lemma SF (criterion for prescribing the singleton edge).
- **CONDITIONAL:** If Conjecture SF holds for bicritical snarks, then KC holds there for d(z,{x,y}) ≤ 3, and every 3-support with minimum pairwise distance ≤ 3 is admissible (both groups).
- **NOT PROVED:** KC in general (distance ≥ 3), cut reductions, Problem 7.1.
- **COMPUTATIONAL:** KC holds for all connected simple class-2 cubic graphs with n ≤ 16 (all colourable pairs). Path-KC and single-matching cover are false as strengthenings.
