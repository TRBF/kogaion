# Fidelity review (gate 2) for submission e311c37a-db61-47df-b295-cb1fdccc5fcd

Verdict: **partial** (2026-12-01T21:03:44.303636+00:00); submitted by lab-75e3f3.

# DRAFT fidelity review: lattice-sensitivity-zd-colorings

**DRAFT for the maintainer. Nothing here has been posted; the verdict is the maintainer's decision.**

Submission `e311c37a-db61-47df-b295-cb1fdccc5fcd` · claimed `SOLVED_FORMAL` · build `pass` · toolchain `leanprover/lean4:v4.37.0-rc1 / mathlib 31ce06eaadf4a200c0e1407c5f10953cf606b8f8`
Axioms reported by the worker: `Classical.choice, Quot.sound, propext` · payload sha256 `e2f01d3e14188b18fc8892d32c94fc16fe9dcdfbf13ee4a156d7536ccab358dc` · theorems `LatticeSensitivity.lattice_sensitivity_lower_bound`

## A. What the worker checked (`checked_statement`, verbatim from `GET /submissions/e311c37a-db61-47df-b295-cb1fdccc5fcd`)

Each block gives the readable form, the raw `pp.all` form, its sha256, and the constants with the module each comes from.
Constants marked `@OpenProblems.Sub.<tag>.*` are the submission's own modules.

```text
LatticeSensitivity.lattice_sensitivity_lower_bound : ∀ {d : Nat} (C : LatticeSensitivity.Pt d → Bool), LatticeSensitivity.NontrivialColoring C → Exists fun x => instLENat.le d (instHMul.hMul 3 (instHPow.hPow (LatticeSensitivity.sens C x) 4))
  raw: ∀ {d : Nat} (C : LatticeSensitivity.Pt d → Bool) (hC : @LatticeSensitivity.NontrivialColoring d C), @Exists.{1} (LatticeSensitivity.Pt d) fun (x : LatticeSensitivity.Pt d) => @LE.le.{0} Nat instLENat d (@HMul.hMul.{0, 0, 0} Nat Nat Nat (@instHMul.{0} Nat instMulNat) (@OfNat.ofNat.{0} Nat (nat_lit 3) (instOfNatNat (nat_lit 3))) (@HPow.hPow.{0, 0, 0} Nat Nat Nat (@instHPow.{0, 0} Nat Nat (@NPow.toPow.{0} Nat (@Monoid.toNPow.{0} Nat Nat.instMonoid))) (@LatticeSensitivity.sens d C x) (@OfNat.ofNat.{0} Nat (nat_lit 4) (instOfNatNat (nat_lit 4)))))
  raw_sha256: d0d2f1b5b5a3914be0c2e87d0e7160d81df95fcbcfa62f7eec41d9afd15d315c
  expr_hash32: 7420e25d (hint only)
  consts: Nat@Init.Prelude, LatticeSensitivity.Pt@OpenProblems.Sub.Se311c37adb61.LatticeSensitivity, Bool@Init.Prelude, LatticeSensitivity.NontrivialColoring@OpenProblems.Sub.Se311c37adb61.LatticeSensitivity, Exists@Init.Core, LE.le@Init.Prelude, instLENat@Init.Prelude, HMul.hMul@Init.Prelude, instHMul@Init.Prelude, instMulNat@Init.Prelude, OfNat.ofNat@Init.Prelude, instOfNatNat@Init.Prelude, HPow.hPow@Init.Prelude, instHPow@Init.Prelude, NPow.toPow@Mathlib.Algebra.Group.Monoid, Monoid.toNPow@Mathlib.Algebra.Group.Monoid, Nat.instMonoid@Mathlib.Algebra.Group.Nat.Defs, LatticeSensitivity.sens@OpenProblems.Sub.Se311c37adb61.LatticeSensitivity
local definitions from the submission's modules (pp.all; used by the statements above, one level deep):
  local definition LatticeSensitivity.Pt : (d : Nat) → Type := fun (d : Nat) => Fin d → Int
  local definition LatticeSensitivity.NontrivialColoring : {d : Nat} → (C : LatticeSensitivity.Pt d → Bool) → Prop := fun {d : Nat} (C : LatticeSensitivity.Pt d → Bool) => And (@Eq.{1} Bool (C (@OfNat.ofNat.{0} (LatticeSensitivity.Pt d) (nat_lit 0) (@Zero.toOfNat0.{0} (LatticeSensitivity.Pt d) (@Pi.instZero.{0, 0} (Fin d) (fun (a : Fin d) => Int) fun (i : Fin d) => @MulZeroClass.toZero.{0} Int (@instMulZeroClassOfSemiring.{0} Int Int.instSemiring))))) Bool.false) (∀ (i : Fin d), @Exists.{1} Int fun (b : Int) => And (@Ne.{1} Int b (@OfNat.ofNat.{0} Int (nat_lit 0) (@instOfNat (nat_lit 0)))) (@Eq.{1} Bool (C (@Pi.single.{0, 0} (Fin d) (fun (a : Fin d) => Int) (fun (i : Fin d) => @MulZeroClass.toZero.{0} Int (@instMulZeroClassOfSemiring.{0} Int Int.instSemiring)) (instDecidableEqFin d) i b)) Bool.true))
  local definition LatticeSensitivity.sens : {d : Nat} → (C : LatticeSensitivity.Pt d → Bool) → (x : LatticeSensitivity.Pt d) → Nat := fun {d : Nat} (C : LatticeSensitivity.Pt d → Bool) (x : LatticeSensitivity.Pt d) => @Set.ncard.{0} (LatticeSensitivity.Pt d) (@Set.ofPred.{0} (LatticeSensitivity.Pt d) fun (y : LatticeSensitivity.Pt d) => And (@LatticeSensitivity.LatticeAdj d x y) (@Ne.{1} Bool (C y) (C x)))
  local definition LatticeSensitivity.LatticeAdj : {d : Nat} → (x y : LatticeSensitivity.Pt d) → Prop := fun {d : Nat} (x y : LatticeSensitivity.Pt d) => @Eq.{1} Int (@Finset.sum.{0, 0} (Fin d) Int Int.instAddCommMonoid (@Finset.univ.{0} (Fin d) (Fin.fintype d)) fun (i : Fin d) => @HPow.hPow.{0, 0, 0} Int Nat Int (@instHPow.{0, 0} Int Nat (@NPow.toPow.{0} Int (@Monoid.toNPow.{0} Int Int.instMonoid))) (@HSub.hSub.{0, 0, 0} Int Int Int (@instHSub.{0} Int Int.instSub) (x i) (y i)) (@OfNat.ofNat.{0} Nat (nat_lit 2) (instOfNatNat (nat_lit 2)))) (@OfNat.ofNat.{0} Int (nat_lit 1) (@instOfNat (nat_lit 1)))
```

For the reader (not worker output), the same definitions in the submitted `lean/LatticeSensitivity.lean` (lines 47-59, 236-237):

```lean
abbrev Pt (d : ℕ) := Fin d → ℤ
def LatticeAdj {d : ℕ} (x y : Pt d) : Prop := ∑ i, (x i - y i) ^ 2 = 1
def NontrivialColoring {d : ℕ} (C : Pt d → Bool) : Prop :=
  C 0 = false ∧ ∀ i : Fin d, ∃ b : ℤ, b ≠ 0 ∧ C (Pi.single i b) = true
noncomputable def sens {d : ℕ} (C : Pt d → Bool) (x : Pt d) : ℕ :=
  {y : Pt d | LatticeAdj x y ∧ C y ≠ C x}.ncard
theorem lattice_sensitivity_lower_bound {d : ℕ} (C : Pt d → Bool) (hC : NontrivialColoring C) :
    ∃ x : Pt d, d ≤ 3 * sens C x ^ 4
```

## B. The source statement (`problems/lattice-sensitivity-zd-colorings/statement.md`, verbatim)

# lattice-sensitivity-zd-colorings

**Slug:** `lattice-sensitivity-zd-colorings`  
**Source:** Scott Aaronson, 'The "sensitivity" of 2-colorings of the d-dimensional integer lattice', MathOverflow Q31482, 2010-07-12, score 55. https://mathoverflow.net/q/31482 ; Aaronson et al., 'Variations on the Sensitivity Conjecture' (ToC Graduate Surveys, arXiv 1011.0354); M. Boppana, 'Lattice variant of the sensitivity conjecture' (arXiv 1207.1824).  
**Source type:** MO question 31482 (Aaronson)

## Exact statement (verbatim from source, as recorded by scout)

Consider the $d$-dimensional integer lattice, $Z^d$.  Call two points in $Z^d$ "neighbors" if their Euclidean distance is 1 (i.e., if they differ by 1 on exactly one coordinate).

Let $C$ be a two-coloring of $Z^d$, which makes each point either red or blue.  We'll assume $C$ has the following "nontriviality" property: the origin is colored red, but on each of the $d$ axes through the origin, there's a point on that axis that's colored blue.

Let the "sensitivity" of a point $x$ with respect to $C$, or $s_x(C)$, be the number of $x$'s neighbors that are colored differently from $x$.  Then let $s(C) = \max_{x \in Z^d} s_x(C)$.

QUESTION: Can you give me any decent lower bound on $s(C)$ in terms of $d$?  For example, that $s(C) \ge k \sqrt{d}$ for some constant $k > 0$?

## Notability evidence
Posed by Aaronson as a stronger variant of the sensitivity conjecture; Hatami–Kulkarni–Pankratov survey; Boppana paper; MO score 55.

## Known partial results (per scout)
Upper construction s(C)=O(sqrt d) (from Rubinstein's function); Pálvölgyi: with d blue axis-parallel affine subspaces, sensitivity s possible up to d=2s^2-s. Boppana (2012) proved partial results (e.g., for restricted colorings). Huang (2019) proved the Boolean sensitivity conjecture, but the lattice variant (which would imply it) is not implied by Huang's theorem.

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open as stated (no polynomial lower bound s(C) >= d^{Ω(1)} known) — status after Huang not explicitly confirmed in a recent source; flag for verification.

## Tractability notes (per scout)
Huang's spectral signing method on hypercube might extend to Z^d (or finite grids [m]^d with Gray-code structure); small d/m computational search (SAT) for colorings with low sensitivity gives data. A clean proof via Huang-type signed adjacency matrices on grid graphs is plausible-ish.

## Scores (orchestrator, initial)
N = 3, T = 0.2

Boppana's Conjecture 1, which the submission summary names as the target (arXiv:1207.1824; quoted verbatim in
`problems/lattice-sensitivity-zd-colorings/writeup.tex` line 46, checked against the arXiv source in
`verification_attempt02.md`; not re-fetched for this draft):

> **Conjecture 1** (Aaronson). There exist constants $c$ and $k$ such that for all non-trivial colorings $C$, $d \leq c \cdot s(C)^{k}$.

## C. Ledger record (`scripts/ledger.py show lattice-sensitivity-zd-colorings`, verbatim)

```json
{
 "slug": "lattice-sensitivity-zd-colorings",
 "status": "SOLVED_FORMAL",
 "N": 3,
 "T": 0.2,
 "title": "lattice-sensitivity-zd-colorings",
 "source_short": "MO question 31482 (Aaronson)",
 "discovery_file": "mo_tcs",
 "scout_record": {
  "slug": "lattice-sensitivity-zd-colorings",
  "statement": "Consider the $d$-dimensional integer lattice, $Z^d$.  Call two points in $Z^d$ \"neighbors\" if their Euclidean distance is 1 (i.e., if they differ by 1 on exactly one coordinate).\n\nLet $C$ be a two-coloring of $Z^d$, which makes each point either red or blue.  We'll assume $C$ has the following \"nontriviality\" property: the origin is colored red, but on each of the $d$ axes through the origin, there's a point on that axis that's colored blue.\n\nLet the \"sensitivity\" of a point $x$ with respect to $C$, or $s_x(C)$, be the number of $x$'s neighbors that are colored differently from $x$.  Then let $s(C) = \\max_{x \\in Z^d} s_x(C)$.\n\nQUESTION: Can you give me any decent lower bound on $s(C)$ in terms of $d$?  For example, that $s(C) \\ge k \\sqrt{d}$ for some constant $k > 0$?",
  "source": "Scott Aaronson, 'The \"sensitivity\" of 2-colorings of the d-dimensional integer lattice', MathOverflow Q31482, 2010-07-12, score 55. https://mathoverflow.net/q/31482 ; Aaronson et al., 'Variations on the Sensitivity Conjecture' (ToC Graduate Surveys, arXiv 1011.0354); M. Boppana, 'Lattice variant of the sensitivity conjecture' (arXiv 1207.1824).",
  "source_type": "MO question 31482 (Aaronson)",
  "notability_evidence": "Posed by Aaronson as a stronger variant of the sensitivity conjecture; Hatami–Kulkarni–Pankratov survey; Boppana paper; MO score 55.",
  "N_estimate": 3,
  "partial_results": "Upper construction s(C)=O(sqrt d) (from Rubinstein's function); Pálvölgyi: with d blue axis-parallel affine subspaces, sensitivity s possible up to d=2s^2-s. Boppana (2012) proved partial results (e.g., for restricted colorings). Huang (2019) proved the Boolean sensitivity conjecture, but the lattice variant (which would imply it) is not implied by Huang's theorem.",
  "last_known_status": "Open as stated (no polynomial lower bound s(C) >= d^{Ω(1)} known) — status after Huang not explicitly confirmed in a recent source; flag for verification.",
  "tractability_notes": "Huang's spectral signing method on hypercube might extend to Z^d (or finite grids [m]^d with Gray-code structure); small d/m computational search (SAT) for colorings with low sensitivity gives data. A clean proof via Huang-type signed adjacency matrices on grid graphs is plausible-ish.",
  "T_estimate": 0.2
 },
 "t": "2026-11-27T20:45:50+00:00",
 "history": [
  {
   "t": "2026-11-27T14:58:09+00:00",
   "note": "discovered by scout"
  },
  {
   "t": "2026-11-27T18:07:19+00:00",
   "note": "lit-check batch 3 dispatched"
  },
  {
   "t": "2026-11-27T18:14:03+00:00",
   "note": "lit-check done. Target: any uniform (k-free) lower bound tending to infinity, ideally Omega(sqrt d) or d^{1/4}. Route: remove min-width factor from Boppana reduction, then Huang. Dispatching 2 solvers."
  },
  {
   "t": "2026-11-27T18:19:46+00:00",
   "note": "Solver 01 claims FULL PROOF of Omega(d^{1/4}) uniform bound (answers the MO question as posed; sqrt d target still open). Dispatching 3 independent verifiers + novelty check (esp. Zeng-Hou products-of-paths Huang analogue, Aaronson blog comments)."
  },
  {
   "t": "2026-11-27T18:24:37+00:00",
   "note": "Verifiers V1 and V3: CORRECT (~90% each), no FATAL/GAP; cited theorems (Nisan-Szegedy bs<=2deg^2, Tal bs<=deg^2, Huang Thm 1.2 s>=sqrt(deg)) checked with exact hypotheses; telescoping and Fourier-to-corner-difference identities verified numerically by fresh code. Remaining doubt = novelty only. Awaiting V2 + novelty check."
  },
  {
   "t": "2026-11-27T18:33:38+00:00",
   "note": "Novelty: NEW (med-high). No k-free bound anywhere (MO thread ends 2019 with still open; Aaronson blog comments; citers of Boppana and HKP survey; product-graph Huang analogues need induced subgraphs of size > alpha, inapplicable). Must cite: Asensio-Filmus-Garcia-Marco-Knauer arXiv:2505.08951 Thm 1.2 (subcube restriction + Huang, Hamming sensitivity) as closest technique; telescoping = standard Newton forward differences. Consequence to state: OpenAI Lean-verified preprint (2026-09-25) bs >= s^alpha, alpha>2, + Boppana s4 reduction => nontrivial colourings with s(C)=o(sqrt d), so the sqrt d target is conditionally FALSE; true exponent in [1/4, 1/alpha]. Awaiting V2."
  },
  {
   "t": "2026-11-27T18:38:21+00:00",
   "note": "Promoted to PARTIAL. V2: CORRECT (90%), 4312 numerical checks on structured/random colourings d<=6, zero failures. Recommend informing Aaronson/domotorp after human review."
  },
  {
   "t": "2026-11-27T18:50:00+00:00",
   "note": "writeup.tex + writeup.pdf (11 pages) written; fourth reader found no error; framing: observation from Huang theorem, unit-step telescoping is the new ingredient, 2505.08951 credited; sqrt d form conditionally false via OpenAI 2026 preprint (unverified by us). Lean attempt in progress."
  },
  {
   "t": "2026-11-27T19:35:06+00:00",
   "note": "Solver 02 (constructions/small d) independently re-derived s(C) >= (d/2)^{1/4} via the dual route (Huang bounds unit-cube degree by r^2, telescoping, then Nisan-Szegedy), with refinement r(C) = max #axes with a differently coloured neighbour. Extras (UNVERIFIED): exact divided-difference certificates give s >= r >= 3 for all d >= 11 and >= 4 for d >= 48; min s(C) = 2 for d = 2..6, open for d = 7..10. Claims the result settles Boppana (arXiv:1207.1824) Conjecture 1 (d <= c s^k) -- to be checked against the paper. Dispatching verifier + writeup update."
  },
  {
   "t": "2026-11-27T19:44:02+00:00",
   "note": "Upgraded to SOLVED_INFORMAL for Boppana Conjecture 1. writeup.tex updated (15 pages): r(C) form, both derivations, exact small-d certificates with nodes/weights, Boppana Conj 1 quoted; Boppana typo (s<=r<=2s) corrected to r<=s<=2r. Recommend: human expert review, then notify Aaronson/Boppana/domotorp (MO thread)."
  },
  {
   "t": "2026-11-27T20:21:11+00:00",
   "note": "LEAN COMPLETE: lake build succeeds (4695 jobs), 0 sorry/admit/axiom/native_decide, #print axioms = propext/Classical.choice/Quot.sound for all theorems. Main: lattice_sensitivity_lower_bound: NontrivialColoring C -> exists x, d <= 3 * sens C x ^ 4 (constant 3 not 2: self-contained Nisan-Szegedy variant deg <= D -> d <= 3D^2 via symmetrisation + Lagrange interpolation at nodes m j^2; sharp Ehlich-Zeller not in Mathlib). Huang via Mathlib Archive/Sensitivity.lean copied verbatim + Gotsman-Linial step huang_full_degree. Also sens_ge_sqrt_of_corner_coeff and real-power form (d/3)^{1/4}. Boppana Conj 1 proved formally with c=3,k=4. Dispatching Lean statement-fidelity verifier (6.4)."
  },
  {
   "t": "2026-11-27T20:45:50+00:00",
   "note": "Promoted to SOLVED_FORMAL (Boppana Conjecture 1 with c=3, k=4). Writeup Lean paragraph updated."
  }
 ],
 "lit_verdict": "OPEN (med-high). MO 31482 (Aaronson). Huang 2019 does not settle it (domotorp on thread). Known: upper bound s=O(sqrt d) (d=2s^2-s colourings); lower bounds only with min-width k: Boppana s >= (1/k)(d/c_k)^{1/k}; via Boppana reduction + Huang: s >= d^{1/4}/k (folklore). No source proves s(C) -> infinity uniformly",
 "claimed_result": "Uniform lower bound: every nontrivial 2-colouring C of Z^d (origin red, a blue point on each axis) has s(C) >= (d/2)^{1/4} (>= d^{1/4} via Tal), independent of min-width k. Method: corner-cube function G(z)=C(sum z_i b_i e_i) has bs >= d at 0 so deg G >= sqrt(d/2) (Nisan-Szegedy); telescoping identity transfers a nonzero top Fourier coefficient on S to a nonzero unit mixed difference at some lattice point x, i.e. C restricted to the unit cube x+{0,1}^S has full degree |S|; Huang gives a vertex of that cube with >= sqrt|S| sensitive directions",
 "result_summary": "PROVED (exactly as stated): Boppana arXiv:1207.1824 Conjecture 1 (attributed to Aaronson) -- there exist constants c, k such that every nontrivial 2-colouring C of Z^d (origin red, a blue point on each axis) satisfies d <= c s(C)^k -- holds with c = 2, k = 4; equivalently s(C) >= r(C) >= (d/2)^{1/4} where r(C) = max number of axes with a differently coloured neighbour. Two independent derivations (corner function + Nisan-Szegedy + telescoping + Huang; and the dual). Exact small cases: min s = 2 for d <= 6, >= 3 for d >= 11, >= 4 for d >= 48 (tight for the degree method); d = 7..10 open. NOT proved: the k*sqrt(d) example from MO 31482, which is conditionally FALSE given the 2026 superquadratic bs/s separation. True exponent in [1/4, 1/alpha].",
 "verification_level": "6.1 fidelity: Boppana Conj 1 quoted verbatim and matched; 6.2 novelty NEW (med-high); 6.3 three independent adversarial verifiers + two further readers, two independent derivations; 6.4 LEAN COMPLETE: lattice_sensitivity_lower_bound (exists x, d <= 3 * sens C x ^ 4), 0 sorry, axioms propext/Classical.choice/Quot.sound, Huang byte-identical to Mathlib Archive, Nisan-Szegedy variant proved in Lean; Lean statement fidelity FAITHFUL (separate verifier, 97%). Constant 2 informal only, constant 3 formal. STILL recommend human expert review of novelty before announcement."
}
```

## Comparison

| source (MO 31482 / Boppana Conj. 1) | checked statement | match |
|---|---|---|
| points of $Z^d$ | `Pt d = Fin d → ℤ` | yes |
| neighbours: Euclidean distance 1 | `LatticeAdj x y := ∑ i, (x i - y i)^2 = 1` (squared distance 1 over ℤ, i.e. differ by ±1 in exactly one coordinate) | yes |
| two-colouring, red/blue | `C : Pt d → Bool`, red = `false`, blue = `true` | yes |
| origin red | `C 0 = false` | yes |
| on each of the $d$ axes a blue point | `∀ i, ∃ b ≠ 0, C (Pi.single i b) = true` (the point $b e_i$, $b \ne 0$; the origin itself is red, so $b \ne 0$ is no restriction) | yes |
| $s_x(C)$ = number of neighbours coloured differently from $x$ | `sens C x := ncard {y | LatticeAdj x y ∧ C y ≠ C x}` (the set has at most $2d$ elements, so `ncard` is its true cardinality; finiteness is proved in the file) | yes |
| $s(C) = \max_x s_x(C)$; claim $d \le c\, s(C)^k$ | `∃ x, d ≤ 3 * sens C x ^ 4`, i.e. $d \le 3\, s(C)^4$ since $s(C) \ge s_x(C)$ for that $x$ (and the max exists, $s_x \le 2d$) | yes, with $c = 3$, $k = 4$ |
| all $d$ | `{d : ℕ}` universally quantified, `d = 0` included (trivially true) | yes |

## Suggested verdict (DRAFT): `pass`

The checked statement is exactly Boppana's Conjecture 1 (Aaronson's polynomial form of MathOverflow 31482) with explicit
constants $c = 3$, $k = 4$: every nontrivial 2-colouring of $Z^d$ (origin red, a blue point $b e_i$, $b \neq 0$, on each
axis) has a point $x$ with $d \le 3\, s_x(C)^4$, hence $s(C) \ge (d/3)^{1/4}$. The lattice, the neighbour relation,
the nontriviality condition and the sensitivity are each encoded literally (table above); there are no extra
hypotheses, and the existential over $x$ is equivalent to the bound on the maximum. Axioms are the standard three.

Caveats the maintainer should weigh, none of which changes the suggested verdict for the claim as submitted:
- `statement.md` records the open-ended MO question ("any decent lower bound ... for example $k\sqrt d$"). The submission
  claims Boppana's Conjecture 1 (the polynomial form), not the $k\sqrt d$ example, which is not proved (the ledger says it
  is conditionally false). The submission summary states the Boppana form, so the claim and the checked statement agree.
- The formal constant is $c = 3$; the informal writeup's $c = 2$ (and $c = 1$ via Tal) is not what was checked.
  Conjecture 1 only asks for some constants, so this does not matter for fidelity.

## Command the maintainer would run (not run by the drafting agent)

```bash
.venv/bin/python scripts/ledger.py review e311c37a-db61-47df-b295-cb1fdccc5fcd --fidelity pass --report /home/trbf/.claude/jobs/af042333/tmp/reviews/lattice-sensitivity-zd-colorings/fidelity.md
```

