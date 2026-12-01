# Verification report: ctln-proper-sources-die (PR review: Lean statement fidelity and statement fidelity, ORCHESTRATOR 6.1 and 6.4)

Reviewed: lean/OpenProblems/OpenProblems/CTLNSources.lean (485 lines; byte-identical to problems/ctln-proper-sources-die/lean/CTLNSources.lean) and problems/ctln-proper-sources-die/statement.md. I did not read the PR's reviews/ or verification.md. Lean was not run.

## Sources (fetched from arXiv PDFs)
- arXiv:2301.12638 (Curto and Morrison), Open Question 13, quoted verbatim: "A proper source of a graph G is a source node j that has at least one outgoing edge, j → k for k ≠ j. In numerical experiments, we have observed that proper sources of CTLNs always seem to "die" – that is, their activity x_j(t) tends to zero as t → ∞, regardless of initial conditions. Can we prove this? Some progress on this question was made in [Lie22], but the general conjecture remains open. Note that although the sources Rule 4(i) guarantees that proper sources do not appear in any fixed point support of FP(G), this alone does not imply that the activity at such nodes converges to zero."
  The statement.md quote is accurate but leaves out the final sentence ("Note that ..."). That is harmless.
- CTLN definition (2301.12638 §3, eq. (5)): dx_i/dt = -x_i + [Σ_j W_ij x_j + b_i]_+, with W_ij = 0 if i = j, -1+ε if j → i, -1-δ if j ↛ i, and b_i = θ for every i. The "legal range" is δ > 0, θ > 0, 0 < ε < δ/(δ+1) (the paper notes this implies ε < 1). Graphs are simple directed graphs with no self-loops (1804.01487: "Let G be a simple directed graph"). A source is a node with no incoming edges.
- State space: every source works in the nonnegative orthant. 2301.12638: "The hyperplanes H partition the positive orthant R^n_{≥0} into chambers". 1804.01487 l.102: "The dynamic variable x_i(t) ∈ R_{≥0} is the activity level". Lienkaemper's thesis (2209.07583) likewise works throughout "within the positive orthant" and uses the same legal range (l.5366).
- arXiv:1804.01487, Conjecture 2, verbatim: "Proper sources always die and are never active in an attractor of a network." The PR claims only the first clause.
- arXiv:2209.07583, Conjecture 10.2, verbatim (appears twice): "Let j be a source in a graph G. Then lim_{t→∞} x_j(t) = 0." The lead-in reads "We conjecture that proper sources die in general". statement.md correctly notes that read literally the conjecture fails for an isolated vertex: for n = 1, x → θ.

## Lean theorem (CTLN.proper_source_dies_legal), what it states
For any Fintype ι with DecidableEq, any G : ι → ι → Prop (G l i means the edge l → i), and reals θ, δ, ε:
- hθ : 0 < θ, hδ : 0 < δ, hε : 0 < ε, hlegal : ε < δ/(δ+1). This is exactly the legal range.
- hj : ∀ i, ¬ G i j (j has no incoming edge) and hprop : ∃ k, k ≠ j ∧ G j k (some outgoing edge to another node). This is exactly "proper source".
- hx : IsTrajectory G ε δ θ x, meaning: for every t ≥ 0 and every i, HasDerivWithinAt (s ↦ x s i) (-x t i + max (Σ_l W i l · x t l + θ) 0) (Ici 0) t. This is a derivative within [0,∞), one-sided at 0 and the ordinary derivative for t > 0. W is defined as W i l = 0 if i = l, -1+ε if G l i, else -1-δ, so it matches eq. (5) with j → i encoded as G j i. The input is the uniform θ, as in the CTLN definition.
- h0 : ∀ i, 0 ≤ x 0 i.
- Conclusion: Tendsto (fun t => x t j) atTop (𝓝 0). This is x_j(t) → 0 for the source coordinate only, which is exactly what the question asks.

Hypothesis-by-hypothesis comparison:
1. θ > 0, δ > 0, 0 < ε < δ/(δ+1): in the source, not extra. The auxiliary theorem proper_source_dies is stronger (0 < ε < 1).
2. Proper source (no in-edges, and an out-edge to some k ≠ j): in the source. hj also forces ¬G j j. Source graphs have no loops, so this is not a restriction on any graph in the source's class (see Issue 3).
3. IsTrajectory: this encodes "x is a solution" and quantifies over ALL functions satisfying the ODE on [0,∞). It is not "there exists a solution such that". The right-hand side is globally Lipschitz (piecewise linear), so by Picard–Lindelöf a unique C^1 global solution exists for every initial state. That solution, extended arbitrarily to t < 0, satisfies IsTrajectory because HasDerivWithinAt on Ici 0 only looks at [0,∞). So the hypothesis is satisfiable, not vacuous, and does not weaken the claim. Existence is not formalized, but it is a classical theorem and the conjecture is about solutions. No extra regularity is assumed beyond what any genuine solution has; continuity follows from differentiability.
4. x(0) ≥ 0: not stated in OQ13 ("regardless of initial conditions"), but implicit in every source, since the state space is R^n_{≥0} (firing rates). This is a faithful reading. Strictly literal all-of-R^n initial states are NOT covered (Issue 1).
5. Fintype ι, DecidableEq ι: harmless and corresponds to [n].

Degenerate cases: n = 1 and isolated vertices are excluded by hprop, which is correct (the literal Conjecture 10.2 is false there). Empty ι is impossible because j : ι is given.

## Statement fidelity: MATCHES
The Lean statement matches OQ13 and the first clause of Morrison–Curto Conjecture 2, under the sources' own state space R^n_{≥0}. It also matches Lienkaemper Conjecture 10.2 in its intended proper-source form, and statement.md documents that reading correctly. The CTLN definition (W, uniform θ, [·]_+, legal range) is encoded exactly. I see no statement drift.

## Issues found
1. Initial states. OQ13 says "regardless of initial conditions"; Lean assumes x(0) ∈ R^n_{≥0}. All three sources define the state space as the nonnegative orthant, so this is the intended meaning. The ledger summary already says "Negative initial states not covered", which is honest. With negative initial states, a coordinate can stay negative for all time (x_i(t) ≥ x_i(0)e^{-t}), so the result does not follow by a time shift. If someone insisted on R^n, that case would be unproved. Severity: MINOR (scope note, already disclosed).
2. Attractor clause of Conjecture 2 ("never active in an attractor") is not formalized. The PR claims only the first clause and labels the second an informal corollary. Make sure no headline says "Conjecture 2 proved" without the qualifier. Severity: MINOR.
3. Loop encoding. G is an arbitrary relation, so hj requires ¬G j j. A user who encoded a "graph" with a loop at j would not be covered. The sources only use simple, loop-free graphs, and W ignores the diagonal anyway. Severity: MINOR, cosmetic.
4. Global existence and uniqueness of solutions is not formalized. As argued under hypothesis 3, this does not weaken the theorem: it applies to every solution, and solutions exist classically. Severity: none (informational).
5. statement.md leaves out the last sentence of OQ13. Harmless. Severity: MINOR.
6. Compilation is not checked here. The file uses recent-Mathlib names and tactics: `push Not`, `HasDerivAt.fun_sum`, `image_le_of_deriv_right_lt_deriv_boundary`, `div_le_iff₀`. Whether these compile against the pinned Mathlib must be confirmed by the external build. Until then, SOLVED_FORMAL rests on that build. Severity: GAP until build output is seen (not a fidelity issue).

## Forbidden constructs and axioms
grep for sorry, admit, axiom declarations, native_decide, unsafe, partial, implemented_by, opaque, extern, decide, and set_option found nothing. The only hit is the final line `#print axioms CTLN.proper_source_dies_legal`. Every lemma is proved with real tactic proofs. Expected axioms: propext, Classical.choice, Quot.sound only (Classical enters through `open Classical` in W and through real analysis). Any other axiom in the build output, or sorryAx, would be FATAL.

## Verdict: CORRECT (for Lean statement fidelity and 6.1 statement fidelity). Formal status depends on the external build confirming that it compiles with standard axioms only.

## Confidence
High. I checked the encoding of W (edge direction), the input θ, the ReLU, the legal range, proper source, the conclusion, and the quantification over all solutions line by line against the source PDFs. The only interpretive choice is x(0) ≥ 0, and all sources explicitly define the dynamics on R^n_{≥0}. I did not assess whether the proof is mathematically correct beyond what the statement check needed, nor novelty (Lienkaemper's Theorem 10.1 is a partial prior result, as OQ13 notes).
