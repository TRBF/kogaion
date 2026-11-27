# Attempt: constructions + small dimensions (find the truth and the right invariant)

## Summary (3 lines)
Attempted: decide whether s(C) can stay bounded as d grows (via large min-width k), using small-d computations; this led to the right invariant: the **interaction order** (degree) of C, which does not depend on scale.
Proved: **every nontrivial colouring of Z^d satisfies d <= 2 r(C)^4 <= 2 s(C)^4, so s(C) >= r(C) >= (d/2)^{1/4}, with no dependence on k**. The proof is short: Huang on unit cubes, telescoping across scales, then Nisan–Szegedy. Exact certificates also give r(C) >= 3 for every d >= 11 (and r >= 4 for every d >= 48).
Verdict: **FULL PROOF CLAIMED** of a polynomial lower bound, which is Aaronson's "any decent lower bound" and Boppana's Conjecture 1 with exponent 4. It is **not** the sqrt(d) asked as the example: the gap is d^{1/4} proved against O(sqrt d) constructed. Novelty is to be confirmed by the verifier: the lit-check found no such statement.

## Statement as attacked (verbatim)
Consider the d-dimensional integer lattice Z^d. Call two points in Z^d "neighbors" if their Euclidean distance is 1 (i.e., if they differ by 1 on exactly one coordinate).
Let C be a two-coloring of Z^d, which makes each point either red or blue. We'll assume C has the following "nontriviality" property: the origin is colored red, but on each of the d axes through the origin, there's a point on that axis that's colored blue.
Let the "sensitivity" of a point x with respect to C, or s_x(C), be the number of x's neighbors that are colored differently from x. Then let s(C) = max_{x in Z^d} s_x(C).
QUESTION: Can you give me any decent lower bound on s(C) in terms of d? For example, that s(C) >= k sqrt(d) for some constant k > 0?

Notation. C : Z^d -> {0,1}, where 0 = red and 1 = blue. r_x(C) = #{i : C(x+e_i) != C(x) or C(x-e_i) != C(x)} is the axis-sensitivity, and r(C) = max_x r_x(C). Always r_x(C) <= s_x(C), so r(C) <= s(C). (Boppana's paper writes s <= r <= 2s; the correct order is r <= s <= 2r. It does not matter here.)

## Argument (full detail)

### Definitions
* For x in Z^d and S ⊆ [d], the **unit-cube restriction** is f_{x,S} : {0,1}^S -> {0,1}, given by f_{x,S}(ε) = C(x + Σ_{i∈S} ε_i e_i).
* The **unit mixed difference** is ∂_S C(x) := Σ_{ε∈{0,1}^S} (-1)^{|S|-|ε|} C(x+ε), writing x+ε for x + Σ ε_i e_i. Equivalently ∂_S = Π_{i∈S}(τ_i − 1), where (τ_i F)(x) = F(x+e_i).
* For a Boolean function f : {0,1}^n -> {0,1}, deg(f) is the degree of its unique multilinear real polynomial. s(f) is its (Boolean) sensitivity and bs(f) its block sensitivity.
* The multilinear coefficient of Π_{i∈T} y_i in f is c_T(f) = Σ_{U⊆T} (-1)^{|T∖U|} f(1_U). This is Möbius inversion of f(1_U) = Σ_{T⊆U} c_T.

### Step 1 (Huang on unit cubes). For all x and all S with |S| > r(C)^2: ∂_S C(x) = 0.
Proof.
1. Fix x and S, and let f = f_{x,S}.
2. Let ε ∈ {0,1}^S. The Boolean neighbours of ε in {0,1}^S are the points ε ⊕ e_i for i ∈ S. The lattice point x+(ε⊕e_i) equals (x+ε) + e_i or (x+ε) − e_i, so it is a lattice neighbour of x+ε along axis i. Different i give different axes.
3. Hence s(f, ε) ≤ r_{x+ε}(C) ≤ r(C), and so s(f) ≤ r(C).
4. **Huang's theorem** (H. Huang, Ann. Math. 190 (2019), Thm 1.2) says: for every Boolean function f, s(f) ≥ sqrt(deg f). Its only hypothesis is that f is a Boolean function on n ≥ 1 variables, which holds here. Therefore deg f ≤ s(f)^2 ≤ r(C)^2 < |S|.
5. So the top coefficient vanishes: c_S(f) = Σ_ε (-1)^{|S|-|ε|} C(x+ε) = ∂_S C(x) = 0. ∎

### Step 2 (scale invariance of degree: telescoping). Let a ∈ Z^d and T ⊆ [d]. Define the box mixed difference
M_T(a) := Σ_{U⊆T} (-1)^{|T∖U|} C(Σ_{i∈U} a_i e_i).
Then M_T(a) is a signed sum of values ∂_T C(z) over lattice points z. In particular, if |T| > r(C)^2 then M_T(a) = 0.
Proof.
1. Let Δ_i^{(a)} := τ_i^{a} − 1, acting on functions Z^d -> Z. Then M_T(a) = (Π_{i∈T} Δ_i^{(a_i)} C)(0).
2. In one variable, Δ^{(a)} = Σ_{t=0}^{a−1} τ^t(τ−1) for a > 0, Δ^{(a)} = −Σ_{t=1}^{|a|} τ^{−t}(τ−1) for a < 0, and Δ^{(0)} = 0. These are the telescoping identities.
3. All τ_i commute. Expanding the product therefore gives Π_{i∈T} Δ_i^{(a_i)} as a signed sum of translates of Π_{i∈T}(τ_i − 1) = ∂_T. Hence M_T(a) = Σ_z ± ∂_T C(z), and this is 0 by Step 1.
4. The identity was checked by computer on 300 random instances with signed a (compute/construction/telescope_test.py). ∎

### Step 3 (the axis cube). Use nontriviality: for each i choose t_i ≠ 0 with C(t_i e_i) = 1. Define g : {0,1}^d -> {0,1} by g(y) = C(Σ_i y_i t_i e_i).
Then for every T ⊆ [d], c_T(g) = Σ_{U⊆T} (-1)^{|T∖U|} g(1_U) = M_T((t_i)_i). By Step 2 this is 0 whenever |T| > r(C)^2. Hence **deg(g) ≤ r(C)^2**.
Also g(0) = C(0) = 0 and g(e_i) = C(t_i e_i) = 1 for every i. So the d singletons {i} are disjoint sensitive blocks at 0, and bs(g) ≥ s(g,0) = d.

### Step 4 (degree vs block sensitivity).
**Nisan–Szegedy** (Comput. Complexity 4 (1994), Thm 4 / Lemma via Ehlich–Zeller and Rivlin–Cheney) says bs(f) ≤ 2 deg(f)^2 for every Boolean f. Applying it to g:
d ≤ bs(g) ≤ 2 deg(g)^2 ≤ 2 r(C)^4.

For completeness, here is the special case actually used. P(j) := E_{|y|=j} g(y) is a univariate polynomial of degree ≤ deg g (Minsky–Papert symmetrisation). It satisfies P(0) = 0, P(1) = 1, and P(j) ∈ [0,1] for j = 0..d. By the mean value theorem P'(ξ) = 1 for some ξ ∈ (0,1). The Ehlich–Zeller / Rivlin–Cheney lemma, in the form stated in Nisan–Szegedy, says: if b1 ≤ P(j) ≤ b2 for all integers j in [0,n] and |P'(ξ)| ≥ c for some ξ ∈ [0,n], then deg P ≥ sqrt(cn/(c+b2−b1)). With c = 1 and b2 − b1 = 1 this gives deg P ≥ sqrt(d/2).

### Theorem A (main)
For every nontrivial 2-colouring C of Z^d:
d ≤ 2·r(C)^4 ≤ 2·s(C)^4, and therefore s(C) ≥ r(C) ≥ (d/2)^{1/4}.
With Tal's bound bs(f) ≤ deg(f)^2 (A. Tal, ITCS 2013) this improves to d ≤ r(C)^4. (Tal's statement was confirmed via the abstract of arXiv 2101.08600. Proskurin, arXiv 2101.08600, improves this further to bs ≤ deg^2/(sqrt(10)−2), giving d ≤ r^4/(sqrt(10)−2). Theorem A as stated uses only Nisan–Szegedy.)

The bound does not depend on the min-width k or on where the blue axis points are. It answers Aaronson's question ("any decent lower bound") with a polynomial bound, and proves Boppana's Conjecture 1 (d ≤ c·s(C)^k) with k = 4 and c = 2.

### Theorem B (exact small-r bounds)
For D ≥ 1, let d*(D) be the largest d for which there is a real polynomial P of degree ≤ D with P(0) = 0, P(1) = 1 and 0 ≤ P(j) ≤ 1 for j = 0..d. By Steps 3–4 (symmetrising g), d ≤ d*(r(C)^2). Exact rational certificates give:
* D = 1: d* = 1. So r = 1 forces d ≤ 1. This recovers the known fact that s ≥ 2 for d ≥ 2.
* D = 4: d* ≤ 10. So **r(C) ≤ 2 forces d ≤ 10. Every nontrivial colouring in d ≥ 11 dimensions has r(C) ≥ 3, hence s(C) ≥ 3.**
* D = 9: d* ≤ 47. So r(C) ≤ 3 forces d ≤ 47, i.e. r(C) ≥ 4 for d ≥ 48.

LP values of d*(D) for D = 1..9: 1, 3, 6, 10, 15, 21, 29, 38, 47.

**Certificate method (fully rigorous, exact arithmetic).** Take integer nodes 0 = t_0 < 1 = t_1 < t_2 < … < t_{D+1} ≤ d and weights w_j = 1/Π_{l≠j}(t_j − t_l).
1. For every polynomial of degree ≤ D, Σ_j w_j P(t_j) = 0, because this is the (D+1)-th divided difference.
2. Normalise the sign so that w_1 > 0. Using P(0) = 0, P(1) = 1 and P(t_j) ∈ [0,1]: 0 = w_1 + Σ_{j≥2} w_j P(t_j) ≥ w_1 + Σ_{j≥2, w_j<0} w_j.
3. So it suffices to exhibit nodes with w_1 + Σ_{j≥2, w_j<0} w_j > 0.

For D = 4 the nodes (0,1,2,5,9,11) work:
* w = (−1/990, 1/320, −1/378, 1/1440, −1/4032, 1/11880), and these sum to 0.
* The margin is w_1 + w_2 + w_4 = 1/320 − 1/378 − 1/4032 = 1/4320 > 0. This can be checked by hand.
* The nodes lie in {0..11}, so the certificate applies to every d ≥ 11.

For D = 9 the nodes are (0,1,2,6,12,19,28,36,42,46,48), with margin 227/25853459917824000 > 0.

Script: compute/construction/ns_cert2.py, which uses Fractions.

### Small-dimension table (min over nontrivial C; σ(d) := min r(C) = min s(C))
The two minima agree because Boppana's 2^d blow-up turns any colouring with r(C) = n into one with s = n. Restricting to a coordinate subspace keeps nontriviality and does not increase r, so σ is non-decreasing in d.

| d | σ(d) | upper bound source | lower bound source |
|---|------|--------------------|--------------------|
| 1 | 1 | trivial | trivial |
| 2–6 | 2 | domotorp/Boppana slices, d = 2n^2 − n with n = 2 | s = 1 impossible for d ≥ 2 (D = 1 certificate, or the elementary argument below) |
| 7–10 | 2 or 3 | Boppana n = 3 (d = 15) gives ≤ 3 | ≥ 2 only (see "What blocks") |
| 11–15 | **3** | Boppana n = 3 | **Theorem B (D = 4 certificate)** |
| 16–28 | 3 or 4 | Boppana n = 4 (d = 28) | Theorem B gives ≥ 3 |
| 48 ≤ d | ≥ 4 | — | Theorem B (D = 9) |
| general | ≤ ~sqrt(d/2) | Boppana | ≥ (d/2)^{1/4} (Theorem A) |

So for d ≤ 8 the known values are σ(1) = 1 and σ(2..6) = 2, with σ(7), σ(8) ∈ {2,3} still open.

Does k matter? No. Theorem A is uniform in k. The original worry — that every known lower bound degrades with k, so perhaps the truth degrades with k — is resolved: it does not. The invariant that is scale-free is the **interaction order** D(C) := max{|S| : ∂_S C ≢ 0}. It is bounded by r(C)^2 through Huang, it is unchanged when the lattice is viewed at a larger scale (telescoping), and nontriviality forces D(C) ≥ sqrt(d/2).

Elementary proof that s = 1 is impossible for d ≥ 2 (independent of the above).
1. Suppose s(C) ≤ 1. Take a bichromatic edge (x, x+e_i) with x red. Then every x ± e_j (j ≠ i) is red and every x+e_i ± e_j is blue.
2. By induction the hyperplanes {x_i = x_i} and {x_i = x_i + 1} are monochromatic (red and blue respectively). So every boundary is a union of full axis-parallel hyperplane pairs.
3. Two such pairs in different directions would meet at a vertex of sensitivity 2. So every boundary pair is perpendicular to one fixed axis i.
4. Then C depends only on x_i, and the axis e_j (j ≠ i) through 0 is all red, contradicting nontriviality.

## What was actually proved (precise)
1. **Theorem A.** Every nontrivial colouring C of Z^d (origin red, a blue point on each axis, no other assumption) satisfies d ≤ 2 r(C)^4 ≤ 2 s(C)^4, i.e. s(C) ≥ (d/2)^{1/4}. Dependencies: Huang (2019) Thm 1.2 and Nisan–Szegedy (1994) bs ≤ 2deg^2. Both are standard published theorems, and both hypotheses (f Boolean) hold.
2. **Lemma (Step 1 + 2).** If r(C) ≤ r, then all mixed differences of C of order > r^2 vanish, both at unit scale and over arbitrary boxes. Equivalently, C(x) = Σ_{|T|≤r^2} h_T(x_T): C is a sum of functions of at most r^2 coordinates (Möbius at base point 0).
3. **Theorem B.** r(C) ≤ 2 ⇒ d ≤ 10, and r(C) ≤ 3 ⇒ d ≤ 47. Exact rational certificates are given above and in code. Hence s(C) ≥ 3 for all d ≥ 11, a uniform bound beyond the trivial s ≥ 2.
4. Not proved: Aaronson's example bound s ≥ c sqrt(d). Constructions give d = 2r^2 − r. Our bound is d ≤ 2r^4.

## What blocks the rest
* Exponent 4 = 2·2. Huang's step deg ≤ s^2 is tight even for unit-cube restrictions of lattice colourings: Aaronson's mirrored embedding of Huang's extremal function gives a lattice colouring with D(C) = r^2, and the Boppana n = 2 colouring has D(C) = 4 = r^2 (checked numerically). Nisan–Szegedy's step d ≤ O(deg g^2) is tight for general Boolean g. Reaching d = O(r^2) needs information beyond D(C), for example the sensitivity constraint on the multilevel grid, or a red/blue refinement (the Csorba–Pálvölgyi–Radoičić conjecture d ≤ (2R−1)B).
* Small cases d = 7..10 with r = 2 are open. Degree alone does not settle them: there exist Boolean g with deg ≤ 4, g(0) = 0 and g(e_i) = 1 for d = 7 and 8 (CP-SAT, deg_sens_cpsat.py). A stronger finite relaxation adds the sensitivity constraints on the grid {0, k_i−1, k_i}^d (grid_relax.py; see the computational evidence for its outcome).

## Useful lemmas (independently checkable)
* **L1 (restriction).** Restricting C to the unit cube x + {0,1}^S gives a Boolean function with s ≤ r(C). Restricting C to a coordinate subspace through 0 keeps nontriviality and does not increase r or s.
* **L2 (Huang ⇒ vanishing).** If r(C) ≤ r then ∂_S C ≡ 0 for all |S| > r^2.
* **L3 (telescoping).** Π_{i∈T}(τ_i^{a_i} − 1) is a signed sum of translates of Π_{i∈T}(τ_i − 1). Hence box mixed differences are sums of unit ones.
* **L4.** Under L2, every "scaled cube" restriction y ↦ C(z + Σ y_i a_i e_i) has degree ≤ r^2, for any z ∈ Z^d and any a ∈ Z^d. This is what makes the bound independent of k.
* **L5 (divided-difference certificates).** As in Theorem B.

## Computational evidence (all in problems/lattice-sensitivity-zd-colorings/compute/construction/)
* latsat.py, models.py: SAT search for periodic colourings on the torus (Z/N)^d. Found and independently verified: d = 3 with s = 2 on N = 4; d = 3, 4, 5 with r = 2 on N = 6. Proved infeasible on those tori (not a proof for Z^d): s = 1 with d = 2, and r = 1 with d = 3. d = 6 with N = 6 and r = 2 was too slow and was stopped.
* check_degree.py: on the Boppana/domotorp d = 6, r = 2 colouring (window [-1,5]^6), the maximal nonvanishing unit mixed order is 4 = r^2, as Huang predicts (tight), and deg g = 4 with g(0) = 0 and g(e_i) = 1 for all 6 axes. A random colouring has order 4 = d, so the check is not vacuous.
* telescope_test.py: the identity of Step 2/L3 checked on 300 random colourings with signed a_i.
* ns_lp.py, ns_cert.py, ns_cert2.py: the LP values d*(D) and the exact certificates of Theorem B.
* deg_sens_cpsat.py: Boolean g with deg ≤ D and full sensitivity at 0. D = 2: d = 3 feasible, d = 4 infeasible. D = 3: d = 6 feasible, d = 7 infeasible. D = 4: d = 6, 7, 8 feasible; d = 9, 10 not completed.
* grid_relax.py: CP-SAT on the multilevel grid relaxation. Sanity checks: r = 1 infeasible for d = 2, 3, as it should be; d = 6, r = 2 feasible, consistent with the construction. d = 7, r = 2: case a = 0 (all k_i ≥ 2) returned UNKNOWN after the 3600 s limit on a heavily loaded machine (load ~78 on 16 cores). The run was stopped and cases a = 1..7 were not run. **The d = 7, r = 2 question stays open.** Log: grid_d7_r2.log.
