# Attempt: Strategy C (reduction / minimal counterexample)

## Summary (3 lines)
Attempted to reduce an arbitrary non-admissible nonzero boundary to a boundary with 2-vertex support, where bicriticality applies directly.
Proved: (i) for every cubic graph and both groups, a boundary supported on {u,v} is admissible iff G-u-v is 3-edge-colourable, so "almost-A-connected implies bicritical" (the converse of Problem 7.1) holds for every class-2 cubic graph; (ii) for 3-vertex supports, Z2^2- and Z4-admissibility are equivalent, do not depend on the values, and hold when G-x-y is colourable and z is a neighbour of x or y (more generally, under a Kempe-chain condition); (iii) a cycle-cover characterization of Z2^2-boundaries c·1_S.
Verdict: PARTIAL. The full problem (supports of size >= 3 that are not covered above) is not proved. The Kempe condition for 3-supports was checked by computer on every bicritical snark with at most 22 vertices; its general proof is open.

## Statement as attacked (verbatim)
"Every bicritical snark is almost-Z_2^2-connected and almost-Z_4-connected."
Definitions (source, arXiv:2511.02892, Problem 7.1). A snark is cubic, not 3-edge-colourable, cyclically 4-edge-connected, with girth >= 5. A snark is bicritical if G-u-v is 3-edge-colourable for all distinct u,v. A zero-sum b: V -> A is admissible if b = ∂f for some f: E -> A\{0}, where ∂f(x) = Σ_out f - Σ_in f. G is almost-A-connected if every zero-sum b ≠ 0 is admissible (and b = 0 is not).

Conventions. Graphs are finite, simple and cubic unless stated otherwise. A "colouring" means a proper 3-edge-colouring, with colours identified with the nonzero elements {1,2,3} of Z2^2 = F_2^2 (1+2 = 3). supp b = {x : b(x) ≠ 0}. An f: E -> A\{0} is called a *realization* of b if ∂f = b.

## Argument

### 0. Basic facts used throughout

**F1 (orientation).** Admissibility does not depend on the orientation (negate f on reversed edges). For Z2^2 orientation plays no role at all.

**F2 (automorphisms).** If σ ∈ Aut(A) and ∂f = b, then ∂(σ∘f) = σ∘b and σ∘f is nowhere-zero. So b is admissible iff σ∘b is admissible. Aut(Z2^2) = GL_2(F_2) ≅ S_3 acts as the full symmetric group on {1,2,3}. Aut(Z4) = {±1}. Graph automorphisms act in the same way.

**F3 (vertex rule for Z2^2).** Let x be a vertex and p,q,r ∈ Z2^2\{0} the values on its three edges.
- If p+q+r = 0, then p,q,r are pairwise distinct: p = q would force r = 0.
- If p+q+r = c ≠ 0, then the pattern is {s,s,c} for some s ≠ 0, where s = c (pattern {c,c,c}) is allowed. Proof: the three values cannot all be distinct, since then their sum is 1+2+3 = 0. So two of them are equal, say p = q, and then r = c.
In particular, for cubic G, a nowhere-zero Z2^2-flow is exactly a 3-edge-colouring.

**F4 (Tutte).** For every finite graph H (loops and multiple edges allowed) and every finite abelian group A, the number of nowhere-zero A-flows of H depends only on |A| (it is the flow polynomial evaluated at |A|; Tutte 1954). In particular H has a nowhere-zero Z4-flow iff it has a nowhere-zero Z2^2-flow.

**F5 (coset reformulation, used only as orientation).** Fix any f0 with ∂f0 = b. Then b is admissible iff the coset f0 + F(G,A) of the flow group contains a nowhere-zero vector. So "almost-A-connected" says: every coset of F(G,A) except F(G,A) itself contains a nowhere-zero vector. For A = Z2^2 = F_4 (additively), F(G,A) is the F_4-cycle code of G. I did not find a parity or Nullstellensatz handle: the counts N_b of realizations for the Petersen graph have no parity or mod-3 regularity (attempts/C_scratch/counts.py).

### 1. Lemma K (converting Z2^2-flows to Z4-flows with control of parity and sign)

**Lemma K.** Let H be any graph (multi-edges allowed) with a fixed orientation, let φ be a nowhere-zero Z2^2-flow on H, and let κ ∈ Z2^2\{0}. Then there is a nowhere-zero Z4-flow g on H such that g(e) is odd iff φ(e) ≠ κ. Moreover, write D = {e : φ(e) ≠ κ} and fix any decomposition of D into edge-disjoint cycles. For any cycle Q of that decomposition, there is another such flow g' that agrees with g off Q and satisfies g'(e) = g(e)+2 for e ∈ Q. Finally, -g is also such a flow.

*Proof.* Let λ, μ: Z2^2 -> Z2 be linear with ker λ = {0,κ} and μ(κ) = 1. Then (λ,μ) is a linear bijection Z2^2 -> Z2^2. The maps λ∘φ and μ∘φ are Z2-flows, since ∂(λ∘φ) = λ∘∂φ = 0. So D = supp(λ∘φ) = {e : φ(e) ∉ {0,κ}} = {e : φ(e) ≠ κ} and C = supp(μ∘φ) are even subgraphs. Since φ is nowhere-zero and (λ,μ) is injective, D ∪ C = E. Every even subgraph is an edge-disjoint union of cycles. Orient each cycle of a fixed decomposition of D and of C. Let χ_D(e) = ±1 on D (+1 if the cycle traverses e along its orientation, -1 otherwise) and 0 off D; define χ_C the same way. Both are Z-flows. Put g = χ_D + 2χ_C mod 4. This is a Z4-flow. On D it is odd, hence ≠ 0. On C\D it is ±2 = 2 ≠ 0. Reversing the orientation of one cycle Q of D changes g by -2χ_D on Q, i.e. by 2 mod 4 on each edge of Q, and leaves all other edges unchanged. □

So, given φ and an edge e0: choosing κ = φ(e0) makes g(e0) = 2. Choosing κ ≠ φ(e0) makes g(e0) odd, and replacing g by -g if needed gives g(e0) = 1 or g(e0) = 3 as desired.

### 2. Theorem 1 (2-vertex supports, both groups)

**Theorem 1.** Let G be a cubic graph and u ≠ v vertices.
(a) Let c ∈ Z2^2\{0}. If c(1_u+1_v) is Z2^2-admissible, then G-u-v is 3-edge-colourable. Conversely, if G is not 3-edge-colourable and G-u-v is 3-edge-colourable, then c(1_u+1_v) is Z2^2-admissible for every c ≠ 0.
(b) The same statements hold for a(1_u - 1_v), a ∈ Z4\{0}, with Z4 in place of Z2^2.

*Proof of (a), ⇒.* Let f realize c(1_u+1_v). Every w ∉ {u,v} has ∂f(w) = 0, so by F3 the three values at w are distinct. Restricted to G-u-v, the values at each vertex therefore remain pairwise distinct. So f|_{E(G-u-v)} is a proper colouring with colours {1,2,3}. (Class 2 is not needed here.)

*Proof of (a), ⇐.* Let ψ be a colouring of G-u-v with colours {1,2,3}. We extend it to f: E -> {1,2,3}.
- For an edge uw or vw with w ∉ {u,v} where w is adjacent to exactly one of u,v: w has degree 2 in G-u-v, with two distinct colours. Give the edge the third colour.
- If w is adjacent to both u and v: w has degree 1 in G-u-v, with colour a. Give uw and vw the two other colours, in either order.
After this, every w ∉ {u,v} sees three distinct colours, so ∂f(w) = 0.

Case u, v not adjacent. In Z2^2 every edge contributes twice to Σ_x ∂f(x), so Σ_x ∂f(x) = 0 and hence ∂f(u) = ∂f(v) =: s. If s = 0, then f is a nowhere-zero Z2^2-flow, so G is 3-edge-colourable (F3), a contradiction. So s ≠ 0 and f realizes s(1_u+1_v). By F2 (S_3 is transitive on nonzero elements), some σ∘f realizes c(1_u+1_v) for each c ≠ 0.

Case u ~ v. Let p1,p2 be the values on the other two edges at u, and r1,r2 those at v. Whatever value t is put on uv, the identity ∂f(u) = ∂f(v) forces p1+p2 = r1+r2 =: s'. If s' ≠ 0, put t = s'. Then ∂f(u) = ∂f(v) = 0 and f is a nowhere-zero flow, a contradiction. Hence s' = 0, so p1 = p2 and r1 = r2. Put t = c. Then ∂f(u) = ∂f(v) = c. □

*Proof of (b).* Let G' = G + e, where e is a new edge u–v (parallel if u ~ v), oriented v -> u.
- If f realizes a(1_u-1_v) over Z4, set f(e) = a. At u the boundary is a - a = 0, and at v it is -a + a = 0. So G' has a nowhere-zero Z4-flow. By F4 it has a nowhere-zero Z2^2-flow φ. Then φ|_G realizes φ(e)(1_u+1_v) (characteristic 2). By (a, ⇒), G-u-v is colourable.
- Conversely, assume G is class 2 and G-u-v is colourable. By (a, ⇐) take f realizing (any) c(1_u+1_v) over Z2^2, and set φ = f ∪ {e ↦ c}, a nowhere-zero Z2^2-flow on G'. Apply Lemma K with κ = φ(e) if a = 2, and with κ ≠ φ(e) if a is odd; negate if necessary. This gives a nowhere-zero Z4-flow g on G' with g(e) = a. Then ∂(g|_G)(u) = a and ∂(g|_G)(v) = -a. □

(Theorem 1 was also checked by computer on all connected class-2 cubic graphs with at most 12 vertices, for both groups: attempts/C_scratch/small_cubic.py, outputs n10.txt and n12.txt, flag T1 = True everywhere.)

**Corollary 2 (the converse of Problem 7.1).** Let G be a class-2 cubic graph and A ∈ {Z2^2, Z4}. If G is almost-A-connected, then G-u-v is 3-edge-colourable for all u ≠ v. In particular an almost-A-connected snark is bicritical. Conversely, every bicritical snark has all its 2-support boundaries admissible, for both groups.
*Proof.* Almost-A-connectivity makes every c(1_u+1_v) (resp. a(1_u-1_v)) admissible. Apply Theorem 1, ⇒. The converse statement is Theorem 1, ⇐. □

This proves, for all class-2 cubic graphs, the "opposite direction" that Ulyanov observed computationally (Tietze's graph, all 24-vertex snarks, the critical non-bicritical 32-vertex snarks), and that our pipeline observed for all non-bicritical snarks on 20–28 vertices. It also shows that bicriticality is exactly the 2-support part of the conjecture. **Problem 7.1 is therefore equivalent to: in a class-2 cubic graph, if all 2-support boundaries are admissible, then all nonzero zero-sum boundaries are admissible.** (By Nedela–Škoviera, a class-2 cubic graph in which every G-u-v is colourable is automatically cyclically 4-edge-connected with girth >= 5. This was recorded in the lit check; I did not re-derive it. It is not needed for the statements above.)

### 3. Three-vertex supports

**Lemma 3 (shape of 3-supports).** For Z2^2, a zero-sum b with supp b = {x,y,z} takes three distinct values: a+a+c = c ≠ 0, so equal values are impossible. For Z4, the zero-sum triples of nonzero elements are exactly the arrangements of {1,1,2} and {3,3,2}: 1+3+c = 0 forces c = 0, and 2+2+c = 0 forces c = 0.

**Lemma 4 (3-supports: value-independence and Z2^2 ⇔ Z4).** Let G be cubic and x,y,z distinct. Let G+w be G with a new vertex w adjacent to x, y and z. The following are equivalent:
(i) some Z2^2-boundary with support exactly {x,y,z} is admissible;
(ii) all six Z2^2-boundaries with support exactly {x,y,z} are admissible;
(iii) G+w has a nowhere-zero Z2^2-flow;
(iv) some Z4-boundary with support exactly {x,y,z} is admissible;
(v) all six Z4-boundaries with support exactly {x,y,z} are admissible.

*Proof.*
- (i) ⇔ (ii): S_3 = Aut(Z2^2) acts transitively (in fact regularly) on the six injective maps {x,y,z} -> {1,2,3}. Apply F2.
- (i) ⇒ (iii): Let f realize b, with the edges of w oriented out of w. Set the value on wx to be b(x), and similarly for y and z. At x the boundary becomes b(x) + b(x) = 0 (characteristic 2). At w the sum is b(x)+b(y)+b(z) = 0.
- (iii) ⇒ (i): Restrict the flow to G. The values on the three w-edges are distinct (F3, with w proper), so the restriction realizes a boundary supported exactly on {x,y,z}.
- (iii) ⇒ (v): Let φ be a nowhere-zero Z2^2-flow on G+w, and let t ∈ {x,y,z} be the vertex that should receive the value 2; call the other two s and s'. Apply Lemma K with κ = φ(wt), all w-edges oriented out of w. Then g(wt) = 2, and g(ws), g(ws') are odd. Their sum is 2 (conservation at w), so g(ws) = g(ws') ∈ {1,3}. Thus g|_G realizes a boundary with value 2 at t and equal odd values at s and s'. The boundary at s is g(ws): the edge ws is oriented w→s, so 0 = ∂_{G+w}g(s) = ∂_G(g|_G)(s) - g(ws). Similarly at t the boundary is g(wt) = 2. Negating g gives the other odd value. So both Z4-boundaries with value 2 at t are admissible, for each of the three choices of t. That covers all six boundaries of Lemma 3.
- (v) ⇒ (iv) is trivial.
- (iv) ⇒ (iii): Extend the realization to G+w as in (i) ⇒ (iii), obtaining a nowhere-zero Z4-flow on G+w. Then apply F4. □

(Checked numerically on all class-2 cubic graphs with 10 vertices: attempts/C_scratch/check3.py, 0 violations.)

**Lemma 5 (Kempe criterion for 3-supports).** Let G be cubic, x,y,z distinct, and c ≠ 0. Let f0 realize c(1_x+1_y) over Z2^2. For d ∈ Z2^2\{0,c}, let H_d(f0) be the spanning subgraph of edges e with f0(e) ≠ d.
(a) x and y lie in the same component K_d(f0) of H_d(f0).
(b) If z ∈ K_d(f0) for some d ≠ c, then every boundary supported on {x,y,z} is admissible for both Z2^2 and Z4.

*Proof.* (a) By F3, a proper vertex w (b = 0) has three distinct values, so its degree in H_d is 2. At x, with pattern {s,s,c} and c ≠ d: if s = d the degree is 1, and if s ≠ d the degree is 3 (both s-edges and the c-edge). The same holds at y. So x and y are the only odd-degree vertices of H_d. Every component has an even number of odd-degree vertices, so x and y are in the same component.
(b) Let P be an x–z path in K_d(f0). Then f = f0 + d·1_P is nowhere-zero, because f0(e) ≠ d on P. Its boundary is ∂f = c1_x + c1_y + d1_x + d1_z = (c+d)1_x + c1_y + d1_z. The values c+d, c, d are distinct and nonzero. Now apply Lemma 4. □

**Theorem 6 (3-supports containing an edge).** Let G be cubic and not 3-edge-colourable, and let x,y,z be distinct with z adjacent to x. If G-x-y is 3-edge-colourable, then every Z2^2- and every Z4-boundary with support {x,y,z} is admissible. In particular, in a bicritical snark every boundary whose support is a 3-set inducing at least one edge is admissible, for both groups.
*Proof.* By Theorem 1, take a realization f0 of c(1_x+1_y). Choose d ∉ {0, c, f0(xz)}; such d exists among the three nonzero elements. Then xz ∈ H_d(f0), so z ∈ K_d(f0) (the component of x, by Lemma 5(a)). Apply Lemma 5(b). If instead z ~ y, swap the roles of x and y. In a bicritical snark G-u-v is colourable for every pair, and a 3-set inducing an edge has, after relabelling, z ~ x with y the remaining vertex. □

**Conjecture KC (Kempe cover; computational support only).** If G is a class-2 cubic graph, G-x-y is 3-edge-colourable and z ∉ {x,y}, then there exist a realization f0 of c(1_x+1_y) and d ≠ c with z ∈ K_d(f0).
KC would imply that every 3-support boundary is admissible in every bicritical snark (Lemma 5). More generally, it would imply that in any class-2 cubic graph a 3-support {x,y,z} can be non-admissible only if all three of G-x-y, G-x-z, G-y-z are non-colourable.
Evidence:
- KC holds for every pair {x,y} and every z in all bicritical snarks with 10, 18, 20 and 22 vertices (6 graphs). For every pair, the union over all realizations f0 and both d of K_d(f0) is the whole vertex set.
- KC holds for every colourable pair in the first 5 non-bicritical 20-vertex snarks.
- The weaker consequence ("a non-admissible 3-support has all three pairs non-colourable") holds in all three tested class-2 graphs on 10–12 vertices that have non-colourable pairs, including graphs with bridges and triangles.
See attempts/C_scratch/kempe3.py, kempe_cover_nb.py, check3b.py and kempe_log.txt.

**Why KC is not proved [GAP].** Let f0 realize c(1_x+1_y), and suppose z ∉ K_α ∪ K_γ ({c,α,γ} = {1,2,3}). Then z lies on a c/α-cycle and on a c/γ-cycle that both avoid x and y. Kempe swaps along cycles that avoid x and y, and along any component of H_c (which is boundary-neutral, since x and y have even H_c-degree), preserve the boundary and can merge components. However, I found no argument that some sequence of swaps, or some colouring outside the Kempe class, must bring z into K_d. Swapping the α/γ-chain of z through x only moves the defect (it produces state (P,c,c) at (x,y,z)) and does not by itself give a 3-defect state. In the language of the multipole M = G-x-y-z (9 dangling edges): an escaping Kempe chain from the proper vertex in a colour pair containing the common defect type c always produces a 3-defect state (by the parity lemma). Failure therefore means: in every 2-defect colouring of M, the proper vertex is "Kempe-locked" for both colour pairs containing c. Excluding this would need a global argument that I do not have.

### 4. Boundaries of the form c·1_S (Z2^2)

**Lemma 7.** Let G be cubic, S ⊆ V with |S| even and nonzero, and c ∈ Z2^2\{0}. Then c·1_S is admissible iff G contains a family 𝒬 of vertex-disjoint cycles covering V\S such that each cycle of 𝒬 contains an even number of vertices of V\S.
*Proof.* For a nowhere-zero f, write C_k = f^{-1}(k). Evaluate ∂f under the functional vanishing exactly on {0,k}: deg_{C_k}(v) is odd iff ∂f(v) ∈ {0,k}. (Conversely, these parities determine ∂f(v) = Σ_k (deg_{C_k}(v) mod 2)·k, using 1+2+3 = 0.)
- (⇒) Let {c,α,γ} = {1,2,3} and J = C_α ∪ C_γ. At v ∉ S, deg_{C_α} = deg_{C_γ} = 1, so deg_J = 2. At v ∈ S, deg_{C_α} and deg_{C_γ} are even with sum ≤ 3, so deg_J ∈ {0,2}. Hence J is a disjoint union of cycles covering V\S. Walking along a cycle of J, the colour (α or γ) changes exactly at vertices of V\S (there the two J-edges have distinct colours), and stays the same at vertices of S (two even degrees summing to 2 means 2+0). A closed walk changes colour an even number of times.
- (⇐) Colour each cycle of 𝒬 alternately α/γ, switching exactly at vertices of V\S. This is consistent because the number of switches is even. Colour all remaining edges c. Then:
  - v ∉ S lies on a cycle and gets {α,γ,c}, sum 0;
  - v ∈ S on a cycle gets {s,s,c}, sum c;
  - v ∈ S off the cycles gets {c,c,c}, sum c. □
For S = {u,v} this recovers Theorem 1(a) in the form "G-u-v has a 2-factor-like even cycle structure".

### 5. Minimal-counterexample analysis: what one gets (Z2^2)
Let G be a bicritical snark and b a non-admissible nonzero Z2^2-boundary with |supp b| = k minimal. Then:
- k >= 3 by Theorem 1;
- if k = 3, supp b induces no edge (Theorem 6), and for each ordering (x,y;z) of the support, z ∉ K_d(f0) for every realization f0 of c(1_x+1_y) and every d ≠ c (Lemma 5);
- for k >= 3, take w,x ∈ S with b(x) ≠ b(w) =: d. (Such a pair exists unless b = c·1_S; in that case b + c(1_x+1_w) is used instead.) Then b' = b + d(1_x+1_w) has support S\{w}, is nonzero, and is therefore admissible. Every realization f' of b' separates x from w in H_d(f'). If two vertices were joined in H_d(f'), adding d along a path would realize b.
I could not turn these separation constraints into a contradiction for k >= 4. The constraints are "for all realizations", and the realizations of b' are not controlled beyond Kempe moves. Moreover, the move graph on nowhere-zero f under single-edge changes is trivially connected, so plain "move-connectivity" (approach (i) in the brief) carries no information. All difficulty lies in the existence question.

## What was actually proved (precise)
1. **Theorem 1** (any cubic G, both groups): b = c(1_u+1_v) (Z2^2), resp. a(1_u-1_v) (Z4), admissible ⇒ G-u-v colourable. If G is class 2, the converse holds for every nonzero c (resp. a).
2. **Corollary 2**: For class-2 cubic G and A ∈ {Z2^2, Z4}: almost-A-connected ⇒ every G-u-v is 3-edge-colourable (bicritical). Problem 7.1 is equivalent to "for class-2 cubic graphs, admissibility of all 2-support boundaries implies admissibility of all nonzero zero-sum boundaries".
3. **Lemma 4**: for 3-supports, admissibility is independent of the values and of the group (Z2^2 vs Z4), and is equivalent to G+w having a nowhere-zero 4-flow.
4. **Lemma 5 + Theorem 6**: Kempe criterion. In a bicritical snark, every boundary (either group) whose support is a 3-set containing an edge of G is admissible.
5. **Lemma 7**: the cycle-family characterization of Z2^2-admissibility of c·1_S.
6. Lemma K (Z2^2 -> Z4 flow conversion with parity and sign control).

Not proved: the statement of Problem 7.1 itself, nor even the full 3-support case for bicritical snarks (open modulo Conjecture KC).

## What blocks the rest
- 3-supports with independent support: this needs Conjecture KC (or another route to a nowhere-zero 4-flow of G+w from the colourability of G-x-y). It is computationally true on all tested graphs, but Kempe arguments do not control which vertices are reachable.
- Supports of size >= 4: no gadget reduces them to flows on a single auxiliary graph with full symmetry. For 2- and 3-supports, Aut(Z2^2) ≅ S_3 acts transitively on the value patterns, which is what makes Theorem 1 and Lemma 4 work. For |S| >= 4 the value pattern matters: e.g. c(1_{x1}+1_{x2}) + d(1_{y1}+1_{y2}) vs c(1_{x1}+1_{y2}) + d(1_{y1}+1_{x2}). The minimal-counterexample constraints ("every realization of each smaller b' separates two vertices in a Kempe subgraph") do not close. The Z4 case has fewer symmetries, but Lemma K transfers Z2^2 results to Z4 whenever the auxiliary-graph formulation exists (2- and 3-supports).
- Polynomial / parity methods: the realization counts have no parity structure (Petersen data), so a Chevalley–Warning style "count is odd" argument fails as is.

## Useful lemmas (independently checkable, with proofs above)
- F3 (vertex rule), Lemma K (Z2^2 -> Z4 conversion), Theorem 1, Corollary 2, Lemma 3, Lemma 4, Lemma 5, Theorem 6, Lemma 7.

## Computational evidence (paths relative to problems/ulyanov-bicritical-snarks-almost-group-connected/attempts/C_scratch/)
- small_cubic.py: exact boundary sets (bitset DP over 4^n boundaries) for all connected cubic graphs with n <= 12 (generated with nauty geng, built locally; the tools/ binary is a Linux ELF). Outputs: n10.txt and n12.txt. Theorem 1 (T1) verified for both groups. For every class-2 graph: almost-connected ⇔ all G-u-v colourable (only Petersen is almost-connected; all others have a non-admissible 2-support).
- check3.py: Lemma 4 verified on n = 10 class-2 graphs. check3b.py: "non-admissible 3-support ⇒ all three pairs non-colourable" holds on the class-2 graphs with 10 and 12 vertices that were tested.
- kempe3.py and kempe_cover_nb.py; log in kempe_log.txt: Conjecture KC holds (full Kempe cover for every pair) in all bicritical snarks with n ≤ 22 and in 5 non-bicritical 20-vertex snarks (every colourable pair).
- counts.py: realization counts N_b for Petersen (no parity or mod-3 pattern).

## Claims
- C1 (PROVED): For every cubic G, A ∈ {Z2^2, Z4}, u ≠ v: if some boundary supported on {u,v} is A-admissible, then G-u-v is 3-edge-colourable. If G is class 2 and G-u-v is colourable, all boundaries supported on {u,v} are admissible.
- C2 (PROVED): A class-2 cubic graph that is almost-Z2^2-connected or almost-Z4-connected has every G-u-v colourable. Hence non-bicritical snarks are never almost-A-connected, for either group (the "converse direction" in the source).
- C3 (PROVED): Problem 7.1 ⇔ [in class-2 cubic graphs, all 2-supports admissible ⇒ all nonzero zero-sum boundaries admissible].
- C4 (PROVED): For 3-vertex supports, Z2^2- and Z4-admissibility coincide, are value-independent, and are equivalent to G+w having a nowhere-zero 4-flow.
- C5 (PROVED): In a bicritical snark, every boundary (either group) supported on a 3-set that contains an edge of G is admissible.
- C6 (CONJECTURE, computer-supported for n ≤ 22): Kempe cover KC. It would give all 3-supports in bicritical snarks.
- C7 (NOT PROVED): Problem 7.1 itself.
