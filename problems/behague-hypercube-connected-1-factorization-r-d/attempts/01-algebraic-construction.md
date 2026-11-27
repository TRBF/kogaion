# Attempt: explicit algebraic/recursive construction of a 1-factorization of Q_d with every 3 factors connected

## Summary (3 lines)
**What was attempted.** An explicit algebraic or recursive 1-factorization of Q_d in which every 3 factors have a connected union. Three routes were tried: "twisted" algebraic colour rules, a recursive doubling Q_n -> Q_{n+1}, and colourings invariant under a group of translations (quotient/voltage method).

**What was proved.** Three things, all rigorous:
- **Lift Criterion (Lemma 1).** If a colouring is invariant under a subgroup H of translations, then "every 3 factors connected" can be checked exactly on a quotient with about 2d vertices.
- **Doubling Lemma (Lemma 3).** It says exactly when a matching S of Q_n turns a good factorization of Q_n into a good one of Q_{n+1}.
- **Obstruction lemmas (Lemmas 4-5).** The natural algebraic families fail (directional, group-based and translation-invariant "orthomorphism" Latin squares). Every colour class must use at least d-2 directions.

Using these, compact computer certificates give **r(d)=3 for every d from 11 to 24**. All are re-checked by an independent implementation of Lemma 1; d ≤ 17 are also brute-force checked on the full Q_d. These values were not known before. The run log in Computational evidence lists which d are certified and how.

**Verdict.** PARTIAL. There is no proof of r(d)=3 (or of any constant bound) for all d. The doubling step works every time on computer from Q_3 to Q_11, but no proof is found that a suitable S always exists. That is the precise remaining gap (Conjecture D).

## Statement as attacked (verbatim)
"For each d ∈ ℕ with d ≥ 3, let r=r(d) be the minimal positive integer such that there exists a 1-factorization M of Q_d where the union of any r distinct 1-factors is connected. What is the value of r(d)?" (Behague 2019, Q5; Leader-60 collection, Q2.1). Target here: is r(d)=3 for all d ≥ 3? (Laufer gives r(d) ≥ 3.)

Throughout, a 1-factorization is the same thing as a proper edge colouring of Q_d with d colours. A factorization is called **good** if every 3 colour classes have a connected union. r(d)=3 iff Q_d has a good factorization.

## Argument

### 0. Set-up and a trivial necessary condition
V(Q_n)=F_2^n, and the edges are {x, x+e_j}. Write col(x,j) for the colour of {x,x+e_j}. The colouring is consistent: col(x,j)=col(x+e_j,j). It is proper: j ↦ col(x,j) is a bijection for each x. For a colour set T, X_T is the spanning subgraph formed by the edges with colours in T.

**Lemma 0 (every direction in ≥ n−2 colour classes).** Suppose the factorization is good and n ≥ 3. Then for every direction j, at least n−2 colours occur on edges of direction j.

*Proof.* Suppose three colours T never occur on a direction-j edge. Then no edge of X_T changes coordinate j, so X_T is disconnected. ∎

Consequence: every colour class has to wander through almost all directions. This rules out "block" constructions, in which a colour is confined to a block of directions of size ≥ 3. Examples are Behague-type K_{k,l} products used naively, or colourings where the colour of direction i depends only on coordinates outside a block containing i. It also rules out "separable" colourings, where the direction taken by colour c at x depends only on coordinates outside the set of directions colour c uses. In that case colour c would use at most 4 directions.

### 1. Twisted algebraic rules (route (1) of the strategy)

(i) *Vertex-dependent cyclic shifts fail.* Take col(x,i) = i + f(x) mod n. Consistency means f(x+e_{i}) = f(x) for every i (the colour c=i+f(x) runs over all values as i does). So f is constant and the colouring is directional, which is bad.

(ii) More generally, write col(x,·) = σ_x ∈ S_n. Consistency is exactly σ_{x+e_i}(i) = σ_x(i). If σ_x depends on x only through a linear map A: F_2^n → F_2^m, this becomes the quotient construction of §2. So the "linear rule" idea is exactly the translation-invariant (quotient) setting, and it is analysed there.

### 2. The quotient (voltage) method

Let π: F_2^n → F_2^k be linear and surjective, and put g_j := π(e_j). Assume every g_j ≠ 0. Let Γ be the Cayley multigraph Cay(F_2^k; g_1,…,g_n). Its edges are the pairs (t,j), joining t and t+g_j, and each carries the label j. A **quotient colouring** is a map κ(t,j) ∈ [n] with κ(t,j)=κ(t+g_j,j), such that j ↦ κ(t,j) is a bijection for each t. Its **lift** is col(x,j) := κ(π(x),j).

The lift is consistent: from the other end, κ(π(x)+g_j, j) = κ(π(x), j). It is proper because κ(t,·) is a bijection. So it is a 1-factorization of Q_n, invariant under the translations by H := ker π (dim H = n−k). For T ⊆ [n], let Γ_T be the T-coloured edges of Γ. For a walk P in Γ, set ν(P) := Σ_{edges (t,j) of P} e_j ∈ F_2^n, called the voltage of P.

**Lemma 1 (Lift Criterion).** X_T (in Q_n) is connected ⟺ Γ_T is connected and W_T := {ν(C): C a closed walk in Γ_T} equals H.

Equivalently, X_T is connected ⟺ both of the following hold:
- (a) every direction j carries a T-colour somewhere, that is, ∃t with κ(t,j) ∈ T;
- (b) every h: F_2^k → F_2 that satisfies "for each j, h(t)+h(t+g_j) takes one value over all t with κ(t,j) ∈ T" is affine.

*Proof.* Lifting walks: at x, the edge in direction j has colour κ(π(x),j). So a T-edge (π(x),j) of Γ_T corresponds to the T-edge {x,x+e_j} of X_T. Every walk P in Γ_T starting at π(x) therefore lifts uniquely to a walk in X_T starting at x, and the lift ends at x+ν(P). Conversely, walks in X_T project to walks in Γ_T.

Also π(ν(C)) = Σ g_j over a closed walk = 0, so W_T ⊆ H. W_T is closed under addition: if C, C' are closed walks and P joins their base points, then ν(C·P·C'·P⁻¹) = ν(C)+ν(C'). It also does not depend on base points: ν(PCP⁻¹) = ν(C).

(⇐) Let x, y ∈ F_2^n. Take a walk P in Γ_T from π(x) to π(y). Its lift ends at y' = x+ν(P), and π(y') = π(y), so y+y' ∈ H = W_T. Take a closed walk C at π(y) with ν(C) = y+y'. The lift of P·C from x ends at y.

(⇒) The projection of a connected spanning subgraph is connected, because π is onto. For z ∈ H, a path in X_T from 0 to z projects to a closed walk with voltage z.

For (a)+(b): Suppose X_T is connected and h satisfies the hypothesis of (b), with constants f(j). Then H̃(x) := h(π(x)) + Σ_j f(j)x_j is constant along every T-edge, hence constant on Q_n. So h∘π is affine, and therefore h is affine (π is onto). Condition (a) is clear.

Conversely, suppose X_T is disconnected.
- If Γ_T is disconnected, take a component C. Then h = 1_C satisfies the hypothesis of (b) with f ≡ 0. If 1_C were affine, C would be an affine hyperplane {λ = ε} with no T-edge crossing it, so λ(g_j)=0 for every j occurring in Γ_T. By (a) that is every j, contradicting the fact that the g_j span F_2^k.
- If Γ_T is connected and W_T ⊊ H, choose a linear f on F_2^n with f|_{W_T}=0 and f|_H ≢ 0. Then f sums to 0 around every cycle of Γ_T, so there is h with h(t)+h(t+g_j)=f(j) on all T-edges. If h were affine with linear part λ, then f(j)=λ(g_j) for every j (using (a)), so f = λ∘π would vanish on H. That is a contradiction.
∎

Since ν is linear on edge sets mod 2, W_T is spanned by the fundamental-cycle voltages of any spanning tree. So the criterion amounts to one GF(2) rank computation on a graph with 2^k vertices. **Counting consequence:** Γ_T is cubic on 2^k vertices, so dim W_T ≤ 2^{k−1}+1. Good lifts therefore need 2^{k−1}+1 ≥ n−k, that is, a quotient of size about 2n. This cannot be pushed below Θ(n).

**Lemma 2 (Latin-square quotients).** Let N=2^m, with directions indexed by V=F_2^m. Put π(x) = (s(x),p(x)), where s(x)=Σ_{a: x_a=1} a and p(x)=|x| mod 2. Then g_a = (a,1), and Γ = K_{N,N}: row u=(u,0) is joined to column w=(w,1) by the edge of direction a=u+w. A proper N-colouring of Γ is exactly a Latin square L of order N with rows and columns indexed by F_2^m. **Every such Latin square lifts to a 1-factorization of Q_N.** The lift colours {x, x+e_a} by L(s(even end), s(odd end)).

Here dim H = N−m−1 and the cycle space of Γ_T has dimension N+1, so there are m+2 dimensions to spare. For n < N one uses only the directions a ∈ A ⊂ V with |A|=n. The quotient is then an n-regular bipartite "bi-Cayley" graph and the colouring is an n-edge-colouring. This is the `bip` mode of the code below.

### 3. Obstructions for the natural algebraic squares

**Lemma 4 (group-based squares fail).** Let L(u,w) = σ(u)∗τ(w) for a group (G,∗) of order N ≥ 8 and bijections σ, τ (any isotope of a group). Then for some triple T, Γ_T is disconnected, so the lift is not good.

*Proof.* Going row → column with colour c_i and then column → row with colour c_j sends σ(u) to c_j c_i^{-1} σ(u). So the rows reachable from u lie in ⟨c_jc_i^{-1}⟩σ(u). G has order 2^m ≥ 8, so it has a subgroup K of order 4 (Sylow). Take T = three elements of K. The reachable rows lie in a coset of K ≠ G, so Γ_T is disconnected. ∎

In particular the directional factorization (L(u,w)=u+w) and every "linear" square u ↦ Au+Bw fail.

**Lemma 5 (translation-invariant / orthomorphism squares fail).** Let m ≥ 3 and L(u,w) = u + ψ(u+w), where ψ and id+ψ are permutations of V. These are exactly the Latin squares with the symmetry (u,w,c) ↦ (u+r,w+r,c+r) (put ψ(a) := L(0,a)). In each of them every colour uses every direction exactly once, but the converse does not hold. Then **no** triple has a connected lift.

*Proof.* Fix T = {c_1,c_2,c_3} and K = span{c_1+c_2, c_1+c_3}, so dim K ≤ 2 < m. The T-edges in direction a are the rows u = c_i+ψ(a), i=1,2,3, all in the coset c_1+ψ(a)+K. Pick a non-constant g: V → F_2 that is constant on K-cosets; it exists since K ≠ V. Define h(u,0) := g(u) and h(w,1) := 0. In direction a, h(row)+h(column) = g(c_1+ψ(a)) is the same for all T-edges. But h is not affine: an affine h that vanishes on the column hyperplane p=1 has zero linear part on the V-coordinates, which would force g to be constant. Lemma 1(b) then shows the lift is disconnected. ∎

This was confirmed numerically: for all 48 orthomorphisms of F_2^3, and for random nonlinear ones with N=16 and N=32, every triple fails. The rank deficit is exactly what the proof predicts (`rand_ortho.py`, `cyclo.py`).

**What these say.** Any symmetry of the colouring that acts on the colours by translations (or by a group action in which triples sit inside small "blocks") is fatal. The good squares found have little symmetry. I also tried squares equivariant under the multiplicative (Singer) group, L(λu,λw)=λL(u,w):
- N=8: 294 of the 931 such squares are good (exhaustive, `singer_exh.py`).
- N=16: none found by random sampling or annealing (`singer_rand.py`, `singer_anneal.py`). The best had 3–30 bad triple-orbits.

"Twisted" translation-invariant squares u + ℓ(w+μu) were also tried: N=8 always fails, and N=16 annealing reached 36 bad triples at best (`twisted*.py`). So no algebraic family emerged. **[GAP: no explicit algebraic Latin-square family found.]**

### 4. Recursive doubling Q_n → Q_{n+1} (route (2))

**Construction.** Let F be a 1-factorization of Q_n with colours [n], and let S ⊆ E(Q_n) be a matching. For a colour a write S_a = S∩F_a. Colour Q_{n+1} = Q_n × {0,1} with the new colour ★ as follows:
- e×{z} for e ∉ S gets colour col(e);
- e×{z} for e ∈ S gets colour ★;
- the cross edge at v gets colour a if v is covered by an S-edge of colour a, and ★ if v ∉ V(S).

Equivalently, start from the product factorization and Kempe-swap the colours (col(e), ★) on the square e×{0,1} for each e ∈ S. That gives:
- F'_a = (F_a∖S_a)×{0,1} ∪ X(V(S_a)),
- F'_★ = S×{0,1} ∪ X(V∖V(S)),

where X(U) denotes the cross edges at the vertices of U. At (v,z), if v is covered by an S-edge of colour a in direction i, then direction i gets colour ★ and the cross edge gets colour a. Otherwise nothing changes and the cross edge gets ★. In both cases the colours at (v,z) form a bijection, so F' is a 1-factorization.

**Lemma 3 (Doubling Lemma — exact).** F' is good ⟺ both:
- (1) for all a<b in [n]: F_a∪F_b∪S is connected, and V(S_a∪S_b) ∪ (V∖V(S)) ≠ ∅. The second part fails only if S is a perfect matching with no edge coloured a or b.
- (2) for all a<b<c: (F_a∪F_b∪F_c)∖S is connected and S∩(F_a∪F_b∪F_c) ≠ ∅.

*Proof.* Triple {a,b,c} ⊆ [n]. The union is G_0×{0,1} ∪ X(V(S_abc)) with G_0 = F_abc∖S. Cross edges join (v,0) to (v,1), so the components are K×{0} ∪ K×{1} when K ∩ V(S_abc) ≠ ∅, and K×{0}, K×{1} otherwise, for K a component of G_0. The union is connected iff G_0 is connected and S_abc ≠ ∅.

Triple {a,b,★}. Each copy carries (F_ab∖S_ab) ∪ S = F_ab ∪ S, because S_ab ⊆ S. The cross edges sit at Y = V(S_ab) ∪ (V∖V(S)). By the same argument the union is connected iff F_ab∪S is connected and Y ≠ ∅. ∎

**Computation.** Start from the directional Q_3, find S by simulated annealing (`ssearch.c`), double, and repeat (`doubling.py`, `chain_continue.py`). **A valid S was found at every step n = 3,4,…,10**, with sizes |S| = 3, 6, 10, 23, 43, 87, 172 (about 2^n/3). Each resulting Q_{n+1} up to Q_11 was checked independently: every triple is connected. This gives a second, independent family of witnesses for r(n)=3, n ≤ 11 (`dbl_q*.txt`, `dbl_S*.txt`).

**Attempt at an invariant.** The natural self-reproducing guess is S' = S×{0} ∪ R×{1}, where R is a second valid matching for F found compatibly. I tested it (`compat.py`, from Q_5): R exists, but the propagated S' fails conditions (1)/(2) for 7 pairs and triples. So the simplest inductive invariant does not reproduce itself. **[GAP: no invariant was found that provably carries over from (F,S) to (F',S').]**

**Conjecture D (doubling).** Every good factorization produced by the doubling chain admits a matching S satisfying (1) and (2). (Stronger form: every good factorization of Q_n, n ≥ 3, does.) Conjecture D together with Lemma 3 implies r(d)=3 for all d ≥ 3. Experimentally it holds for n ≤ 10.

### 5. Group-theoretic route (route (3))
**Idea.** If a subgroup of Aut(Q_n) preserves the colouring and acts 3-transitively on the colours, only one triple needs checking.

**Obstruction.** A colouring of the Latin-square type that is equivariant under GL(m,2) on both rows/columns and symbols is forced to be the XOR square:
- L(0,w) ∈ {0,w} forces L(0,w)=w, and likewise L(u,0)=u;
- then L(u,u)=0;
- then L(u,w) ∈ span{u,w}∖{0,u,w} = {u+w}.

So it is bad by Lemma 4. Affine-semilinear groups AΓL(1,2^m) are not 3-transitive for m ≥ 4, and Singer-equivariant squares already fail to be found at N=16 (§3). PGL(2,q)-equivariant colourings of Q_{q+1} would need to be specified on about 2^{q+1}/q^3 orbits of subsets. I could not find an intrinsic rule. **[GAP: route (3) produced no construction.]**

## What was actually proved (precise)
1. **Lemma 1 (Lift Criterion).** For an H-invariant colouring of Q_n lifted from Cay(F_2^k; g_j), a union of colours is connected iff the quotient union is connected and its cycle voltages span ker π. Equivalently, iff conditions (a) and (b). This turns checking "every 3 factors connected" into a computation on a 2^k-vertex graph, and 2^k can be as small as about 2n.
2. **Lemma 2.** Every Latin square of order N=2^m, indexed by F_2^m, lifts to a 1-factorization of Q_N.
3. **Lemma 3 (Doubling Lemma).** An exact characterization of when a matching S turns F (good or not) on Q_n into a good F' on Q_{n+1}.
4. **Lemmas 0, 4, 5.** Necessary conditions and obstructions:
   - every direction lies in at least n−2 colour classes;
   - group-isotope squares fail;
   - translation-invariant orthomorphism squares fail for every triple when m ≥ 3;
   - GL-equivariance forces the XOR square.
5. **Computer-certified results (not in the literature): r(d)=3 for every d with 11 ≤ d ≤ 24**, via quotient certificates.
   - d=11–14 have certificates on 32-vertex quotients (k=5).
   - d=15–24 have certificates on 64-vertex quotients (k=6).
   - All of them pass the independent quotient checker `verify_quotient.py`, a separate implementation of Lemma 1.
   - d ≤ 17 were also checked on the full Q_d: the colouring is a 1-factorization and all C(d,3) triples are connected (scipy).
   - d=11 is also covered by the doubling chain.
   - Searches for d=25–32 were still running when this was written. They had come down to 5–577 bad-triple score and were left running, with output in `k6_q25…32.txt/.err`. They are not claimed.
   - Together with the earlier lit-check witnesses: **r(d)=3 for all 3 ≤ d ≤ 24.**

No statement about all d was proved.

## What blocks the rest
- **Quotient route.** The quotient has to be large (2^k ≥ about 2n by the cycle-space count). The obstruction lemmas show that structured (affine, group, translation-invariant) colourings of the quotient fail. Good quotient colourings exist in abundance, and annealing finds them in seconds, but they look unstructured. Proving connectivity for all triples of an explicit family would need a family whose 3-colour subgraphs Γ_T can be analysed uniformly. The obstructions push away from exactly the structured families where such analysis is possible.
- **Doubling route.** The lemma is exact, but existence of S at each step (Conjecture D) is open. S must reconnect every 2-factor F_a∪F_b (all pairs), while its removal must not disconnect any triple. A probabilistic existence proof would need the failure probabilities summed over about n³ pairs and triples to be below 1, and the 2-factors can have up to 2^{n−2} cycles. I found no handle on this.
- A **product lemma** (good Q_a and good Q_b give good Q_{a+b}) would also finish the problem, using the base cases 3 ≤ d ≤ 10. Square-swap products with "S×R" swap patterns were analysed: pure product colourings are bad, and the natural swap patterns reduce to conditions that contradict each other (§4 discussion). This was not completed.

## Useful lemmas (independently checkable, with proofs)
- Lemma 0, Lemma 1 (Lift Criterion), Lemma 2, Lemma 3 (Doubling), Lemma 4, Lemma 5: proofs above.
- The quotient-voltage statement in Lemma 1 holds for any H-invariant spanning subgraph, not only unions of colour classes. The proof uses only that the subgraph is the full preimage of a set of quotient edges.

## Computational evidence
All code is in `problems/behague-hypercube-connected-1-factorization-r-d/compute/algebraic/`.

| File | What it does |
|---|---|
| `qsearch.c` | Simulated annealing over Kempe swaps of quotient colourings. Score = Σ over triples of (components−1)·1000 + (dim H − rank of voltages). `bip` mode uses g_j=(j,1) ∈ F_2^k. |
| `verify_lift.py` | Expands a certificate to the full Q_n and checks that it is a 1-factorization with all C(n,3) triples connected (scipy). Feasible for n ≤ about 17. |
| `verify_quotient.py` | Independent implementation of Lemma 1 (BFS potentials + GF(2) rank) for any n. |
| Certificates | `q8_bip.txt` … `q14_bip.txt` (k=5); `k6_q15.txt` … `k6_q24.txt` (k=6); further `k6_q25…32`, `k7_q40/48/64` if FOUND. Format: header `k K n N`, line `gens …`, then 2^k rows of col[t][j]. |
| `ssearch.c`, `doubling.py`, `chain_continue.py`, `dbl_q*.txt`, `dbl_S*.txt` | Doubling chain Q_3 → Q_11. Each step verified. |
| `latin_lift.py`, `latin_search.py`, `ortho_test.py`, `rand_ortho.py`, `cyclo.py`, `gf.py`, `singer*.py`, `twisted*.py`, `compat.py` | Experiments behind Lemmas 4–5, the negative findings in §3, and the failed invariant in §4. |

## Verification log (2026-11-27)
- `verify_quotient.py` (Lemma 1, independent code) reported 0 disconnected lifted triples for every certificate:
  - q8_bip, q9_bip … q14_bip (n=8–14, k=4/5);
  - k6_q15 … k6_q24 (n=15–24, k=6).
  - Log: `verify_quotient.log`.
- `verify_lift.py` (full Q_n, independent of Lemma 1) reported "1-factorization OK; disconnected triples: 0" for:
  - n=8–14 (q*_bip.txt);
  - n=15 (0/455), n=16 (0/560), n=17 (0/680).
  - Log: `verify_lift_15_17.log`.
- Negative control: the directional colouring written as a k=4, n=8 certificate gives 56/56 bad in **both** checkers. This shows the checkers do detect failures, and that Lemma 1 agrees with brute force on it.
- Doubling chain Q_3→Q_11: `doubling.py` re-checked each Q_{n+1} on the full cube (0 bad triples, n+1 = 4,…,11). An attempt to continue to Q_12–13 (`chain_continue.py`) was killed by a machine reboot and was not completed.
- `qsearch.c` runtimes: n ≤ 24 found within 173–15,477 annealing steps, i.e. seconds to minutes. This suggests good quotient colourings are plentiful.
