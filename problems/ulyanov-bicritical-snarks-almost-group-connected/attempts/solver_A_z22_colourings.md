# Attempt: Strategy A (the Z2^2 half via edge-colourings with defects)

## Summary (3 lines)
Attempted: almost-Z2^2-connectivity of bicritical snarks, by reading admissible boundaries as 3-edge-colourings with prescribed local defects and working with colourings of G-u-v, edge moves and Kempe switches.
Proved: (A) for every cubic class-2 graph, a 2-supported nonzero boundary on {u,v} is admissible iff G-u-v is 3-edge-colourable, in **both** Z2^2 and Z4. So the converse of Problem 7.1 holds in full, and Problem 7.1 is equivalent to "2-supported admissibility implies admissibility of every nonzero b". (B)-(E) Z2^2-admissibility in bicritical snarks of every b whose support S has |S|=3 and two vertices at distance <= 2, every b with |S|<=4 and G[S] connected (here criticality is enough), and every b of type α(1_x+1_y)+β(1_u+1_v) with β≠α and uv ∈ E.
Verdict: **PARTIAL.** The converse direction is proved completely (both groups). The forward direction is proved only for these small or local supports. The general case, already for three pairwise far-apart support vertices, is open.

## Statement as attacked (verbatim)
Problem 7.1 (Ulyanov, arXiv:2511.02892): "Every bicritical snark is almost-$\mathbb{Z}_2^2$-connected and almost-$\mathbb{Z}_4$-connected."
Snark = cubic, not 3-edge-colourable, cyclically 4-edge-connected, girth >= 5. Bicritical = G-u-v is 3-edge-colourable for all distinct u,v. Almost-A-connected = every $b:V\to A$ with $\sum b=0$, $b\ne0$, equals $\partial f$ for some $f:E\to A\setminus\{0\}$ (and b=0 does not, which is automatic for class-2 cubic graphs).
I attacked the Z2^2 half (Strategy A). I also treated the converse and the 2-supported case for Z4.

## Notation and basic lemmas
G is a loopless cubic graph with n = |V| vertices (n even), and K = Z2^2∖{0} = {α,β,γ}, where α+β+γ = 0 and every element is its own inverse. In Z2^2 orientation is irrelevant: ∂f(v) = Σ_{e∋v} f(e). "Colourable" means 3-edge-colourable. A colouring of a subgraph with maximum degree <= 3 is a proper 3-edge-colouring with colour set K.

**Lemma 0 (local patterns).** For a, b, c ∈ K, a+b+c = 0 iff {a,b,c} = K, and a+b+c = d ≠ 0 iff the multiset is {d,d,d} or {d,s,s} with s ≠ d.
*Proof.* Enumerate the 10 multisets: {d,d,d} gives d; {d,s,s} gives d; {α,β,γ} gives 0. ∎

**Parity vector.** For nowhere-zero (nz) f and a vertex v, let π_f(v) ∈ F_2^K, where π_f(v)_c = |{e∋v : f(e)=c}| mod 2. Its weight is odd (it is ≡ 3), so π_f(v) ∈ {e_α, e_β, e_γ, 𝟙}, where 𝟙 = (1,1,1). By Lemma 0, ∂f(v) = 0 iff π_f(v) = 𝟙, and ∂f(v) = c iff π_f(v) = e_c. So a nz f with ∂f = b is exactly a 3-edge-colouring in which every vertex v with b(v) = c ≠ 0 is a *defect* of pattern (c;s,s) or (c,c,c), and every other vertex is rainbow ("proper").

**Lemma 1 (parity lemma).** Σ_v π_f(v) = 0 for every nz f, because each edge contributes e_{f(e)} twice.

**Lemma 2 (symmetry).** Every permutation σ of K extends uniquely to an automorphism of Z2^2, since GL(2,2) ≅ S_3 acts as the full symmetric group on K. If ∂f = b then ∂(σ∘f) = σ∘b.

**Lemma 3 (edge move / T-join move).** Let f be nz with ∂f = b, let d ∈ K, and let J ⊆ E be a T-join contained in E∖f^{-1}(d). Then f' = f + d·1_J is nz and ∂f' = b + d·1_T. In particular, for an edge uv with f(uv) ≠ d, b + d(1_u+1_v) is admissible.
*Proof.* On J, f(e) ≠ d, so f(e)+d ≠ 0. ∂(d·1_J)(v) = d·deg_J(v) = d·1_T(v). ∎

**Lemma 4 (tree lemma).** Let T be a tree in G and D: V→Z2^2 with supp D ⊆ V(T) and ΣD = 0. Define g(e) = Σ_{w∈side} D(w) for e ∈ E(T), where "side" is either component of T−e (both sums agree since ΣD = 0), and g = 0 off T. Then ∂g = D.
*Proof.* For v ∈ V(T), the components of T−v are the far sides of the T-edges at v. So ∂g(v) = Σ_{w≠v} D(w) = D(v), using ΣD = 0 in characteristic 2. For v ∉ V(T), ∂g(v) = 0 = D(v). ∎

**Lemma 5 (realizations of 2-supported boundaries).** Let G be cubic and not colourable, x ≠ y, φ a colouring of G−x−y.
(a) If x ≁ y: give each edge wx or wy (w ∉ {x,y}) a colour missing at w in φ, using a bijection between the edges from w to {x,y} and the missing colours at w. The result f_0 is nz, every w ∉ {x,y} is rainbow, and ∂f_0 = p(1_x+1_y) for some p ∈ K.
(b) If x ~ y: extend in the same way and give xy an arbitrary colour c ∈ K. Then the two non-xy edges at x have equal colours, as do those at y, and ∂f_0 = c(1_x+1_y).
*Proof.* (a) Rainbowness off {x,y} holds by construction. By Lemma 1, π(x)+π(y) = (n−2)𝟙 = 0, so π(x) = π(y). If both equalled 𝟙, f_0 would be a colouring of G, a contradiction. So π(x) = π(y) = e_p. (b) Suppose the two non-xy edges at x had distinct colours a ≠ b. Their colours do not depend on the choice for xy, so we could choose c to be the third colour. Then π(x) = 𝟙, and Lemma 1 gives π(y) = 𝟙, so G would be colourable, a contradiction. Hence the colours are (a,a) at x and (a',a') at y, and π(x) = π(y) = e_c. ∎

Conversely, any nz f with ∂f = c(1_x+1_y) restricts to a colouring of G−x−y, because every remaining vertex is rainbow.

## Theorem A (2-supported boundaries, both groups; full proof)
Let G be cubic and let u ≠ v.
(i) [Z2^2] For c ∈ K: if c(1_u+1_v) is admissible, then G−u−v is colourable. If G is not colourable and G−u−v is colourable, then c(1_u+1_v) is admissible for **every** c ∈ K.
(ii) [Z4] For c ∈ {1,2,3}: if c(1_u−1_v) is Z4-admissible, then G−u−v is colourable. If G is not colourable and G−u−v is colourable, then c(1_u−1_v) is Z4-admissible for every c ∈ {1,2,3}.

*Proof.* (i) ⇒: restricting f to E(G−u−v) gives a colouring, since every vertex other than u, v is rainbow (Lemma 0). ⇐: Lemma 5 gives f_0 with ∂f_0 = p(1_u+1_v). Then σ∘f_0 with σ(p) = c works (Lemma 2).
(ii) ⇒: Let f be a nz Z4-function with ∂f = c(1_u−1_v), where ∂ = out − in. Add a new edge e oriented v→u with f(e) = c. Then ∂ = 0 at u (c − c) and at v (−c + c), so G+e has a nz Z4-flow. By Tutte's theorem (the number of nz A-flows of any graph depends only on |A|; it applies to multigraphs, so u ~ v is fine), G+e has a nz Z2^2-flow h. Its restriction to E(G) is nz with ∂ = h(e)(1_u+1_v). By (i)⇒, G−u−v is colourable.
⇐: By (i), there is a nz Z2^2 h on G with ∂h = α(1_u+1_v). Extend h by h(e) = α on a new edge e = uv; this gives a nz Z2^2-flow on G+e. Let λ_1, λ_2 be a basis of the dual of Z2^2. Then C_i = {e' : λ_i(h(e')) = 1} is an even subgraph, and C_1 ∪ C_2 = E(G+e) because h is nz. Decompose each C_i into edge-disjoint cycles and orient them. This gives integer flows F_i with values in {0,±1} relative to a fixed orientation of G+e and supp F_i = C_i. Then F = F_1 + 2F_2 mod 4 is a Z4-flow. It is nz: on C_1, F is odd; off C_1, F = ±2 = 2. Also F(e) is odd iff λ_1(α) = 1. Choosing λ_1 with λ_1(α) = 0 (then λ_2(α) = 1) gives F(e) = 2. Choosing λ_1(α) = 1 gives F(e) ∈ {1,3}, and replacing F by −F gives the other odd value. So for every d ∈ {1,2,3} there is a nz Z4-flow on G+e with value d on e, oriented v→u. Restricting to G gives ∂_G(u) = d and ∂_G(v) = −d. ∎

**Corollary A1 (converse of Problem 7.1, both groups; full proof).** Let G be a cubic class-2 graph and suppose G−u−v is not colourable for some pair u ≠ v. Then the three nonzero zero-sum boundaries supported on {u,v} are non-admissible, for Z2^2 and for Z4. In particular, a snark that is almost-Z2^2-connected, or almost-Z4-connected, is bicritical.
This explains all of Ulyanov's "opposite direction" observations: Tietze's graph, the 24-vertex snarks and the 32-vertex critical non-bicritical snarks. It also explains this lab's interim data, where every non-bicritical snark on 20–28 vertices fails for both groups. In the recorded non-admissible orbit representatives (e.g. the first 20-vertex record) the 2-supported ones sit exactly on the non-colourable pairs.

**Corollary A2 (reformulation).** For a snark G and A ∈ {Z2^2, Z4}: G is bicritical ⟺ every 2-supported nonzero zero-sum b is A-admissible. So Problem 7.1 is equivalent to: *for snarks, admissibility of all nonzero 2-supported boundaries implies admissibility of all nonzero boundaries.* Equivalently, for Z2^2: bicritical ⟺ for all u ≠ v, the graph obtained by identifying u and v has a nz 4-flow. This identification form is very likely folklore or close to Máčajová–Škoviera arXiv:1709.08111. I did not check that source and claim no novelty for A.

## Theorem B (connected small support, Z2^2; full proof)
Let G be cubic and not colourable. Let b be nonzero zero-sum with S = supp b, |S| ≤ 4 and G[S] connected, and suppose G−x−y is colourable for every edge xy of G[S]. For example, G is a critical (in particular a bicritical) snark. Then b is Z2^2-admissible.

*Proof.* |S| = 1 is impossible, since Σb = 0 and b ≠ 0. |S| = 2 means S = {x,y} with xy ∈ E, and Theorem A(i) applies. Now let |S| ∈ {3,4}. Let T be a spanning tree of G[S], y a leaf of T and x its T-neighbour. Let φ be a colouring of G−x−y with extension f_0 as in Lemma 5(b).
For σ ∈ S_3 define f_σ = σ∘f_0 on E∖{xy} and f_σ(xy) = α. By Lemma 5(b), applied to the colouring σ∘φ, the two non-xy edges at x have equal colour, and likewise at y. So ∂f_σ = α(1_x+1_y) for every σ.
Put D = b + α(1_x+1_y). It is zero-sum with supp D ⊆ S, so Lemma 4 gives g on T with ∂g = D.
- At e = xy: g(xy) = D(y) = b(y) + α, which differs from f_σ(xy) = α because b(y) ≠ 0.
- At e ∈ E(T)∖{xy}: x and y lie on the same side of T−e, so g(e) = β(e) := Σ_{far side} b does not depend on σ. The requirement g(e) ≠ f_σ(e) = σ(f_0(e)) is vacuous if β(e) = 0. Otherwise it excludes exactly the 2 permutations with σ(f_0(e)) = β(e).
There are at most |S|−2 ≤ 2 such edges, so at least 6 − 4 = 2 permutations σ satisfy every constraint. For such σ, f = f_σ + g is nz, and ∂f = α(1_x+1_y) + D = b. ∎
(The counting stops working at |S| = 5, where three constraints can exclude all six permutations.)

## Theorem C (|S| = 3 with an edge, Z2^2; full proof)
Let G be cubic and not colourable, S = supp b = {x,y,z} with xz ∈ E, and G−x−y colourable (x ~ y allowed). Then b is admissible.
*Proof.* Lemma 5 gives f_0 with ∂f_0 = p(1_x+1_y), with z rainbow. Let m = f_0(xz) and change f_0(xz) to some e ∈ K∖{m}. Then π(z) = 𝟙 + e_m + e_e = e_k, where k is the third colour of {m,e}, and π(x) = e_p + e_m + e_e.
- If p = m, any e ≠ m gives π(x) = e_e. The values at (x,y,z) are (e,p,k): three distinct elements.
- If p ≠ m, take e = p. Then π(x) = e_m, and the values (m,p,k) are distinct.
In both cases the boundary is zero outside {x,y,z} and the three values are distinct. Zero-sum b with |S| = 3 also has three distinct values, since b(x) = b(y) would force b(z) = 0. A permutation σ (Lemma 2) maps one assignment to the other. ∎

## Theorem D (|S| = 3 with two support vertices at distance 2, Z2^2; full proof)
Let G be cubic and not colourable, S = {x,y,z} with no edge inside S. Let w be a common neighbour of x and z (so w ∉ S), and suppose G−w−y is colourable. Then b is admissible.

*Proof.* **Step 1 (splitting move).** Let f be nz with ∂f = c'(1_w+1_y), and set s = f(wx), t = f(wz). For d_1 ∈ K∖{c'}, change wx to s + d_1 and wz to t + d_1 + c'. This is allowed (nz) iff s ≠ d_1 and t ≠ d_1 + c'. The resulting boundary is d_1 at x, d_1+c' at z, c' at y and 0 at w: three distinct elements, so b is reached after applying some σ.
The two candidates are d_1 ∈ {u_1, u_2} = K∖{c'}, with u_2 = u_1 + c'. The move fails for both iff {s, t+c'} = {u_1, u_2}. That requires s ≠ c', t ≠ c' and s ≠ t + c'. With s, t ∈ {u_1, u_2} we have s + t ∈ {0, c'}, so s ≠ t + c' forces s = t. Hence **the move fails iff f(wx) = f(wz) ≠ c'** (the fail pattern).

**Step 2 (w ~ y).** Lemma 5(b) gives f(wx) = f(wz) = a, and f(wy) is free. Choosing f(wy) = a gives ∂f = a(1_w+1_y), and the fail pattern does not occur.

**Step 3 (w ≁ y).** Take f from Lemma 5(a) for the pair (w,y), and suppose it shows the fail pattern: f(wx) = f(wz) = a ≠ c'. Then w has pattern (c';a,a), so f(ww_3) = c', where w_3 is the third neighbour of w.
- x is rainbow and x ≁ y, so x's two other edges lie in G−w−y and have colours c' and the third colour.
- In ψ = f restricted to G−w−y, x has degree 1 in E_a ∪ E_{c'}. So its component there is a path P with ends x and u_2 ≠ x.
- Every vertex of G−w−y that is not adjacent to w or y is rainbow and has degree 2 in E_a ∪ E_{c'}. Therefore u_2 ∈ N(w) ∪ N(y). Since u_2 is rainbow in f, exactly one edge e_2 from u_2 to {w,y} carries a colour in {a,c'}, and e_2 ≠ wx.
- Let f' be f with a ↔ c' swapped on E(P) ∪ {wx, e_2}. Then f' is nz, and every vertex other than w and y is still rainbow. So by Lemmas 1 and 5, ∂f' = c''(1_w+1_y) for some c'' ∈ K.
- Now f'(wx) = c'. If e_2 = wz, then f'(wz) = f'(ww_3) = c', so c'' = c' and f'(wx) = f'(wz) = c''. If e_2 = ww_3, then f'(wz) = a ≠ f'(wx). If e_2 is incident to y, then f'(wz) = a ≠ f'(wx).
In every case f' avoids the fail pattern, and Step 1 applies to f'. ∎

**Corollary CD.** In a bicritical snark, every nonzero zero-sum b with |supp b| = 3 and two support vertices at distance ≤ 2 is Z2^2-admissible. Distance 1 is Theorem C. Distance 2 with no edge in S is Theorem D; then the common neighbour lies outside S.

## Lemma P (|S| = 4, two pairs with an edge inside one pair; full proof)
Let G be cubic and not colourable, b = α(1_x+1_y) + β(1_u+1_v) with x, y, u, v distinct, α ≠ β, uv ∈ E and G−x−y colourable. Then b is admissible.
*Proof.* Lemma 5 gives f with ∂f = p(1_x+1_y). Compose with σ such that σ(p) = α and σ(f(uv)) ≠ β. This is possible: if f(uv) = p, any σ with σ(p) = α works, since α ≠ β. Otherwise choose the image of f(uv) among the two elements ≠ α to be the one ≠ β. Then apply Lemma 3 to edge uv with d = β. ∎

## What was actually proved (precise)
1. Theorem A, for every cubic class-2 graph and both groups: a 2-supported nonzero zero-sum b on {u,v} is admissible ⟺ G−u−v is colourable. Hence:
   - (A1) the converse of Problem 7.1 holds completely: a non-bicritical snark is neither almost-Z2^2- nor almost-Z4-connected;
   - (A2) Problem 7.1 ⟺ "2-supported admissibility ⇒ full almost-connectivity".
2. Z2^2-admissibility in bicritical snarks of every nonzero zero-sum b whose support S satisfies one of the following:
   - (a) |S| = 2 (Theorem A);
   - (b) |S| ≤ 4 and G[S] connected (Theorem B; criticality suffices);
   - (c) |S| = 3 and two vertices of S at distance ≤ 2 (Theorems C, D);
   - (d) b = α(1_x+1_y) + β(1_u+1_v) with α ≠ β and uv ∈ E (Lemma P).
3. Nothing new for Z4 beyond the 2-supported case.

## What blocks the rest
- Once the support has vertices far apart, a realization of the target boundary needs Kempe chains that join prescribed vertices. Bicriticality only supplies colourings of G−u−v, with no control over chain structure.
- For |S| = 3 with all pairwise distances ≥ 3: b is admissible iff, for some pair (x,y) ⊂ S and some colouring of G−x−y with defect colour p, the {p,t}-Kempe chain of z (t ≠ p) reaches x or y. Equivalently, the 9-pole G−x−y−z has a boundary colouring in which each of x, y, z sees a non-rainbow triple.
- Lemma 1 restricts the Kempe-closed set of 9-pole boundary states to the types RRR, RPP (the two P's with equal singletons) and PPP. RRR is excluded by class 2. Bicriticality supplies RPP states with R at each of x, y, z. What is missing is an argument that PPP is reachable.
- Experiments: per (triple, pair), ≥ 87.5% of colourings of G−x−y already work (n ≤ 22), and every triple has a pair with a working colouring. "Switch one Kempe cycle at z" repaired all bad colourings for n ≤ 22, but it **fails** in some 26-vertex bicritical snarks (10 unrepaired cases in graph #5 of 4_vertex_critical_snarks.26). So the naive Kempe induction is false.
- The admissible set is not a subgroup. Edge moves (Lemma 3) are the only closure property available, and each needs control of f on the edge used.
- An induction on the distance between support vertices would need a strengthened hypothesis, such as "the defect's singleton edge can be chosen", whose Kempe proof runs into dumbbell-shaped {e,s}-components.

## Useful lemmas (independently checkable)
Lemmas 0–5 above, Theorem A, Theorem B, Theorems C and D, and Lemma P. Each proof is self-contained.

## Computational evidence
Scratch code is in `attempts/A_scratch/` and reads the House of Graphs files in `compute/data_hog/` read-only.
- `verify_lemmas.py`: literal implementations of the constructions in Theorems B and D. Every assertion passed:
  - Theorem D: all 90 / 594 / 594 / 780 instances on the Petersen graph, both Blanuša snarks and the 20-vertex bicritical snark;
  - Theorem B: all connected supports of size 2–4 and all values (1695 / 3051 / 3051 / 3390 instances).
- `verify_D2_kempe.py`: Theorem D run on up to 6 colourings per instance, so that the Kempe branch is exercised (249 / 1137 / 1166 Kempe-branch runs on n = 10, 18, 18). All passed.
- `verify_adj.py`: Theorem C and Lemma P on n = 10, 18 (1080 / 7344 / 7344 instances). All passed.
- `exp1.py`, `exp2.py`, `exp3.py`: the Kempe-chain statistics for pairwise non-adjacent triples (n = 10–22 exhaustive, n = 26 sampled), including the failure of the single-switch repair at n = 26.
- I checked a strong conjecture against compute/results: "b is non-admissible only if every pair in supp b is a non-colourable pair". It is false, with 174948 violating orbit representatives in non-bicritical snarks.

## Claims
- **FULL:** Theorem A (both groups) and Corollary A1: the converse of Problem 7.1 is proved for both groups. Corollary A2 is an exact reformulation of Problem 7.1.
- **PARTIAL (Z2^2):** Theorems B, C, D and Lemma P, i.e. admissibility for the support classes (a)–(d) listed above.
- **NOT PROVED:** Z2^2-admissibility for general supports, in particular |S| = 3 with all pairwise distances ≥ 3, |S| = 4 of type (4,0,0) with G[S] disconnected, and every |S| ≥ 5. Nothing for Z4 beyond 2-supported boundaries. Problem 7.1 remains open.
