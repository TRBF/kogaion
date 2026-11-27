# Attempt: structural characterisation of 2-homogeneously colourable cubic graphs, then a direct 4-colouring

## Summary (3 lines)
Attempted: describe colour-free what a 2-homogeneous colouring forces (single/pair neighbours, "strands", quotient graphs), look for a property X equivalent to colourability that also gives 4 colours, and build reduction lemmas across small edge cuts.
Proved: (i) exact colour-free reformulations: the strand decomposition and h(G) = min_s χ(Q_s); (ii) the merging bound h(G) ≤ χ(Γ_c); (iii) the "Z2×Z2 / split" criterion, which generalises the bipartite Lemma 2.1 of arXiv:2611.16649; (iv) **Theorem B, bridge decomposition**: for cubic G with a bridge, max_i h*(K_i) ≤ h(G) ≤ max(4, max_i h*(K_i)) over the 2-edge-connected components K_i, where degree-2 vertices are unconstrained. So Problem 5.1 is equivalent to the conjunction of the bridgeless cubic case and a "free degree-2" version for 2-connected {2,3}-graphs. (v) A 2-pole interface calculus with 7 interface patterns and an exact gluing criterion for 2-edge cuts. Lemma 3.8 is the case "pattern CL". Consequences: in a minimal counterexample, every 2-homogeneous colouring is non-CL at every 2-edge cut with simple closures. The calculus also yields a computer-checked necklace statement: no necklace of 2-poles with ≤ 14 vertices each is a counterexample. Theorem B plus computation verifies Problem 5.1 for all bridged cubic graphs whose 2-edge-connected components have ≤ 13 vertices.
Verdict: **PARTIAL**. There is no proof of Problem 5.1. Several natural candidate characterisations are refuted computationally: split structures do not cover all h=4 graphs, and fall-3 ∪ split does not cover everything. A concrete mechanism that could produce a counterexample was found: 2-poles that realise the interface pattern "D" only with ≥5 colours (smallest has 10 vertices). It was not completed to a counterexample.

## Statement as attacked (verbatim)
"A proper coloring of vertices where in the open neighborhood of every vertex exactly k colors appear is k-homogeneous coloring. [...] **Problem 5.1** If a cubic graph admits a 2-homogeneous coloring, then 4 colors are always sufficient." (Lužar–Soták, arXiv:2511.02892, §5.)

Notation used below:
- h(G) is the minimum number of colours in a 2-homogeneous colouring, or ∞ if there is none. Problem 5.1 says h(G) < ∞ ⇒ h(G) ≤ 4.
- "Colouring" always means a proper vertex colouring.

## Argument

### 1. Local structure (single and pair neighbours)
Let c be a 2-homogeneous colouring of a cubic graph G. For each v, the multiset c(N(v)) has exactly 2 distinct values among 3 entries, so it has the shape {α, α, β} with α ≠ β.
- The neighbour coloured β is the **single** neighbour s(v).
- The two neighbours coloured α form the **pair** P(v).
- π(v) := α is the pair colour.

**Lemma 1.1.**
(a) The two vertices of P(v) are non-adjacent: they have equal colours and c is proper. So u–v–w (with P(v) = {u, w}) is an induced path.
(b) If v lies in a triangle vab, then s(v) ∈ {a, b} and P(v) = {third neighbour, the other of a, b}.
(c) K4 has no 2-homogeneous colouring.
*Proof.* (a) is immediate. (b): a and b are adjacent, so they cannot both be in P(v). (c): by (b), every N(v) in K4 is a triangle, so it has no non-adjacent pair, contradicting (a). ∎

### 2. Strands (transition system), an exact colour-free shadow
Given any choice function s: V → V with s(v) ∈ N(v), define a transition system on E(G): at each v, the two edges from v to N(v) \ {s(v)} are *transitioned* (joined through v), and the edge v s(v) *terminates* at v. Every edge has two ends, and each end is either transitioned or terminal. Following transitions decomposes E(G) into edge-disjoint trails, called **strands**:
- open strands begin and end with terminal ends;
- closed strands have no terminal end.

Each vertex has exactly one terminal end, so there are n terminal ends and exactly n/2 open strands. Each vertex is passed through (transitioned) by exactly one strand.

**Lemma 2.1 (strand alternation).** Let c be 2-homogeneous with singles s. Along every strand x0 x1 … xm the colours alternate, c(x_{i−1}) = c(x_{i+1}). So each strand is properly 2-coloured, and every closed strand has even length.
*Proof.* For 0 < i < m (and for all i on a closed strand), the edges x_{i−1}x_i and x_i x_{i+1} are transitioned at x_i. So x_{i−1}, x_{i+1} ∈ P(x_i), and they have the same colour. The two colours on the strand are distinct because c is proper. If a closed strand had odd length m, going around once would force α = β. ∎

(Special case, for orientation: s is an involution ⇔ the single edges form a perfect matching M. Then every closed strand is a cycle of the 2-factor F = G − M, and every open strand is a single M-edge. Lemma 2.1 then forces all cycles of F to be even. By the argument in Lemma 2.3 below, no M-edge can be a chord of an F-cycle: an even chord breaks properness, and an odd chord makes s(v) carry the pair colour. Petersen has h = 4, but every perfect matching of Petersen leaves two 5-cycles. So **singles need not form a matching**: s is in general not an involution.)

**Lemma 2.2 (quotient characterisation).** For a choice function s, let ~_s be the equivalence relation on V generated by u ~ w whenever P_s(v) = {u, w} for some v (P_s(v) := N(v) \ {s(v)}). Let Q_s be the graph on the classes with
- an edge [u][w] for every uw ∈ E(G), and
- an edge [s(v)][P_s(v)] for every v.

Then:
- G has a 2-homogeneous colouring with single function s ⇔ Q_s is loopless.
- h(G) = min over s with Q_s loopless of χ(Q_s), and h(G) = ∞ iff every Q_s has a loop.

*Proof.* (⇒) Given c with singles s: c is constant on ~_s classes, because it is constant on each P(v). An edge uw of G gives c(u) ≠ c(w), so [u] ≠ [w]. Also c(s(v)) ≠ π(v), so [s(v)] ≠ [P(v)]. Hence Q_s is loopless, and c induces a proper colouring of Q_s with the same number of colours.
(⇐) Given a proper colouring f of a loopless Q_s, put c(v) = f([v]).
- c is proper, because G-edges are Q_s-edges.
- For each v, the two vertices of P_s(v) get the same colour f([P_s(v)]), and s(v) gets a different one, so |c(N(v))| = 2.

So c is 2-homogeneous with χ(Q_s) colours. Minimising over s gives the formula. ∎

Lemma 2.2 is the colour-free "property X" in its rawest form: *exists s such that the identifications forced by pairs create no loop*. A computer check of min_s χ(Q_s) = h(G) by brute force over all 3^n functions s is in `compute/structural/quotient_check.py`. It passed for all connected cubic graphs with n ≤ 8; the n = 10 run was stopped for load. The proof above is complete, so this check is only a sanity check.

**Lemma 2.3 (the involutive special case).** Suppose G has a perfect matching M such that every cycle of F = G − M is even and every M-edge joins two different F-cycles. For each F-cycle C let C0, C1 be its two parity classes. Let the cycle multigraph A have one vertex per F-cycle and one edge per M-edge. If A is bipartite, then h(G) ≤ 4.
*Proof.* Let the bipartition of A be (𝒳, 𝒴).
- Colour C0, C1 with 1, 2 if C ∈ 𝒳, and with 3, 4 if C ∈ 𝒴.
- Properness: F-edges join C0 to C1; M-edges join 𝒳 to 𝒴, whose palettes are disjoint.
- Vertex v ∈ C_a: its two F-neighbours are in C_{1−a} and share a colour. Its M-neighbour has a colour from the other palette, so different.

So N(v) has exactly 2 colours. ∎
(This is a special case of Lemma 4.1 below, with φ = side of A and ψ = parity.)

### 3. Merging lemma (colour-class graph)
For a 2-homogeneous c with colour set K, let E_c be the set of pairs {α, β} ⊆ K joined by at least one G-edge. Let N_c = {c(N(v)) : v ∈ V}, a set of 2-subsets of K. Put Γ_c = (K, E_c ∪ N_c).

**Lemma 3.1.** h(G) ≤ χ(Γ_c). Two colour classes α, β can be merged, keeping the colouring 2-homogeneous, iff {α, β} ∉ E_c ∪ N_c. Every edge of N_c lies in a triangle of Γ_c whose other two edges are in E_c.
*Proof.* Let g: K → [t] be a proper colouring of Γ_c, and set c' = g∘c.
- c' is proper, since every G-edge has its colour pair in E_c.
- For each v, c(N(v)) = {α, β} ∈ N_c, so g(α) ≠ g(β) and c'(N(v)) has exactly two values. (It cannot have more, because c(N(v)) has only two.)

For the merging claim with t = |K| − 1: merging α, β is improper iff {α, β} ∈ E_c, and it makes N(v) monochromatic iff c(N(v)) = {α, β}. For the triangle claim: if c(N(v)) = {α, β}, then v's colour γ is joined in E_c to both α and β. ∎
So a minimal counterexample would need every 2-homogeneous colouring c to have χ(Γ_c) ≥ 5. In particular Γ_c is complete on the colour set whenever c uses h(G) colours.

### 4. Z2×Z2 ("split") colourings: generalising the bipartite Lemma 2.1
**Definition.** A *neighbourhood 2-colouring* is a map φ: V → {0,1} with no monochromatic N(v). Equivalently, it is a partition of V into two total dominating sets; for cubic G this exists iff d_t(G) ≥ 2.
- Each v then sees φ-pattern (2,1). Its *φ-majority pair* M_φ(v) is the two neighbours with equal φ.
- A *split structure* is a pair (φ, ψ) with ψ: V → {0,1} such that (S1) ψ is constant on M_φ(v) for every v, and (S2) ψ(u) ≠ ψ(w) for every edge uw with φ(u) = φ(w).

**Lemma 4.1.** G has a split structure iff G has a 2-homogeneous colouring c: V → {0,1,2,3} together with a pairing {α, β} | {γ, δ} of the four colours such that no N(v) has colour set {α, β} or {γ, δ}. In that case h(G) ≤ 4.
*Proof.* (⇒) Put c = 2φ + ψ.
- Proper: if φ(u) ≠ φ(w), the colours differ; otherwise ψ(u) ≠ ψ(w) by (S2).
- For v: M_φ(v) has equal φ and, by (S1), equal ψ, so it is monochromatic in c. The third neighbour differs in φ. So N(v) has exactly 2 colours, and they lie in different φ-blocks. That is the pairing {0,1} | {2,3}.

(⇐) Let φ(v) be the block of c(v) and ψ(v) its index inside the block.
- No N(v) lies inside a single block, so φ is a neighbourhood 2-colouring.
- The pair P(v) has equal c, so equal φ and ψ. The single has a different c; by the pairing condition the two colours of N(v) are in different blocks, so the single has a different φ. Hence M_φ(v) = P(v) and (S1) holds.
- (S2) is properness of c. ∎

Remarks.
(a) Bipartite G with d_t ≥ 2: take φ = a total-domatic partition and ψ = the side of the bipartition. M_φ(v) lies on one side, and no edge is φ-monochromatic and ψ-equal. This is exactly Lemma 2.1 of arXiv:2611.16649.
(b) Equivalently, (S1) and (S2) say that the signed graph on V with negative edges {uw ∈ E : φ(u) = φ(w)} and positive edges {M_φ(v) : v ∈ V} is balanced.
(c) **Refuted hypothesis (computational).** "h(G) < ∞ ⇒ G has a fall 3-colouring or a split structure" is false. The smallest counterexample is n = 8, `GCY^B_` (h = 4, no split). The counts of h = 4 graphs with no split structure are 5 at n = 10 and 12 at n = 12 (`test_split.py`). So split colourings do not explain 4-colourability in general. A 4-colouring may meet all three pairings in its neighbourhood sets N_c, and then it is not of product type. A fall 3-colouring never has a good pairing: each colour class is dominating, so every 2-subset of {1,2,3} occurs in N_c.

### 5. Bridges: an exact decomposition (Theorem B)
For a graph K with maximum degree ≤ 3, a **good colouring** is a proper colouring in which every vertex of degree 3 sees exactly 2 colours; vertices of degree ≤ 2 are unconstrained. Let h*(K) be the minimum number of colours in a good colouring (∞ if none), with h*(K1) := 1.

Let G be cubic with at least one bridge, and let K_1, …, K_r be the vertex sets of the components of G − (bridges), viewed as induced subgraphs G[K_i].

**Fact 5.0.** Each G[K_i] is either K1 or 2-edge-connected with all degrees in {2, 3}.
*Proof.* Suppose a vertex u has exactly one non-bridge edge ua. That edge lies on a cycle, which would use two non-bridge edges at u. Contradiction, so ua is a bridge. Hence the number of non-bridge edges at u is 0, 2 or 3. G[K_i] has no bridge of its own, because a bridge of G[K_i] would be a bridge of G (any cycle through it in G stays inside a 2-edge-connected class). For max degree 3, 2-edge-connected implies 2-connected when the order is ≥ 3. ∎

**Theorem B.** max_i h*(G[K_i]) ≤ h(G) ≤ max(4, max_i h*(G[K_i])). In particular:
- G has a 2-homogeneous colouring iff every G[K_i] has a good colouring;
- h(G) ≤ 4 iff h*(G[K_i]) ≤ 4 for all i.

*Proof.* Lower bound: restrict a 2-homogeneous colouring of G to K_i. A vertex of degree 3 in G[K_i] has the same neighbourhood as in G. Properness is inherited.

Upper bound. Let k = max(4, max_i h*). Fix good colourings c_i of G[K_i] with colours in [k]. The bridge tree T, with the K_i as nodes and the bridges as edges, is a tree. Root it and process the components top-down. Each step relabels a child component by a permutation of [k]; permutations preserve goodness. Suppose the parent side is final, with u in a parent component already coloured. Let x_1, …, x_t (1 ≤ t ≤ 3) be u's child-bridge neighbours, and let F be the multiset of colours of u's other neighbours. These are final: the internal neighbours, plus the parent-bridge neighbour if u's component is K1 attached from above.

*Step 1 (choose targets α_j for c(x_j)).* We need c(u) ∉ {α_j}, and F ∪ {α_j} must have exactly 2 distinct values. Note F ∌ c(u).
- t = 1, F = {p, p}: pick α ∉ {p, c(u)}. This is possible since k ≥ 3.
- t = 1, F = {p, q} with p ≠ q: pick α = p.
- t = 2, F = {p}: pick α_1 = p and α_2 ∉ {p, c(u)}.
- t = 3: pick α_1 = α_2 = a and α_3 = b, with a, b distinct and both ≠ c(u). This needs k ≥ 3.

*Step 2 (permute the child component C ∋ x_j).* In the current colouring c' of C, let A be the set of colours δ that x_j accepts as the colour of its outside neighbour u:
- deg_C(x_j) = 2 with internal neighbours a', b'. If c'(a') = c'(b') = γ, then A = [k] \ {γ, c'(x_j)}, of size ≥ 2. Otherwise A = {c'(a'), c'(b')}. In both cases c'(x_j) ∉ A and A ≠ ∅.
- deg_C(x_j) = 0 (C = K1): A = [k] \ {c'(x_j)}. The condition at x_j involves its own children, which are handled when C is processed. Then Step 1 is applied at x_j with F = {c(u)}, i.e. the t = 2 case with p = c(u).

Choose δ ∈ A. Let σ be any permutation of [k] with σ(c'(x_j)) = α_j and σ(δ) = c(u). This is consistent because α_j ≠ c(u) and c'(x_j) ≠ δ. Apply σ to C.
- The bridge u x_j is proper.
- u's condition holds by Step 1.
- x_j's condition holds because σ maps A onto the set of colours acceptable after relabelling, and c(u) = σ(δ).

Different children of u lie in disjoint subtrees, so their permutations do not interact. Each bridge is handled once. Every vertex of degree 3 in its component keeps its condition. Every vertex with bridges has its condition ensured at the moment its last-coloured neighbours are fixed: the vertex's own Step 1 handles its child bridges, and its parent's Step 2 handles the parent bridge. The final colouring is 2-homogeneous with colours in [k]. ∎

**Corollary B1 (equivalent form of Problem 5.1).** Problem 5.1 holds for all cubic graphs ⇔ both of the following hold:
(i) Problem 5.1 holds for all bridgeless cubic graphs;
(ii) **Problem 5.1′**: every 2-connected graph K with all degrees in {2,3} and at least one degree-2 vertex that has a good colouring has a good colouring with ≤ 4 colours.

*Proof.* (⇐) follows from Theorem B and Fact 5.0.
(⇒) Let W5 be K4 with one edge subdivided (port = the subdivision vertex w). Given K as in (ii), attach a private copy of W5 by a bridge from each degree-2 vertex of K to the port of the copy. The result is a cubic graph G whose 2-edge-connected components are K and the copies of W5. Check that W5 has a good 3-colouring: label W5 as w adjacent to a, b; a and b adjacent to c and d; c adjacent to d. Use c(w)=1, c(a)=c(b)=3, c(c)=1, c(d)=2. The only degree-2 vertex is w, which is unconstrained; a sees {1,1,2}, b sees {1,1,2}, c sees {3,3,2}, d sees {3,3,1}. All proper. So h*(W5) = 3. By Theorem B, G is 2-homogeneously colourable. Problem 5.1 gives h(G) ≤ 4, and Theorem B (lower bound) gives h*(K) ≤ 4. ∎

**Corollary B2 (5.2-type characterisation with bridges).** A cubic graph with a bridge is non-colourable iff some 2-edge-connected component has no good colouring. Together with the computational report (every bridged h = ∞ graph with n ≤ 20 has a pendant P*), this suggests:

**Conjecture C.** The only 2-connected {2,3}-graph with at least one degree-2 vertex that has no good colouring is P* (the prism with one triangle edge subdivided). See §7 for the data.

Why Corollary B1 is useful: a degree-2 vertex removes a constraint. Every vertex of degree 2 in the component behaves like a "free half-edge". The pendant W5 can realise any colour pair (port colour, outside colour) inside a 4-palette. So the bridged case of Problem 5.1 is exactly a *relaxation* of the bridgeless case.

### 6. 2-edge cuts: an interface calculus
A **2-pole** is a connected graph A in which exactly two vertices p1, p2 (the ports) have degree 2 and all others have degree 3. Imagine external vertices e1 ~ p1 and e2 ~ p2. A colouring of A ∪ {e1, e2} that is proper, with every vertex of A seeing exactly 2 colours (e1, e2 unconstrained), *realises* the equality pattern of (c(p1), c(p2), c(e1), c(e2)). Since p1 ≠ e1 and p2 ≠ e2 always, there are exactly **7 patterns**:
- D (all four distinct);
- PP (p1 = p2);
- EE (e1 = e2);
- X1 (p1 = e2);
- X2 (p2 = e1);
- CL (p1 = e2 and p2 = e1);
- PE (p1 = p2 and e1 = e2).

(The count 15 − 5 − 5 + 2 = 7 is checked in code.) Real(A) is the set of patterns realisable with any number of colours. Real4(A) is the set realisable with all colours, including c(e1) and c(e2), in a 4-set. The swap map, which exchanges p_i ↔ e_i, fixes D, CL and PE, exchanges PP ↔ EE, and exchanges X1 ↔ X2.

**Theorem P (gluing criterion).** Let G be cubic with a 2-edge cut {u y, v x}, where u, v are the ports of side A, x, y are the ports of side B, and A is read with (p1, p2, e1, e2) = (u, v, y, x). Then:
(a) G has a 2-homogeneous colouring ⇔ Real(A) ∩ swap(Real(B)) ≠ ∅;
(b) h(G) ≤ 4 ⇔ Real4(A) ∩ swap(Real4(B)) ≠ ∅.

*Proof.* (⇒) Restrict a colouring of G to each side. B with (p1, p2, e1, e2) = (y, x, u, v) sees the swapped pattern.
(⇐) Take colourings of the two sides realising π and swap(π). The 4-tuples (c(u), c(v), c(x), c(y)) as seen from A and from B have the same equality pattern, so there is a bijection between the interface colours of B and those of A. Extend it:
- In (a), send B's other colours to fresh colours.
- In (b), let I be the set of interface colours. Both sides use ≤ 4 colours, all including I. Send B's non-interface colours injectively into [4] \ I; this fits because B uses ≤ 4 − |I| of them. Use [4] ⊇ A's palette.

The union is proper (the cut edges are proper by the pattern). Each vertex's neighbourhood multiset is as on its own side, because the colour of its cross neighbour equals the external colour prescribed for it. ∎

**Corollary P1 (Lemma 3.8 of arXiv:2611.16649 is the case π = CL).** The closure A⁺ = A + uv is colourable iff CL ∈ Real(A), for a simple closure. In the multigraph case, with multiset neighbourhoods, the same argument works verbatim.

**Corollary P2 (minimal counterexample).** Let G be a counterexample to Problem 5.1 with the minimum number of vertices. Let {uy, vx} be a 2-edge cut whose closures A⁺, B⁺ are simple. Then **no** 2-homogeneous colouring of G has pattern CL on this cut.
*Proof.* If c has pattern CL, its restrictions are 2-homogeneous colourings of the closures A⁺, B⁺. Each closure has fewer vertices than G. By minimality they have 4-colourings, which realise CL, i.e. CL ∈ Real4(A) and CL ∈ Real4(B). Theorem P(b) then gives h(G) ≤ 4, a contradiction. ∎

**The obstacle (why 2-edge cuts do not reduce further).** For π ≠ CL one would need, for each π, a 2-pole "forcing gadget" W_π with Real(W_π) = {swap π}. Then A + W_π would be smaller and colourable, and its 4-colourings would realise exactly π. The computed catalogue (§7) shows that no 2-pole on ≤ 14 vertices realises a single pattern. The smallest Real-sets are {PE, PP}, {CL, EE, X1, X2}, {D, EE, X1, X2}, {D, EE, PE, PP}, {CL, D, X1, X2}. So this route does not close. **[GAP]** No reduction for 2-edge cuts with non-CL patterns.

**The D-phenomenon (a concrete way a counterexample could arise).** There are 2-poles A with D ∈ Real(A) \ Real4(A). The smallest is `I?aJCpoD_` (10 vertices, ports 1, 2), with Real = all 7 and Real4 = all except D. A second one has 12 vertices: `K?AB?paw?wOg`, ports 3, 4.

Mechanism: the two ports have the same two internal neighbours a, b (a 4-cycle p1 a p2 b). The rest of the pole forces c(a) = c(b) whenever c(p1) ≠ c(p2). Then e1 ≠ c(a) and e2 ≠ c(a), so pattern D requires the five distinct colours c(p1), c(p2), e1, e2, c(a).

By Theorem P, a counterexample with a 2-edge cut is equivalent to a pair of 2-poles with Real(A) ∩ swap Real(B) ≠ ∅ but Real4(A) ∩ swap Real4(B) = ∅. With A as above, this needs Real4(B) ⊆ {D} and D ∈ Real(B). No such B with ≤ 14 vertices exists (§7a). A pole with Real(B) = {D} would give a striking counterexample: a ring of an odd number k of copies. Each cut edge's colour pair must be disjoint from the next, so the sequence is a closed walk in the Kneser graph K(N, 2). K(4, 2) is a perfect matching, which has no odd closed walk, so ≥ 5 colours would be forced (k = 5 fits in Petersen = K(5, 2)). No such pole was found.

## 7. Computational evidence (all code in `compute/structural/`)
- `common.py`: SAT encodings (pysat CaDiCaL 1.5.3). Every SAT model is re-checked by a plain checker.
- `quotient_check.py`: min_s χ(Q_s) = h(G) for all connected cubic graphs with n ≤ 8, by brute force over all choice functions s. This is a sanity check of Lemma 2.2. The n = 10 run was stopped for machine load.
- `test_split.py`: split structures (Lemma 4.1). Results, as tallies of (h, split?):

  | n | tally of (h, split?) | h = 4 with no split |
  |---|---|---|
  | 6 | {4: split 1; 3: no-split 1} | – |
  | 8 | (4, T) 2, (3, F) 2, (4, F) 1 | `GCY^B_` |
  | 10 | (3, T) 2, (4, T) 3, (4, F) 5, (3, F) 6, (∞, F) 3 | 5 graphs |
  | 12 | (4, T) 10, (3, T) 9, (3, F) 53, (4, F) 12, (∞, F) 1 | 12 graphs |

  Conclusion: fall-3 ∪ split ≠ colourable (§4c).
- `poles2.py`, `poles2_part.py`: Real and Real4 for **all** 2-poles on m ≤ 14 vertices. Real is computed with palette m + 2, which is enough since a colouring of A ∪ {e1, e2} uses at most m + 2 colours. Real4 is computed with palette 4. Generated by `geng -c -d2 -D3 m e:e` with e = (3m−2)/2. Counts: m ≤ 10: 137 poles; m = 12: 835; m = 14: 7589 (§7a).
  - Types (Real) found for m ≤ 12, with counts at m = 12: all-7 (685), {CL,D,EE,X1,X2} (117), {CL,EE,X1,X2} (20), {D,EE,PE,PP,X1,X2} (5), ∅ (4), {D,EE,X1,X2} (3), {D,EE,PE,PP,X2} (1). At m ≤ 10, also {PE,PP}, {D,EE,PE,PP}, {CL,D,X1,X2} and {D,EE,PE,PP,X1}.
  - Real ≠ Real4 happens only with the difference {D}: one pole at m = 10 and one at m = 12.
- `necklace.py`: transfer matrices for rings ("necklaces") of 2-poles. Pattern-equivalence on a ring is local, so a palette of 7 colours is enough for the unbounded case by greedy relabelling around the ring (each new edge state must avoid ≤ 4 earlier values plus its partner). For all pole types with ≤ 12 vertices (and, see §7a, ≤ 14), in both orientations, the semigroup of (unbounded, 4-palette) transfer-matrix pairs **closes immediately**: no product of length 2 is new. No product has trace_unbounded > 0 and trace_4 = 0. **Consequence (computer-assisted):** no cubic graph that is a necklace (of any length) of 2-poles each with ≤ 12 vertices is a counterexample to Problem 5.1. This includes all G = A ⊕ B with |A|, |B| ≤ 12.
- `free23.py`: h* for all 2-connected {2,3}-graphs with ≥1 degree-2 vertex (Problem 5.1′ and Conjecture C). Results in §7b.

### 7a. m = 14 poles (7589 poles, all done)
Real-types: all-7 (6559), {CL,D,EE,X1,X2} (852), {CL,EE,X1,X2} (113), ∅ (24), {D,EE,X1,X2} (20), {D,EE,PE,PP,X1,X2} (18), {D,EE,PE,PP,X2} (3). No new type appears.
Real ≠ Real4 for exactly 3 poles: `M??CB?WXBGOgE__g?`, `M?AA@?WpECCoEOGW?`, `M?AA@?WpCKKOEOGW?` (all with ports 3,4). In each case the difference is again exactly {D}.
No pole has Real4 ⊆ {D} with D ∈ Real.
Rerunning `necklace.py` on all poles with ≤ 14 vertices gives the same 11 (Real, Real4)-types counting orientations, and the semigroup closes at once with 0 candidates.
**So no necklace (of any length) of 2-poles each with ≤ 14 vertices is a counterexample to Problem 5.1.** This covers in particular every cubic graph A ⊕ B with a 2-edge cut whose sides have ≤ 14 vertices each, i.e. up to 28 vertices (`poles2_upto14.json`).

### 7b. Problem 5.1′ / Conjecture C data (`free23.py`, log `free23_upto12.log`)
Scope: all 2-connected graphs with degrees in {2,3}, at least one degree-2 vertex, on 5 ≤ n ≤ 13 vertices, generated by `geng -C -d2 -D3 n` and filtered to non-cubic.

| n | h* = 3 | h* = 4 | h* = ∞ |
|---|---|---|---|
| 5 | 4 | 0 | 0 |
| 6 | 8 | 0 | 0 |
| 7 | 15 | 2 | 1 (`FEhv?`, checked isomorphic to P*) |
| 8 | 41 | 3 | 0 |
| 9 | 110 | 5 | 0 |
| 10 | 317 | 14 | 0 |
| 11 | 981 | 30 | 0 |
| 12 | 3265 | 75 | 0 |
| 13 | 11408 | 271 | 0 |

- **No h* ≥ 5 occurs, so Problem 5.1′ holds for n ≤ 13.** **Conjecture C holds for n ≤ 13**: P* is the only non-good-colourable such graph.
- n = 14 (43,418 graphs) was started but had not finished when this was written, because of machine load.
- Via Theorem B this verifies Problem 5.1 for **every cubic graph with a bridge all of whose 2-edge-connected components have ≤ 13 vertices**. Such graphs have unboundedly many vertices: components are glued along a bridge tree of any size.

## What was actually proved (precise)
1. Lemma 1.1 (local structure), Lemma 2.1 (strands alternate two colours; closed strands are even), Lemma 2.2 (h(G) = min_s χ(Q_s); colourability ⇔ some Q_s is loopless), Lemma 2.3 (special case with an even 2-factor and a bipartite cycle-graph gives h ≤ 4).
2. Lemma 3.1: h(G) ≤ χ(Γ_c) for every 2-homogeneous c.
3. Lemma 4.1: split structures ⇔ 4-colourings with a "good pairing". This generalises Lemma 2.1 of the bipartite paper to all cubic graphs.
4. **Theorem B** and Corollary B1: for bridged cubic graphs, h is controlled exactly by the good-colouring numbers h* of the 2-edge-connected components. Problem 5.1 ⇔ (bridgeless cubic case) ∧ (Problem 5.1′ for 2-connected {2,3}-graphs with a degree-2 vertex).
5. **Theorem P**: an exact gluing criterion across 2-edge cuts via 7 interface patterns. Corollary P2: in a minimal counterexample, every 2-homogeneous colouring is non-CL at every 2-edge cut with simple closures.
6. Computer-assisted:
   - no necklace of ≤ 14-vertex 2-poles is a counterexample (any length);
   - D ∈ Real \ Real4 occurs, first at 10 vertices;
   - Problem 5.1 holds for every bridged cubic graph whose 2-edge-connected components have ≤ 13 vertices (Theorem B plus §7b);
   - Conjecture C holds up to 13 vertices.

Problem 5.1 itself is **not** proved, and neither is any new infinite class beyond Lemma 2.3 and Lemma 4.1 (which are conditional "if a structure exists" statements).

## What blocks the rest
- No colour-free property X was found that is *both* equivalent to colourability and constructive for 4 colours. The quotient characterisation is equivalent but not constructive. Split structures are constructive but not equivalent: there are h = 4 graphs with no split structure from n = 8 on, and det-extremal graphs such as Heawood have no neighbourhood 2-colouring at all.
- 2-edge cuts: forcing gadgets for the six non-CL patterns do not exist among small poles, so minimality arguments only remove the CL case.
- D-pattern poles show that 4-colourability is not "local" for 2-poles. Any proof must use global information about the other side of a cut. **[GAP]** It is open beyond 14 vertices whether some 2-pole B has D ∈ Real(B) and Real4(B) ⊆ {D}. Together with a D-deficient pole A, such a B would give a counterexample with a 2-edge cut.

## Useful lemmas (independently checkable)
- Lemma 2.2 (quotient), Lemma 3.1 (merging), Lemma 4.1 (split ⇔ paired 4-colouring), Theorem B (bridge decomposition), Theorem P (2-edge-cut gluing criterion), Corollary P2. Proofs are above; each is elementary.
- W5 = K4 with one subdivided edge has h* = 3 and is a "universal" pendant: attaching it makes a vertex's third neighbour free.
