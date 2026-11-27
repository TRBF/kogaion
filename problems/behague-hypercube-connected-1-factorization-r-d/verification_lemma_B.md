# Verification report: Lift Criterion (attempt 01, Lemma 1) and Covering Lemma (attempt 02, Lemma 4)

Verifier: independent adversarial check, 2026-11-27. Sources read: statement.md, attempts/01 §2 (Lemma 1 and its (a)+(b) formulation), attempts/02 §4 (Lemma 4).

## Statement fidelity: MATCHES
This is an auxiliary lemma, not the open problem. The two write-ups state the same criterion. The only difference is in the hypotheses:
- 01 assumes π is surjective and every g_j ≠ 0. It uses darts (t,j), so it allows a multigraph.
- 02 assumes the a_i are distinct, nonzero and spanning, so Γ is simple.

Under 02's hypotheses, 01's Lemma 1 and 02's Lemma 4(iii) say the same thing. 02 also gives the exact component count (4(i),(ii)), which 01 does not state.

## Issues found
1. **01 §2, "Its edges are the pairs (t,j)."** The pairs are really darts: (t,j) and (t+g_j,j) are the same edge. The condition κ(t,j)=κ(t+g_j,j) does make κ a function on edges, so nothing breaks. Severity: MINOR (presentation).
2. **Hypotheses are stronger than needed.** Being nonzero (01, 02) and distinct (02) is not needed for the lift to be a 1-factorization, or for the criterion, as long as the dart/κ formalism is used. If g_j = 0, (t,j) is a loop; the lift is still a proper colouring and every proof step still works. Surjectivity (equivalently, the g_j span F_2^k) IS needed:
   - Γ_T connected on all of F_2^k would fail otherwise;
   - 01's step "h∘π affine ⇒ h affine" uses it;
   - 01's Case 1 contradiction uses it.

   02 needs distinctness only so that it can talk about a simple graph and a 1-factorization of Γ, and for its "conversely every C-invariant factorization arises" remark. Severity: MINOR.
3. **01, definition of W_T** as "closed walks in Γ_T" with no base point. This is base-point independent only when Γ_T is connected. That is the only case where W_T is used, and the (⇒) direction only needs H ⊆ W_T. 01 gives no per-component count formula; use 02's. Severity: MINOR.
4. **02, Lemma 4(ii), "components of π^{-1}(K) correspond to cosets x0+Λ_K".** The proof computes the fibre intersection only for the component of x0. For x0+c it needs the deck translation by c, which maps components to components. This is stated earlier ("deck transformations") but not invoked at this point. Severity: MINOR (implicit, valid).
5. **01, "Condition (a) is clear" in the (⇒) direction of (a)+(b).** It is clear: if no T-edge has direction j, coordinate j is invariant on components (Lemma 0 argument). OK.
6. **01, "Counting consequence".** It holds only for |T| = 3 (Γ_T cubic, possibly with multi-edges or loops). It is a necessary condition. Correct as used.

No FATAL or GAP-level issue was found.

## Duality step (01's (a)+(b)), checked in full
Assume X_T is connected and h satisfies (b) with constants f(j). Then H~(x) = h(πx) + Σ_j f(j) x_j is invariant along every T-edge {x, x+e_j}: the change is h(t)+h(t+g_j)+f(j) = 0. So H~ is constant and h∘π is affine. Composing with a linear section of π shows h is affine. Condition (a) holds by item 5.

Conversely, assume X_T is disconnected. By Lemma 1, either Γ_T is disconnected or W_T ⊊ H.
- **Γ_T disconnected.** Let C be a component and h = 1_C. Then h satisfies (b) with f ≡ 0. If h were affine, C = {λ = ε} with λ ≠ 0, and no T-edge crosses it. So λ(g_j) = 0 for every j that carries a T-edge, which by (a) is every j. That contradicts spanning.
- **W_T ⊊ H.** Pick a linear f on F_2^d with f|W_T = 0 and f|H ≠ 0. Then f(ν(closed walk)) = 0, so h(t) := f(ν(path 0→t)) is well defined and satisfies (b) with constants f(e_j). If h were affine with linear part λ, then by (a) f(e_j) = λ(g_j) for all j. So f = λ∘π, which vanishes on H. Contradiction.

Every step is valid. Affine h trivially satisfy the hypothesis of (b), so (b) says exactly "the solution space is the (k+1)-dimensional space of affine functions".

## Hand tests
- **Directional factorization** (k = d, g_j = e_j, π = id, H = 0). Γ = Q_d, Γ_T is the union of the T-directions, and it has 2^{d−|T|} components, each with Λ = 0 = H. The formula gives 2^{d−|T|} components, which is correct. So every T with |T| < d is disconnected.
- **Q_3, k = 2** (g = (1,0),(0,1),(1,1); Γ = K_4; H = ⟨111⟩). The only 1-factorization of K_4 is its 3 label classes, so the lift is directional.
  - |T| = 2: Γ_T is a 4-cycle with voltage e_a+e_b+e_a+e_b = 0. So Λ = 0 and the formula gives 2^{1−0} = 2 components. Correct: two directions in Q_3 give 2 squares.
  - |T| = 3: the triangle voltage is 111, so Λ = H and the union is connected. Correct.
- **Empty T:** 2^k · 2^{d−k} = 2^d components. Correct.

## Computation (fresh code, /tmp/vl/t.py)
Setup: random surjective π, deliberately including zero and repeated g_j (multigraph and loop cases). Parameters: 3 ≤ d ≤ 7, 1 ≤ k ≤ 3. I generated random proper κ by backtracking.

For every T, I compared:
- the BFS component count in Q_d against Σ_K 2^{(d−k) − dim Λ_K};
- connectivity against "(a) and (b)", with (b) checked over ALL 2^{2^k} functions h.

Result: 117 colourings, 4251 (κ,T) tests, 0 mismatches.

## Clean statement to formalize
**Setup.** Let d ≥ 1 and k ≥ 0. Let g_1..g_d ∈ F_2^k SPAN F_2^k; they need not be distinct or nonzero. Let π: F_2^d → F_2^k be the linear map e_j ↦ g_j, and H = ker π, so dim H = d − k.

A quotient colouring is κ: F_2^k × [d] → [d] such that:
- κ(t+g_j, j) = κ(t, j) for all t, j;
- j ↦ κ(t, j) is a bijection for each t.

**Lift.** col({x, x+e_j}) := κ(π x, j) is well defined. It is a proper d-edge-colouring, i.e. a 1-factorization of Q_d, and it is invariant under translation by H. Conversely, every H-invariant 1-factorization of Q_d arises this way, uniquely: set κ(t,j) := col(x,j) for any x with πx = t.

**Component count.** For T ⊆ [d], let Γ_T be the multigraph on F_2^k with one edge {t, t+g_j} for each unordered dart pair with κ(t,j) ∈ T. Let ν(edge (t,j)) = e_j and extend linearly to the cycle space. For each component K of Γ_T, let Λ_K = ν(cycle space of K) ⊆ H. Then

  #components of X_T = Σ_{K component of Γ_T} 2^{(d−k) − dim Λ_K}.

In particular, X_T is connected iff Γ_T is connected (spanning all 2^k vertices) and ν(cycle space of Γ_T) = H. Equivalently, the fundamental-cycle voltages of any spanning tree span H.

**Dual form.** X_T is connected iff both:
- (a) each j has some t with κ(t,j) ∈ T;
- (b) every h: F_2^k → F_2 for which h(t)+h(t+g_j) is constant over {t : κ(t,j) ∈ T}, for each j, is affine.

## Verdict: CORRECT
Both proofs are correct in full. The issues are presentational, plus some unnecessary hypotheses.

## Confidence: high (~95%)
- Each step was rederived independently.
- The duality step was checked line by line.
- The hand examples match.
- An exhaustive-in-h randomized brute force, which includes degenerate multigraph and loop cases, found 0 mismatches over 4251 instances.
