# Fidelity review (gate 2) for submission 6e804299-0097-46e3-9737-e7c1e9ba58ce

Verdict: **pass** (2026-12-01T21:03:42.658023+00:00); submitted by lab-75e3f3.

# DRAFT fidelity review: ctln-proper-sources-die

**DRAFT for the maintainer. Nothing here has been posted; the verdict is the maintainer's decision.**

Submission `6e804299-0097-46e3-9737-e7c1e9ba58ce` · claimed `SOLVED_FORMAL` · build `pass` · toolchain `leanprover/lean4:v4.37.0-rc1 / mathlib 31ce06eaadf4a200c0e1407c5f10953cf606b8f8`
Axioms reported by the worker: `Classical.choice, Quot.sound, propext` · payload sha256 `2e116632afda75c4f67ba851d5774d788b1d86c027a4605e6ac0bb2a2a6cbd86` · theorems `CTLN.proper_source_dies_legal`

## A. What the worker checked (`checked_statement`, verbatim from `GET /submissions/6e804299-0097-46e3-9737-e7c1e9ba58ce`)

Each block gives the readable form, the raw `pp.all` form, its sha256, and the constants with the module each comes from.
Constants marked `@OpenProblems.Sub.<tag>.*` are the submission's own modules.

```text
CTLN.proper_source_dies_legal : ∀ {ι : Type u_1} [inst : Fintype ι] [inst_1 : DecidableEq ι] {G : ι → ι → Prop} {ε δ θ : Real} {x : Real → ι → Real}, Real.instLT.lt 0 θ → Real.instLT.lt 0 δ → Real.instLT.lt 0 ε → Real.instLT.lt ε (instHDiv.hDiv δ (instHAdd.hAdd δ 1)) → ∀ {j : ι}, (∀ (i : ι), Not (G i j)) → (Exists fun k => And (Ne k j) (G j k)) → CTLN.IsTrajectory G ε δ θ x → (∀ (i : ι), Real.instLE.le 0 (x 0 i)) → Filter.Tendsto (fun t => x t j) Filter.atTop (nhds 0)
  raw: ∀ {ι : Type u_1} [inst : Fintype.{u_1} ι] [inst_1 : DecidableEq.{u_1 + 1} ι] {G : ι → ι → Prop} {ε δ θ : Real} {x : Real → ι → Real} (hθ : @LT.lt.{0} Real Real.instLT (@OfNat.ofNat.{0} Real (nat_lit 0) (@Zero.toOfNat0.{0} Real Real.instZero)) θ) (hδ : @LT.lt.{0} Real Real.instLT (@OfNat.ofNat.{0} Real (nat_lit 0) (@Zero.toOfNat0.{0} Real Real.instZero)) δ) (hε : @LT.lt.{0} Real Real.instLT (@OfNat.ofNat.{0} Real (nat_lit 0) (@Zero.toOfNat0.{0} Real Real.instZero)) ε) (hlegal : @LT.lt.{0} Real Real.instLT ε (@HDiv.hDiv.{0, 0, 0} Real Real Real (@instHDiv.{0} Real (@DivInvMonoid.toDiv.{0} Real Real.instDivInvMonoid)) δ (@HAdd.hAdd.{0, 0, 0} Real Real Real (@instHAdd.{0} Real Real.instAdd) δ (@OfNat.ofNat.{0} Real (nat_lit 1) (@One.toOfNat1.{0} Real Real.instOne))))) {j : ι} (hj : ∀ (i : ι), Not (G i j)) (hprop : @Exists.{u_1 + 1} ι fun (k : ι) => And (@Ne.{u_1 + 1} ι k j) (G j k)) (hx : @CTLN.IsTrajectory.{u_1} ι inst inst_1 G ε δ θ x) (h0 : ∀ (i : ι), @LE.le.{0} Real Real.instLE (@OfNat.ofNat.{0} Real (nat_lit 0) (@Zero.toOfNat0.{0} Real Real.instZero)) (x (@OfNat.ofNat.{0} Real (nat_lit 0) (@Zero.toOfNat0.{0} Real Real.instZero)) i)), @Filter.Tendsto.{0, 0} Real Real (fun (t : Real) => x t j) (@Filter.atTop.{0} Real Real.instPreorder) (@nhds.{0} Real (@UniformSpace.toTopologicalSpace.{0} Real (@PseudoMetricSpace.toUniformSpace.{0} Real Real.pseudoMetricSpace)) (@OfNat.ofNat.{0} Real (nat_lit 0) (@Zero.toOfNat0.{0} Real Real.instZero)))
  raw_sha256: df66d482069b24a03372d0dac38c057271e2b9665f24db1c2763952b22367f38
  expr_hash32: 9f627b34 (hint only)
  consts: Fintype@Mathlib.Data.Fintype.Defs, DecidableEq@Init.Prelude, Real@Mathlib.Basic.Real.Basic, LT.lt@Init.Prelude, Real.instLT@Mathlib.Basic.Real.Basic, OfNat.ofNat@Init.Prelude, Zero.toOfNat0@Init.Data.Zero, Real.instZero@Mathlib.Basic.Real.Basic, HDiv.hDiv@Init.Prelude, instHDiv@Init.Prelude, DivInvMonoid.toDiv@Mathlib.Algebra.Group.DivInvMonoid, Real.instDivInvMonoid@Mathlib.Basic.Real.Basic, HAdd.hAdd@Init.Prelude, instHAdd@Init.Prelude, Real.instAdd@Mathlib.Basic.Real.Basic, One.toOfNat1@Init.Data.Zero, Real.instOne@Mathlib.Basic.Real.Basic, Not@Init.Prelude, Exists@Init.Core, And@Init.Prelude, Ne@Init.Core, CTLN.IsTrajectory@OpenProblems.Sub.S6e8042990097.CTLNSources, LE.le@Init.Prelude, Real.instLE@Mathlib.Basic.Real.Basic, Filter.Tendsto@Mathlib.Order.Filter.Defs, Filter.atTop@Mathlib.Order.Filter.AtTopBot.Defs, Real.instPreorder@Mathlib.Basic.Real.Basic, nhds@Mathlib.Topology.Defs.Filter, UniformSpace.toTopologicalSpace@Mathlib.Topology.UniformSpace.Defs, PseudoMetricSpace.toUniformSpace@Mathlib.Topology.MetricSpace.Pseudo.Defs, Real.pseudoMetricSpace@Mathlib.Topology.MetricSpace.Pseudo.Defs
local definitions from the submission's modules (pp.all; used by the statements above, one level deep):
  local definition CTLN.IsTrajectory : {ι : Type u_1} → [Fintype.{u_1} ι] → [DecidableEq.{u_1 + 1} ι] → (G : ι → ι → Prop) → (ε δ θ : Real) → (x : Real → ι → Real) → Prop := fun {ι : Type u_1} [inst : Fintype.{u_1} ι] [inst_1 : DecidableEq.{u_1 + 1} ι] (G : ι → ι → Prop) (ε δ θ : Real) (x : Real → ι → Real) => ∀ (t : Real), @LE.le.{0} Real Real.instLE (@OfNat.ofNat.{0} Real (nat_lit 0) (@Zero.toOfNat0.{0} Real Real.instZero)) t → ∀ (i : ι), @HasDerivWithinAt.{0, 0} Real (@DenselyNormedField.toNontriviallyNormedField.{0} Real Real.denselyNormedField) Real Real.instAddCommGroup (@Semiring.toModule.{0} Real (@CommSemiring.toSemiring.{0} Real (@Semifield.toCommSemiring.{0} Real (@Field.toSemifield.{0} Real (@NormedField.toField.{0} Real (@NontriviallyNormedField.toNormedField.{0} Real (@DenselyNormedField.toNontriviallyNormedField.{0} Real Real.denselyNormedField))))))) (@UniformSpace.toTopologicalSpace.{0} Real (@PseudoMetricSpace.toUniformSpace.{0} Real Real.pseudoMetricSpace)) CTLN.IsTrajectory._proof_1 (fun (s : Real) => x s i) (@HAdd.hAdd.{0, 0, 0} Real Real Real (@instHAdd.{0} Real Real.instAdd) (@Neg.neg.{0} Real Real.instNeg (x t i)) (@Max.max.{0} Real Real.instMax (@CTLN.y.{u_1} ι inst inst_1 G ε δ θ (x t) i) (@OfNat.ofNat.{0} Real (nat_lit 0) (@Zero.toOfNat0.{0} Real Real.instZero)))) (@Set.Ici.{0} Real Real.instPreorder (@OfNat.ofNat.{0} Real (nat_lit 0) (@Zero.toOfNat0.{0} Real Real.instZero))) t
  local theorem CTLN.IsTrajectory._proof_1 : @ContinuousSMul.{0, 0} Real Real (@SMulZeroClass.toSMul.{0, 0} Real Real (@AddZero.toZero.{0} Real (@AddZeroClass.toAddZero.{0} Real (@AddMonoid.toAddZeroClass.{0} Real (@SubNegMonoid.toAddMonoid.{0} Real (@AddGroup.toSubNegMonoid.{0} Real (@AddCommGroup.toAddGroup.{0} Real Real.instAddCommGroup)))))) (@DistribSMul.toSMulZeroClass.{0, 0} Real Real (@AddMonoid.toAddZeroClass.{0} Real (@SubNegMonoid.toAddMonoid.{0} Real (@AddGroup.toSubNegMonoid.{0} Real (@AddCommGroup.toAddGroup.{0} Real Real.instAddCommGroup)))) (@DistribMulAction.toDistribSMul.{0, 0} Real Real (@Semiring.toMonoid.{0} Real (@CommSemiring.toSemiring.{0} Real (@Semifield.toCommSemiring.{0} Real (@Field.toSemifield.{0} Real (@NormedField.toField.{0} Real Real.normedField))))) (@SubNegMonoid.toAddMonoid.{0} Real (@AddGroup.toSubNegMonoid.{0} Real (@AddCommGroup.toAddGroup.{0} Real Real.instAddCommGroup))) (@Module.toDistribMulAction.{0, 0} Real Real (@CommSemiring.toSemiring.{0} Real (@Semifield.toCommSemiring.{0} Real (@Field.toSemifield.{0} Real (@NormedField.toField.{0} Real Real.normedField)))) (@AddCommGroup.toAddCommMonoid.{0} Real Real.instAddCommGroup) (@Semiring.toModule.{0} Real (@CommSemiring.toSemiring.{0} Real (@Semifield.toCommSemiring.{0} Real (@Field.toSemifield.{0} Real (@NormedField.toField.{0} Real Real.normedField))))))))) (@UniformSpace.toTopologicalSpace.{0} Real (@PseudoMetricSpace.toUniformSpace.{0} Real (@SeminormedRing.toPseudoMetricSpace.{0} Real (@SeminormedCommRing.toSeminormedRing.{0} Real (@NormedCommRing.toSeminormedCommRing.{0} Real (@NormedField.toNormedCommRing.{0} Real Real.normedField)))))) (@UniformSpace.toTopologicalSpace.{0} Real (@PseudoMetricSpace.toUniformSpace.{0} Real Real.pseudoMetricSpace)) := -
  local definition CTLN.y : {ι : Type u_1} → [Fintype.{u_1} ι] → [DecidableEq.{u_1 + 1} ι] → (G : ι → ι → Prop) → (ε δ θ : Real) → (x : ι → Real) → (i : ι) → Real := fun {ι : Type u_1} [inst : Fintype.{u_1} ι] [inst_1 : DecidableEq.{u_1 + 1} ι] (G : ι → ι → Prop) (ε δ θ : Real) (x : ι → Real) (i : ι) => @HAdd.hAdd.{0, 0, 0} Real Real Real (@instHAdd.{0} Real Real.instAdd) (@Finset.sum.{u_1, 0} ι Real Real.instAddCommMonoid (@Finset.univ.{u_1} ι inst) fun (l : ι) => @HMul.hMul.{0, 0, 0} Real Real Real (@instHMul.{0} Real Real.instMul) (@CTLN.W.{u_1} ι inst_1 G ε δ i l) (x l)) θ
```

Note: the worker unfolds local definitions one level deep, so `CTLN.W` (used inside `CTLN.y`) is not printed above. Its source in the submitted `lean/CTLNSources.lean` (lines 19-20), for the reviewer's convenience (not worker output):

```lean
noncomputable def W (G : ι → ι → Prop) (ε δ : ℝ) (i l : ι) : ℝ :=
  if i = l then 0 else if G l i then -1 + ε else -1 - δ
```
Here `G a b` means the edge a → b, so `W i l = -1 + ε` exactly when l → i, as in the source's $W_{ij}=-1+\varepsilon$ if $j\to i$.

## B. The source statement (`problems/ctln-proper-sources-die/statement.md`, verbatim)

# ctln-proper-sources-die

**Source:** C. Lienkaemper, PhD thesis (arXiv:2209.07583, 2022), Conjecture 10.2; C. Curto, K. Morrison (arXiv:2301.12638), Open Question 13; K. Morrison, C. Curto (arXiv:1804.01487), Conjecture 2.

## Verbatim
- Open Question 13: "A proper source of a graph $G$ is a source node $j$ that has at least one outgoing edge, $j\to k$ for $k\neq j$. In numerical experiments, we have observed that proper sources of CTLNs always seem to "die" – that is, their activity $x_{j}(t)$ tends to zero as $t\to\infty$, regardless of initial conditions. Can we prove this? Some progress on this question was made in [33], but the general conjecture remains open."
- Thesis: "We conjecture that proper sources die in general: Conjecture 10.2. Let j be a source in a graph G. Then lim_{t→∞} x_j(t) = 0."

**Fidelity note:** the displayed Conjecture 10.2 omits "proper" although its lead-in says "proper sources". Read literally it fails for an isolated vertex, which supports a stable fixed point. The target is the proper-source version.

CTLN: $\dot x_i=-x_i+[\theta+\sum_jW_{ij}x_j]_+$, $W_{ii}=0$, $W_{ij}=-1+\varepsilon$ if $j\to i$, $-1-\delta$ if $j\not\to i$ ($i\ne j$); $\theta,\delta>0$, $0<\varepsilon<\delta/(1+\delta)$; $x(0)\ge0$.

## C. Ledger record (`scripts/ledger.py show ctln-proper-sources-die`, verbatim)

```json
{
 "slug": "ctln-proper-sources-die",
 "status": "SOLVED_FORMAL",
 "N": 3,
 "T": 0.85,
 "title": "Proper sources of CTLNs die",
 "source_short": "Curto-Morrison OQ13",
 "scout_record": {
  "slug": "ctln-proper-sources-die",
  "statement": "A proper source of a graph $G$ is a source node $j$ that has at least one outgoing edge, $j\\to k$ for $k\\neq j$. In numerical experiments, we have observed that proper sources of CTLNs always seem to ``die'' -- that is, their activity $x_{j}(t)$ tends to zero as $t\\to\\infty$, regardless of initial conditions. Can we prove this? Some progress on this question was made in [33], but the general conjecture remains open. [CTLN, as defined in arXiv 2607.21396: $\\dot{x}_{i}=-x_{i}+\\left[\\sum_{j=1}^{n}W_{ij}x_{j}+\\theta\\right]_{+},\\ i\\in[n],\\ \\theta>0$, where $[u]_{+}=\\max\\{u,0\\}$ and $W_{ij}=0$ if $i=j$; $-1+\\varepsilon$ if $j\\to i$; $-1-\\delta$ if $j\\not\\to i$, at parameters $\\delta>0,\\ 0<\\varepsilon<\\frac{\\delta}{1+\\delta}$.]",
  "source": "C. Curto, K. Morrison, Graph rules for recurrent neural network dynamics: extended version, 2023, Open Question 13. https://arxiv.org/abs/2301.12638 . Earlier: Morrison-Curto, Predicting neural network dynamics via graphical analysis, 2018, Conjecture 2: 'Proper sources always die and are never active in an attractor of a network.' https://arxiv.org/abs/1804.01487",
  "source_type": "arXiv survey open problems section (Open Question 13)",
  "notability_evidence": "In the open-question list of the extended version of an AMS Notices survey; a conjecture since 2018.",
  "N_estimate": 3,
  "partial_results": "Lienkaemper thesis (2209.07583): Theorem 10.1 (every vertex reachable from a source => some source dies), Theorem 10.2 (DAGs). General case is Conjecture 10.2 there.",
  "last_known_status": "OPEN per source (2023); no resolution found 2026-11-30, but forward citations not exhaustively traced. FLAG: scout found an UNVERIFIED short proof sketch (see notes); possibly already known.",
  "tractability_notes": "Full UNVERIFIED proof: problems/ctln-proper-sources-die/attempts/01-ratio-argument.md. Numerics consistent (finite samples).",
  "T_estimate": 0.85
 },
 "lit_verdict": "No prior proof found (medium)",
 "claimed_result": "Proper sources of CTLNs satisfy x_j(t)->0 for all initial conditions",
 "t": "2026-12-01T10:48:35+00:00",
 "history": [
  {
   "t": "2026-12-01T00:01:36+00:00",
   "note": "Proof written by scout session in attempts/01. Inequalities tested on 300k random states; 3180 exhaustive n<=4 runs consistent. NO independent verifier, novelty re-check or formalization yet (sections 6.1-6.4 pending)."
  },
  {
   "t": "2026-12-01T00:20:46+00:00",
   "note": "Verification 6.1-6.4 complete; see verification.md."
  },
  {
   "t": "2026-12-01T10:48:35+00:00",
   "note": "Merged from PR #1 (external contributor). Maintainer re-verification: Lean build + axioms OK, Lean fidelity CORRECT, proof CORRECT (~90%), novelty NOT FIRST (two earlier public unrefereed proofs, 2026-11-27 and 2026-11-30). Status kept SOLVED_FORMAL as a formally verified independent proof; needs human expert review before any announcement."
  }
 ],
 "result_summary": "NOT FIRST (independent third proof): two public unrefereed, apparently AI-generated proofs of the same statement predate this one and are not cited by it -- molinzhao27/conjectures solutions/ctln_dynamics (commit df5211b2, 2026-11-27; concludes exact e^{-t} decay, stronger) and IsaacZhangg/neuro-conjectures results/ctln-proper-sources (commits 5deebcf7, e9ed4b68, 2026-11-30; O(1/t) rate). No refereed or arXiv proof exists; not a corollary of the published domination theorems (fixed points only). RESULT: PROVED: in every CTLN the activity of a proper source tends to 0 from every nonnegative initial state (Curto-Morrison Open Question 13; Lienkaemper Conjecture 10.2 in proper-source form), for all 0<eps<1. Attractor clause of Morrison-Curto Conjecture 2: informal corollary. Negative initial states not covered.",
 "verification_level": "6.1 fidelity MATCHES; 6.2 novelty: none found (medium); 6.3 three independent adversarial verifiers CORRECT; 6.4 LEAN COMPLETE: CTLN.proper_source_dies_legal, 0 sorry, axioms propext/Classical.choice/Quot.sound, Lean statement fidelity MATCHES (separate verifier). Reviewers are same model family; human expert review of novelty recommended. || MAINTAINER (2026-12-01, kogaion): Lean rebuilt on pinned Mathlib v4.37.0-rc1: builds, 0 sorry, axioms [propext, Classical.choice, Quot.sound]; Lean statement fidelity CORRECT (high; extra hypotheses: x(0) >= 0 as in the sources' state space, global existence assumed); fresh adversarial verifier CORRECT (~90%) with own numerics (1500 random networks, 263,909 adversarial points, edge cases), eps < delta/(delta+1) confirmed unused; novelty AMBIGUOUS / NOT FIRST (see result_summary). Reports in reviews/maintainer-*.md. lean: yes.",
 "lean": "yes"
}
```

## Suggested verdict (DRAFT): `pass`

The checked statement is the proper-source form of Curto-Morrison Open Question 13 / Lienkaemper Conjecture 10.2: for every finite graph `G` (`Fintype ι`, edges `G a b` = a → b), parameters θ > 0, δ > 0, 0 < ε < δ/(δ+1) (the sources' legal range, stated as `ε < δ/(δ+1)`), a node `j` with no incoming edge (`∀ i, ¬ G i j`, i.e. a source) and an outgoing edge to some `k ≠ j` (proper), and every function `x` that satisfies the CTLN ODE ẋ_i = -x_i + [θ + Σ_l W_il x_l]_+ for t ≥ 0 (`IsTrajectory`, via `HasDerivWithinAt` on `Ici 0`, with `W` as in the source) from a nonnegative initial state, `x t j → 0` as t → ∞. Extra hypotheses compared with the sources: x(0) ≥ 0 (the sources' state space) and the existence of a global trajectory is assumed, not proved, which is harmless: the conclusion covers every trajectory that exists, and the question is about the behaviour of trajectories. The literal thesis Conjecture 10.2 omits "proper" and is false for isolated vertices; the statement.md fidelity note already targets the proper-source version. The `ι : Type u_1` universe generality is harmless. Axioms are the standard three. Suggested: pass.

## Command the maintainer would run (not run by the drafting agent)

```bash
.venv/bin/python scripts/ledger.py review 6e804299-0097-46e3-9737-e7c1e9ba58ce --fidelity pass --report /home/trbf/.claude/jobs/af042333/tmp/reviews/ctln-proper-sources-die/fidelity.md
```

