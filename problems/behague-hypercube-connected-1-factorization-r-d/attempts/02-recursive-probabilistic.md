# Attempt: recursive / product / probabilistic-with-structure (periodic "quotient" factorizations)

## Summary (3 lines)
Attempted: a bound r(d) <= C with C absolute, by product/recursive constructions and by "probabilistic with structure". I first diagnosed where the log d in Hollom–Randall Shaw (HRS) comes from. Product/doubling constructions turn out to run into a Laufer-type obstruction (Lemma 3: projection-consistent doublings have r >= 5). The productive route is **periodic factorizations**: ones invariant under translation by a linear code C = ker L ⊂ F_2^d. These are exactly lifts of 1-factorizations of a small base graph Cay(F_2^m, A) with 2^m = O(d) vertices.
Proved: an exact **Covering Lemma** (Lemma 4). For a periodic factorization, the number of components of any union of factors in Q_d equals Σ_K 2^{(d−rk A)−rank_K}, a quantity computable on the base. This turns "every 3 factors of Q_d connected" into a poly(d)-size check, so r(d) = 3 can be certified far beyond brute force. With it, **r(d) = 3 for every 3 <= d <= 54** (§5). Previously known: d <= 10. The certificates are verified by an independent checker via the lemma, and also by explicit BFS in Q_d for d = 6..8 and 11..18.
Verdict: **PARTIAL.** There is no proof that r(d) is bounded for all d. The asymptotic statement is reduced to an existence problem for a "well-mixed" 1-factorization of a d-regular base graph on Θ(d)–poly(d) vertices [GAP]. Random periodic colourings behave as predicted (§6). Their only observed failure mode is a missing label, which is a poly(d)-size union-bound event, not the 2^d one that forces log d in HRS.

## Statement as attacked (verbatim)
"For each d ∈ N with d ≥ 3, let r = r(d) be the minimal positive integer such that there exists a 1-factorization M of Q_d where the union of any r distinct 1-factors is connected. What is the value of r(d)?" (Behague 2019, Q5; Leader-60 Q2.1.) Sub-questions attacked: is r(d) bounded? Is r(d) = 3 for all d?

## Argument

### 0. Notation
Q_d has vertex set F_2^d, and the edge {x, x+e_i} has *direction* i. A 1-factorization is the same as a proper d-edge-colouring. Write M_c for colour class c and M_S = ∪_{c∈S} M_c. "Union connected" means the spanning subgraph (V(Q_d), M_S) is connected.

### 1. Where the log d in HRS comes from, and the heuristic for random factorizations
HRS (arXiv:2508.15698) perturb the directional factorization by random square swaps at the points of a Hamming code, plus rare 6-cube swaps. For a fixed set N of r = c·k factors (k ≈ log2 d), they show that the union is connected with probability > 1 − binom(d, r)^{−1}, then take a union bound over the sets N. The log d is needed in two places.

(a) **Union bound over 2^d local regions.** Lemma 2.4 needs each of the ~2^{d−r} "small cubes" (copies of Q_r spanned by the chosen directions) to be joined to every neighbouring small cube. One small cube fails with probability about exp(−2^{r/2}/d^2). Beating a union bound over 2^d small cubes therefore needs 2^{r/2} ≳ d^2·d, i.e. r ≳ 6 log2 d. They take r = 45 log2 d.

(b) **Perturbative bottleneck (local, not only a union-bound issue).** In a mostly-directional factorization, a Q_r small cube with r constant has 2^r vertices. A random swap at a vertex involves one of the r needed directions with probability only O(r/d). So for constant r, almost every small cube has *no* escaping edge, and almost every union of r factors is disconnected. Perturbations of the directional factorization therefore cannot give r = O(1) however they are organised.

**Heuristic for the uniform random factorization (HRS Conj. 3.1)** [HEURISTIC, not proved]. Let r be fixed, Q an r-dimensional subcube (2^{d−r}·binom(d,r) choices) and S an r-set of colours (binom(d,r) choices). If every edge of Q has its colour in S, then Q is r-regular in M_S, so Q is a component of M_S. Treat the r·2^{r−1} edge colours of Q as roughly uniform on [d], subject to properness. Then P(Q is S-closed) ≈ F_r·d^{−r 2^{r−1}}, where F_r is the number of ordered r-edge-colourings of Q_r by S. The expected number of closed pairs (Q, S) is then
  E_r ≈ 2^{d−r}·binom(d,r)^2·F_r·d^{−r 2^{r−1}},
so log2 E_r = d − r 2^{r−1} log2 d + O(r log d + r 2^{r−1} log2 r). This tends to +∞ as long as r 2^{r−1} log2(d/r) < (1−o(1)) d, i.e. for r ≤ log2 d − log2 log2 d − O(log log log d). So a *uniformly random* factorization should have r(M) ≥ (1−o(1)) log2 d. That is the lower half of Conjecture 3.1, and the cause is the 2^d factor. **Any construction with r = O(1) must therefore be far from random on the scale of all of Q_d. It must repeat its local structure so that only poly(d) "distinct local situations" have to succeed.** This motivates §4.

The same count with r = 3 explains why 3 random factors fail even though a random cubic graph is connected whp. The obstructions are local closed Q_3's (probability ~ d^{−12} each), and there are ~2^d d^6 chances.

### 2. A necessary condition: direction coverage
**Lemma 2.** If every union of r factors of M is connected, then every direction i ∈ [d] is used by at least d − r + 1 colour classes.
*Proof.* Suppose direction i is used by at most d − r colour classes. Then some r-set S of colours uses no edge of direction i. Walking along edges of other directions never changes coordinate i, so 0 and e_i lie in different components of M_S. ∎
So in a witness for r = 3, every direction is used by ≥ d − 2 colours. Colour classes must be "transversal-like" across directions, which is the opposite of direction-respecting.

### 3. Product / recursive constructions and their obstruction
Write Q_{a+b} = Q_a □ Q_b with vertices (u, v). Call an edge (u,v)(u',v) *horizontal*.

**Lemma 3 (projection lemma).** Let M be any 1-factorization of Q_{a+b}. For a colour set S, let H_S ⊆ E(Q_a) be the set of edges uu' such that, for some v, the horizontal edge (u,v)(u',v) has colour in S. Then every component of M_S lies inside C × V(Q_b) for some component C of (V(Q_a), H_S).
*Proof.* Vertical edges do not change u. A horizontal S-edge changes u along an edge of H_S. ∎

*Corollary 3a (Behague's direction-respecting construction).* If the last l colours use only vertical edges, then H_S = ∅ for S inside them, so r(M) ≥ l + 1. (This is the known reason why that construction gives only ⌈d/2⌉+1.)

*Corollary 3b (projection-consistent doublings have r ≥ 5).* Suppose a factorization F of Q_a is given, with a map p from colours of M to colours of F such that the horizontal edges of every colour κ lie in F_{p(κ)}. Let P_0 be the set of colours with no horizontal edges. If c ≠ c' are F-colours with F_c ∪ F_{c'} disconnected, then S = p^{−1}{c,c'} ∪ P_0 has H_S ⊆ F_c ∪ F_{c'}, so M_S is disconnected and r(M) > |p^{−1}{c,c'}| + |P_0|. By Laufer/Behague Thm 1, G[F] is bipartite, so for a ≥ 3 some pair F_c ∪ F_{c'} is a 2-factor that is not a Hamilton cycle, hence disconnected. In the natural "square doubling" Q_{2d} = Q_d □ Q_d, the colour (c, s) consists of one of the two perfect matchings of each square e × e' (e, e' ∈ M_c), chosen by an arbitrary rule h_c(e, e'). Then |p^{−1}{c,c'}| = 4 and r ≥ 5. The same holds if horizontal and vertical copies use different factorizations F, F′ paired by a bijection. So **no recursion of the form "new colour = old colour × bit" can keep r = 3**. Heuristically, such doublings can at best guarantee r(2d) ≲ 2r(d) − 1, because a set S needs |S| ≥ 2r − 1 to be sure of projecting onto r distinct old colours. I did not prove this upper bound. Iterated, it would only give r = d^{O(1)}, which is useless.

*Swap extension d → d+1 (exact conditions).* Take two identical copies of M on Q_d × {0,1}, colour the cross edges d+1, and Kempe-swap the squares {x, y, y', x'} over a matching T ⊆ E(Q_d). The edges xy, x'y' get colour d+1, and the cross edges xx', yy' get the old colour of xy. Lemma 3 together with the twin symmetry of the copies gives the following exact criterion. The result has every 3-union connected iff
 (A) for every pair {c1,c2} ⊂ [d], M_{c1} ∪ M_{c2} ∪ T is connected in Q_d, and some vertex is either uncovered by T or covered by a T-edge of colour c1 or c2 (automatic if T is not perfect), and
 (B) for every triple S ⊂ [d], M_S \ T is connected and T ∩ M_S ≠ ∅.
(Proof: by twin symmetry, each component of the union is K ∪ K' or K, where K is a component of the corresponding union inside one copy. A cross edge exists at a vertex of K exactly in the cases listed.) (A) needs |T| ≥ max_{c1,c2} #cycles(M_{c1} ∪ M_{c2}) − 1, while (B) wants T sparse inside every connected cubic M_S. Whether both can hold is exactly the question of whether M has small 2-union cycle counts. **Measured** (compute/recursive/pair_components.out): in the existing r = 3 witnesses, 2-unions have many cycles, growing with d. For d = 10 the counts range from 12 to 40 (d=5: 3–4; d=7: 4–16; d=9: 7–29). So the "every 2-union has ≤ 2 components" induction is not available from these witnesses. I did not pursue (A)+(B) further [GAP: open whether a T exists for each good M].

### 4. Periodic factorizations: the Covering Lemma
Fix m ≤ d and distinct nonzero a_1, …, a_d ∈ F_2^m spanning F_2^m. Let L: F_2^d → F_2^m be the linear map with e_i ↦ a_i, and C = ker L (dimension d − m). The base graph is Γ = Cay(F_2^m, A): vertex set F_2^m, edge {y, y + a_i} with label i. Γ is a simple d-regular graph with N = 2^m vertices. It is bipartite if all a_i have odd weight, which is what the searches use.

π: x ↦ L(x) maps the edge {x, x+e_i} of Q_d to the edge {L(x), L(x)+a_i} with label i. At each x it is a bijection from the d edges at x onto the d edges at L(x), so π is a covering map. The translations x ↦ x + k (k ∈ C) are deck transformations and act simply transitively on each fibre.

**Construction.** Let τ be a proper d-edge-colouring of Γ (a 1-factorization of Γ). Colour {x, x+e_i} with τ({L(x), L(x)+a_i}). This is well defined, because both ends see the same base edge. At each x the d colours are the τ-colours at L(x), which are all distinct, so this is a 1-factorization M^τ of Q_d. It is invariant under translation by C. Conversely, every C-invariant 1-factorization arises this way (take m = d, L = id to recover all factorizations).

For a colour set S, let Γ_S be the spanning subgraph of Γ formed by the edges with τ-colour in S. For a walk W in Γ, let λ(W) = Σ_{edges of W} e_{label} ∈ F_2^d, its *label vector*.

**Lemma 4 (Covering Lemma).** For every colour set S:
(i) The components of M^τ_S are exactly the components of the preimages π^{−1}(K), as K ranges over the components of Γ_S.
(ii) For a component K, let Λ_K = span{λ(Z) : Z a cycle of K} ⊆ C. Then π^{−1}(K) has exactly [C : Λ_K] = 2^{(d−m) − dim Λ_K} components.
(iii) Hence M^τ_S is connected iff Γ_S is connected and the label vectors of the cycles of Γ_S span ker L. Equivalently, for a spanning tree with potentials p(root) = 0 and p(z) = p(y) + e_i along tree edges, the vectors p(y) + p(z) + e_i over the non-tree edges {y,z} (label i) of Γ_S span a space of dimension d − m.

*Proof.* M^τ_S = π^{−1}(Γ_S) edgewise, by construction. (i) A path in M^τ_S projects to a walk in Γ_S, so preimages of different components of Γ_S are not joined. (ii) Fix y0 ∈ K and x0 ∈ π^{−1}(y0). By the covering property, a walk in Γ_S from y0 with label sequence i_1, …, i_t lifts uniquely to a walk from x0 with direction sequence i_1, …, i_t, and the lift ends at x0 + Σ_j e_{i_j} = x0 + λ(W). Every vertex of π^{−1}(K) is reached from some vertex of the fibre over y0 (lift a path in K). So the component of x0 meets the fibre x0 + C in exactly {x0 + λ(W) : W a closed walk at y0 in K}. This set is a subgroup of C (closed under concatenation, and reversal gives the same vector in characteristic 2). It equals Λ_K: the odd-multiplicity edge set of a closed walk is an element of the cycle space, and conversely every fundamental cycle is realised by a closed walk at y0 (out along the tree, around, back, with tree edges used twice). The components of π^{−1}(K) correspond to the cosets x0 + Λ_K in the fibre, which gives [C : Λ_K] of them. Their union is π^{−1}(K), because every vertex of π^{−1}(K) connects to the fibre over y0. (iii) follows from (i), (ii) and the fundamental-cycle basis of the cycle space. ∎

*Exact formula:* #components(M^τ_S) = Σ_{K comp. of Γ_S} 2^{(d−m) − dim Λ_K}. I checked this against explicit BFS in Q_d on 18 random base colourings (d = 6..11, all 3-sets): **0 mismatches** (compute/recursive/crosscheck_lemma.out).

**Lemma 5 (necessary conditions on a periodic r = 3 witness).** Suppose M^τ has every 3-union connected. Then:
(a) **Cycle rank.** Γ_S is connected and cubic on N vertices, so its cycle space has dimension 3N/2 − N + 1 = N/2 + 1. Lemma 4(iii) then forces 2^{m−1} + 1 ≥ d − m. So m ≥ log2(d − m − 1) + 1: the base must have at least about 2d vertices.
(b) **Label coverage.** Suppose some vector of ker L has i-th coordinate 1. This holds whenever a_i ∈ span{a_j : j ≠ i}, for example whenever d > m and A is in general position. Then every label i occurs on an edge of Γ_S for every triple S. Proof: otherwise every λ(Z) has i-th coordinate 0, so Λ ≠ ker L. Consequently, each label class (a perfect matching of Γ with N/2 edges) carries at least d − 2 distinct τ-colours, and N/2 ≥ d − 2. (This is Lemma 2 seen on the base.)
Both conditions are polynomial in d. This is the point: periodicity converts the 2^d-size family of local events behind the log d into an N = O(d)-size family.

### 5. Computation: certificates for r(d) = 3
Search (compute/recursive/quot.c, quot2.c): A is a random spanning set of d odd-weight vectors in F_2^m. Start from the directional colouring τ(y, i) = i, optionally scrambled by random Kempe swaps. Then run simulated annealing over Kempe swaps of the base. Every Kempe swap preserves "τ is a 1-factorization of Γ". The objective is Σ_S [4(#comp Γ_S − 1) + (d − m − dim Λ)]. A Kempe swap on colours a, b changes only the triples containing a or b, so only those are rescored.

Results. A score-0 base was found in every case tried:
- m = 5: d = 6, 7, 8 (also covered by the lit-check witnesses).
- m = 6 (N = 64): d = 11, 12, …, 24.
- m = 7 (N = 128): d = 24, 25, …, 32.
- m = 8 (N = 256): d = 33, …, 54. (Runs for d = 55..63 and for m = 8, d = 64 were stopped unfinished for lack of time. These are not failures, and the best score at m = 8, d = 64 was still falling.)
Typical times range from under a second (d ≤ 16) to minutes (d ≈ 48) on a heavily loaded machine. The K_{32,32} case (m = 6, d = 32, slack in Lemma 5(a) is only m + 1) did **not** converge in the time I allowed it, and m = 7 handled d = 32 easily. This matches the heuristic in §6.

Verification:
1. **Explicit lift**, independent of the search code (lift_verify.py). It builds the lifted colouring of Q_d explicitly (2^d vertices), checks that it is a 1-factorization, and checks the connectivity of all binom(d,3) triple unions with scipy connected_components. Done for d = 6, 7, 8, 11, 12, 13, 14, 15, 16, 17, 18 (lift_verify_13_20.out; the d = 19 run was stopped unfinished). Result: 0 disconnected triples in every case.
2. **Base verification via Lemma 4** (base_verify.py, pure Python, separate code). It checks that τ is a proper colouring of Γ and, for every triple, that Γ_S is connected and the rank equals d − rank(A). Done for every certificate: base_verify.out (d = 6, 7, 8, 11–20, and m = 7, d = 24) and base_verify_21_54.out (d = 21..54; per-file logs in bv/). Result: 0 failing triples.

Combined with r(3) = r(4) = 3 (trivial / Behague K_{2,2}) and the d = 5..10 witnesses from the lit-check, this gives **r(d) = 3 for every 3 ≤ d ≤ 54**. The lower bound r ≥ 3 is Laufer/Behague Thm 1.

### 6. Toward all d: random periodic colourings [HEURISTIC + GAP]
Heuristic count for a *random* 1-factorization τ of the base Γ (N = 2^m vertices, locally Q_d-like):
- *Small closed substructures* (e.g. a closed Q_3 in some Γ_S): the expected number is ≈ N·d^3·d^3·d^{−12} = N d^{−6}, which is negligible for N ≤ d^5. Compare 2^d·d^{−6} in Q_d itself.
- *Missing label* (Lemma 5(b)): label i has N/2 edges, each in S with probability about 3/d, so P(missing) ≈ e^{−1.5N/d}. The expected number of (S, i) failures is ≈ binom(d,3)·d·e^{−1.5N/d}, which is o(1) once N ≥ (8/3) d ln d (roughly).
- *Rank deficiency* (Γ_S w-balanced for some w ∉ C^⊥): there are 2^{d−m} candidate w, and each needs N/2 + 1 "random" cycle parities to vanish, so the bound is ≈ 2^{d−m−N/2}. This is negligible once N ≥ 2d + 8 log2 d (roughly).
So with N ≈ C·d log d, a random τ should work outright, with failure events only polynomially many plus one exponentially-small global family. **Data** (random_base_stats.out; base colourings scrambled by 30·N·d random Kempe swaps): for (m, d) = (6,12), (6,16), (7,16), (7,24), (7,32), (8,32), (8,48), the triples that failed were **exactly the missing-label triples** (0, 27, 0, 7, 276, 1, 227 respectively). The observed counts match the e^{−1.5N/d} heuristic (0.9, 22, 0.1, 16, 393, 1.0, 279). There were **no** disconnected base unions and **no** rank failures among the label-complete triples, about 30,000 triples in all. Annealing then removes the few missing-label triples easily.

**[GAP] — what a proof of r(d) = O(1) along this route needs.** One needs a model of random (or explicit) 1-factorizations of a d-regular graph Γ = Cay(F_2^m, A) with N = d^{O(1)} vertices that is (i) *well-mixed*: each colour class meets each label class in about N/(2d) edges, with concentration, and (ii) analysable enough to bound P(Γ_S disconnected) and P(Γ_S w-balanced) for all r-sets S and all w. Uniform random 1-factorizations of such graphs are as hard to analyse as random Latin squares. The perturbative models one can analyse (HRS-style) are not well-mixed (§1(b)). I see no way to close this here. Note that the needed statement is a "polynomial-size" problem, of the same type as results on random Latin squares or high-girth designs (Kwan–Sah–Sawhney–Simkin, iterative absorption). This is where the real new idea is needed. I checked the analogue of a Latin-square base directly: A = all odd vectors, Γ = K_{n,n} with n = d = 2^{m−1}, so that τ is a Latin square. Group-based Latin squares fail: Γ_S is a Cayley graph of the subgroup generated by colour differences, which is a proper subgroup for suitable S in a 2-group. Random Latin squares should fail the rank condition with probability ≈ 2^{−m−1} per triple (slack only m + 1), and indeed m = 6, d = 32 did not converge. So the base must be ≥ about 4d vertices, which rules out direct use of Latin-square theory.

## What was actually proved
1. **Lemma 4 (Covering Lemma)**, with exact component count. It reduces "every r-union of a C-periodic factorization of Q_d is connected" to a polynomial-size check on a base graph Cay(F_2^m, A).
2. **Lemma 5**: necessary conditions for periodic witnesses: 2^{m−1} + 1 ≥ d − m, and label coverage.
3. **Lemma 2**: in any witness for r, every direction is used by ≥ d − r + 1 colours.
4. **Lemma 3 + Corollary 3b**: any projection-consistent product/doubling construction has r ≥ 5 (Laufer obstruction). There is also an exact criterion, (A)+(B), for the swap extension d → d+1.
5. **Theorem (computer-assisted).** r(d) = 3 for all 3 ≤ d ≤ 54. The certificates are periodic factorizations with bases of 32–256 vertices, checked by an independent verifier via Lemma 4 (whose correctness rests on the proof in §4 plus the 0-mismatch numerical cross-check). For d ∈ {6,7,8,11,…,18} they were also checked by explicit BFS in Q_d, which uses no lemma at all. d = 5, 9, 10 come from the lit-check witnesses. Before this, only d ≤ 10 was known (and only unpublished, from the lit-check).
6. **Heuristic** (not a theorem): the uniform random factorization has r(M) ≥ (1−o(1)) log2 d, because of 2^d local closed-subcube obstructions. This supports the lower half of HRS Conj. 3.1 and explains why constant r needs periodic or structured constructions.

NOT proved: r(d) bounded for all d; r(d) = 3 for all d.

## What blocks the rest
- There is no infinite family of good bases. Each certificate is found by search. A proof needs either an explicit algebraic colouring of Cay(F_2^m, A) whose triple unions can be analysed uniformly in m, or a probabilistic analysis of well-mixed random 1-factorizations of a d-regular graph on poly(d) vertices (§6 [GAP]).
- Product and doubling recursions are blocked by Lemma 3 / Corollary 3b: they lose a factor of about 2 in r per doubling. A recursion that keeps r = 3 would have to mix colours across copies (non-projection-consistent), and I found no inductive invariant that survives this. The candidate invariant "every 2-union has ≤ 2 components" (Behague Q3) fails badly for the known witnesses (§3 data).
- Lower bound: no obstruction to r(d) = 3 was found. All local necessary conditions (Lemmas 2 and 5) are satisfiable, and witnesses exist for all d ≤ 54.

## Useful lemmas (independently checkable, with proofs)
- **Lemma 2** (direction coverage), §2. One-line proof.
- **Lemma 3** (projection lemma) and Corollary 3b, §3.
- **Lemma 4** (Covering Lemma: components of a periodic factorization's unions = Σ_K [C : Λ_K]), §4. Full proof given and cross-checked numerically.
- **Lemma 5** (cycle-rank and label-coverage conditions for periodic witnesses), §4.
- Swap-extension criterion (A)+(B), §3.

## Computational evidence (all under problems/behague-hypercube-connected-1-factorization-r-d/compute/recursive/)
- hrs.txt, behague.txt: text of arXiv:2508.15698 and arXiv:1811.06389, as read.
- pair_components.py / .out: 2-union component histograms for the lit-check witnesses d = 5..10.
- quot.c, quot2.c: base search (SA over Kempe swaps on Cay(F_2^m, A); quot2 adds scrambled initial state and targeting of bad triples). Usage: `./quot2 m d seed iters 0 scramble T0 > base.txt`.
- base_m{m}_d{d}.txt (base2_m8_d48.txt is a copy of base_m8_d48.txt): certificates. The format is `m .. d ..` / `A a_1 .. a_d` / then 2^m rows, where row y lists τ(y, i) for i = 0..d−1 (the colour of edge {y, y ⊕ a_i}). Lifted colouring of Q_d: colour of {x, x ⊕ e_i} = τ(L(x), i), L(x) = ⊕_{i: x_i=1} a_i.
- lift_verify.py (+ lift_verify_13_20.out): explicit Q_d verification.
- base_verify.py (+ base_verify.out, base_verify_21_54.out, bv/): verification via Lemma 4.
- crosscheck_lemma.py / .out: Lemma 4 exact-count check (0 mismatches).
- random_base_stats.py / .out: failure modes of random base colourings (§6).
- log*_m*_d*.txt, runs*.txt: search logs.
