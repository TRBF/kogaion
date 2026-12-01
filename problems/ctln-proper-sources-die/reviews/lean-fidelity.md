# Verification report

I had no tools. I did not fetch the sources, recompile the Lean file, or re-run `#print axioms`. The compile and axiom output is taken as you reported it. Everything else was checked by hand.

## Statement fidelity: MATCHES
This compares the Lean statement with the target in your prompt (proper-source form, x(0) ≥ 0).

| Item | Lean | Assessment |
|---|---|---|
| Edge direction | `W i l` tests `G l i`, with `G l i` meaning l → i | Matches W_ij = -1+ε iff j → i. The conventions in `hj : ∀ i, ¬ G i j` and `hjk : G j k` agree. |
| Diagonal | `if i = l then 0` is tested first | Correct. Any self-loop in `G` is ignored by `W`. |
| Source | `∀ i, ¬ G i j` | This also requires ¬G j j. That is automatic for simple digraphs, so nothing is lost. |
| Proper | `∃ k, k ≠ j ∧ G j k` | Exact. |
| Parameters | θ, δ, ε > 0 and ε < δ/(δ+1) | Exact. The main theorem covers the larger range 0 < ε < 1. |
| ODE | `-x + max y 0`, with `y = ∑ W x + θ` | Exact. The sum includes l = i, but that weight is 0. |
| Derivative | `HasDerivWithinAt … (Ici 0) t` for all t ≥ 0 | One-sided at 0. It is two-sided for t > 0 because `Ici 0` is then a neighbourhood of t. Values at t < 0 are unconstrained and unused. |
| Initial condition | `∀ i, 0 ≤ x 0 i` | Exact. Nonnegativity for later times is proved, not assumed. |
| Conclusion | `Tendsto … atTop (𝓝 0)` in ℝ | Exact, for every trajectory. |

- **Vacuity:** none. The vector field is globally Lipschitz, so a trajectory exists from every x(0), and the parameter range is nonempty. Existence is not formalized, but the universal statement does not need it.
- **Typeclasses:** only `Fintype ι` and `DecidableEq ι`. `open Classical` affects only which decidability instance `if` uses, and these instances are all propositionally equal. `Nonempty` is supplied by j.
- **Junk values:** the only division in the statements is δ/(δ+1), with δ+1 > 0. `log` and division appear only inside the proof, where positivity is established.
- **Trust:** the axioms are the standard three. There is no `sorryAx`, no `native_decide` axiom, no custom axiom, and no notation or instance that redefines a symbol in the statement. `proper_source_dies_legal` calls `proper_source_dies`, so the printed axiom list covers both.

## Lyapunov step, re-derived
**Preliminaries**
- **Total activity.** Summing y_i ≥ θ-(1+δ)(S-x_i) gives S' ≥ nθ-(n(1+δ)-δ)S. The limiting level nθ/(n(1+δ)-δ) exceeds θ/(1+δ), since θδ > 0.
- **Driving bound.** y_j = θ-(1+δ)(S-x_j) ≤ (1+δ)(x_j-η) for t ≥ T.
- **Dichotomy.** If x_j ≤ η at some t₀ ≥ T, the set x_j ≤ η is forward invariant because x_j' = -η < 0 on the boundary. Then x_j' = -x_j. Otherwise x_j > η for all t ≥ T.
- **Domination.** In y_k-y_j, the l=j term is -(1-ε)x_j, the l=k term is +(1+δ)x_k (as k ↛ j), and the other terms are ≥ 0. So y_k ≥ y_j+(1+δ)x_k-(1-ε)x_j.
- **Catch-up.** Let u = x_j-x_k > 0.
  - If y_j > 0, then u' ≤ -εu-(δ+ε)x_k < -(ε/2)u.
  - If y_j ≤ 0, then u' ≤ -u < -(ε/2)u.
  - Hence eventually u ≤ ζ = ρη/(1+ρ), with ρ = (δ+ε)/2.
  - With x_j > η this gives x_k > 0 and x_j ≤ (1+ρ)x_k.

**Derivative of Φ.** The -1 terms cancel: Φ' = [y_j]₊/x_j - [y_k]₊/x_k + α(-x_j+[y_j]₊).

- **Case y_j ≤ 0:** Φ' ≤ -αx_j ≤ -αη.
- **Case y_j > 0:** put s = y_j/x_j, r = x_j/x_k, κ = η/M. Then [y_k]₊/x_k ≥ sr+(1+δ)-(1-ε)r, and 0 < s ≤ (1+δ)(1-κ). The first two terms are therefore at most s(1-r)-(1+δ)+(1-ε)r.
  - r ≤ 1: this is ≤ -(δ+ε)r-(1+δ)κ(1-r) ≤ -min(δ+ε,(1+δ)κ) ≤ -c.
  - 1 < r ≤ 1+ρ: this is ≤ -(1+δ)+(1-ε)(1+ρ) = -ρ(1+ε) ≤ -ρ ≤ -c.
  - Here c = min(ρ,(1+δ)κ). Also α(y_j-x_j) ≤ α(1+δ)M = c/2, so Φ' ≤ -c/2.

So Φ' ≤ -min(c/2, αη) < 0. But Φ ≥ log η - log M, a contradiction. The constants and inequality directions agree with `ratio_est` and the main proof. There is no circularity. At its three uses I also matched the hypotheses of the boundary-comparison and monotonicity lemmas from memory of Mathlib.

## Corollary, checked adversarially
1. **S ≥ S\*.** For a complete orbit in K, S(t) ≥ S\*+(S(-T)-S\*)e^{-c(t+T)}, with c = n(1+δ)-δ > 0 and S(-T) bounded. Letting T → ∞ gives the claim at every t. S\* > θ/(1+δ), so η > 0.
2. **y_j ≤ (1+δ)(x_j-η) on K.** This holds because every point of K lies on a complete orbit in K.
3. **Trapping at x_j ≤ η.** There y_j ≤ 0. The level x_j = η is crossed only downward (derivative -η), so x_j' = -x_j from then on.
4. **Alpha-limit set.** It is nonempty, compact, invariant and inside K because z is bounded, the flow is continuous and K is closed. The theorem applies to p because p ≥ 0.
5. **Choice of q.** Some forward iterate q of p has q_j < η/2, and q is in the alpha-limit set by forward invariance. Closedness is not needed. Convergence z(t_m) → q gives z_j(t_m) < η for large m.
6. **Conclusion.** For t_m < 0, z_j(0) = z_j(t_m)e^{t_m} ≤ ηe^{t_m} → 0. Since z(0) ∈ K is arbitrary, x_j = 0 on K. There is no circularity, and empty K is trivial.

Dropping the two-sided invariance assumption would break step 1 and the claim: a merely forward-invariant compact set can contain points with x_j > 0. The hypothesis is necessary and is stated.

## Issues found
1. **MINOR (scope).** The corollary is not in the Lean file, so it is a paper proof. The S' estimate is internal to the Lean proof, not an exported lemma. I re-derived it above.
2. **MINOR (meaning of "attractor").** The corollary covers compact sets invariant in both time directions. Omega-limit sets, and closures of unions of them (including Milnor-type attractors), have x_j = 0 directly from the theorem. I could not check the definition used in arXiv:1804.01487, so state which one is meant.
3. **MINOR (initial conditions).** Open Question 13 says "regardless of initial conditions". The proof covers x(0) ≥ 0, as your target specifies. Initial states with negative entries are not covered.
4. **MINOR (Conjecture 10.2).** The literal version without "proper" is false, as your fidelity note says. Claim only the proper-source form.
5. **MINOR (reproducibility).** The file uses version-sensitive syntax and names (`push Not`, `ite_eq_right`, `HasDerivAt.fun_sum`). Record the Lean and Mathlib versions.

No FATAL issue or GAP found.

## Verdict: CORRECT
The Lean statements faithfully encode the proper-source problem, the Lyapunov argument re-derives, and the corollary is valid under its stated hypotheses.

## Confidence in verdict (and why)
High on the mathematics: every inequality in the argument was re-derived by hand. High on Lean fidelity: the definitions are short and were compared item by item. Conditional on your reported compile and axiom output, and on the source quotations in your prompt, neither of which I could check.
