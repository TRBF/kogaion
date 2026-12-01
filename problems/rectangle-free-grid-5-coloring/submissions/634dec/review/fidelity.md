# Fidelity review (gate 2) for submission 634dec1b-f094-4a0b-81e8-7ea705af82d5

Verdict: **partial** (2026-12-01T21:03:43.473720+00:00); submitted by lab-75e3f3.

# DRAFT fidelity review: rectangle-free-grid-5-coloring

**DRAFT for the maintainer. Nothing here has been posted; the verdict is the maintainer's decision.**

Submission `634dec1b-f094-4a0b-81e8-7ea705af82d5` · claimed `PARTIAL` · build `pass` · toolchain `leanprover/lean4:v4.37.0-rc1 / mathlib 31ce06eaadf4a200c0e1407c5f10953cf606b8f8`
Axioms reported by the worker: `Classical.choice, Quot.sound, propext` · payload sha256 `2cb9f9ec94fa16d38f074a677bfec9dd5ce7c560d7940458bc693458ef2bedfc` · theorems `RectangleFreeGrid5.exists_rectangleFree_11x36, RectangleFreeGrid5.exists_rectangleFree_11x37, RectangleFreeGrid5.exists_rectangleFree_11x38, RectangleFreeGrid5.exists_rectangleFree_12x36`

## A. What the worker checked (`checked_statement`, verbatim from `GET /submissions/634dec1b-f094-4a0b-81e8-7ea705af82d5`)

Each block gives the readable form, the raw `pp.all` form, its sha256, and the constants with the module each comes from.
Constants marked `@OpenProblems.Sub.<tag>.*` are the submission's own modules.

```text
RectangleFreeGrid5.exists_rectangleFree_11x36 : Exists fun c => RectangleFreeGrid5.RectangleFree c
  raw: @Exists.{1} (Fin (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 36) (instOfNatNat (nat_lit 36))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) fun (c : Fin (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 36) (instOfNatNat (nat_lit 36))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) => @RectangleFreeGrid5.RectangleFree (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) (@OfNat.ofNat.{0} Nat (nat_lit 36) (instOfNatNat (nat_lit 36))) (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5))) c
  raw_sha256: 2e36da9276af6d2ec19b786aba2a17d4b0644d16ef2b0060a55b86aa51895818
  expr_hash32: dde68563 (hint only)
  consts: Exists@Init.Core, Fin@Init.Prelude, OfNat.ofNat@Init.Prelude, Nat@Init.Prelude, instOfNatNat@Init.Prelude, RectangleFreeGrid5.RectangleFree@OpenProblems.Sub.S634dec1bf094.RectangleFree
RectangleFreeGrid5.exists_rectangleFree_11x37 : Exists fun c => RectangleFreeGrid5.RectangleFree c
  raw: @Exists.{1} (Fin (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 37) (instOfNatNat (nat_lit 37))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) fun (c : Fin (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 37) (instOfNatNat (nat_lit 37))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) => @RectangleFreeGrid5.RectangleFree (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) (@OfNat.ofNat.{0} Nat (nat_lit 37) (instOfNatNat (nat_lit 37))) (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5))) c
  raw_sha256: 00eca305b8aa0b41511bab10d41d7d61056c5f9d55e731d808e68710f20c36e1
  expr_hash32: fa7acb25 (hint only)
  consts: Exists@Init.Core, Fin@Init.Prelude, OfNat.ofNat@Init.Prelude, Nat@Init.Prelude, instOfNatNat@Init.Prelude, RectangleFreeGrid5.RectangleFree@OpenProblems.Sub.S634dec1bf094.RectangleFree
RectangleFreeGrid5.exists_rectangleFree_11x38 : Exists fun c => RectangleFreeGrid5.RectangleFree c
  raw: @Exists.{1} (Fin (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 38) (instOfNatNat (nat_lit 38))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) fun (c : Fin (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 38) (instOfNatNat (nat_lit 38))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) => @RectangleFreeGrid5.RectangleFree (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) (@OfNat.ofNat.{0} Nat (nat_lit 38) (instOfNatNat (nat_lit 38))) (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5))) c
  raw_sha256: 2b9d4aca38fc424d6e056a0207ffd6169382bb314545724664209202c7ebb446
  expr_hash32: 42772bfe (hint only)
  consts: Exists@Init.Core, Fin@Init.Prelude, OfNat.ofNat@Init.Prelude, Nat@Init.Prelude, instOfNatNat@Init.Prelude, RectangleFreeGrid5.RectangleFree@OpenProblems.Sub.S634dec1bf094.RectangleFree
RectangleFreeGrid5.exists_rectangleFree_12x36 : Exists fun c => RectangleFreeGrid5.RectangleFree c
  raw: @Exists.{1} (Fin (@OfNat.ofNat.{0} Nat (nat_lit 12) (instOfNatNat (nat_lit 12))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 36) (instOfNatNat (nat_lit 36))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) fun (c : Fin (@OfNat.ofNat.{0} Nat (nat_lit 12) (instOfNatNat (nat_lit 12))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 36) (instOfNatNat (nat_lit 36))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) => @RectangleFreeGrid5.RectangleFree (@OfNat.ofNat.{0} Nat (nat_lit 12) (instOfNatNat (nat_lit 12))) (@OfNat.ofNat.{0} Nat (nat_lit 36) (instOfNatNat (nat_lit 36))) (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5))) c
  raw_sha256: 73f7cfe8c418540c1808c0197ed8e1ddbc2bef0dcfcad1268293dd02139db4da
  expr_hash32: 38289609 (hint only)
  consts: Exists@Init.Core, Fin@Init.Prelude, OfNat.ofNat@Init.Prelude, Nat@Init.Prelude, instOfNatNat@Init.Prelude, RectangleFreeGrid5.RectangleFree@OpenProblems.Sub.S634dec1bf094.RectangleFree
local definitions from the submission's modules (pp.all; used by the statements above, one level deep):
  local definition RectangleFreeGrid5.RectangleFree : {n m k : Nat} → (c : Fin n → Fin m → Fin k) → Prop := fun {n m k : Nat} (c : Fin n → Fin m → Fin k) => ∀ (i i' : Fin n), @LT.lt.{0} (Fin n) (@instLTFin n) i i' → ∀ (j j' : Fin m), @LT.lt.{0} (Fin m) (@instLTFin m) j j' → Not (And (@Eq.{1} (Fin k) (c i j) (c i j')) (And (@Eq.{1} (Fin k) (c i j) (c i' j)) (@Eq.{1} (Fin k) (c i j) (c i' j'))))
```



## B. The source statement (`problems/rectangle-free-grid-5-coloring/statement.md`, verbatim)

# rectangle-free-grid-5-coloring

**Slug:** `rectangle-free-grid-5-coloring`  
**Source:** 'Grid k-coloring without monochromatic rectangles', cstheory.SE Q791, 2010-08-31, score 38. https://cstheory.stackexchange.com/q/791 ; S. Fenner, W. Gasarch, C. Glover, S. Purewal, 'Rectangle Free Coloring of Grids', arXiv:1005.3750 (v2 2012), Sec. 9.  
**Source type:** TCS SE question 791 (open-problem tag)

## Exact statement (verbatim from source, as recorded by scout)

Consider a $k$-coloring of the $n$-by-$m$ grid graph. A monochromatic rectangle exists whenever four cells with the same color are arranged as the corners of some rectangle. [...]

[Original question: 4-colorability of the 17x17 grid — since solved.] Update: The obstruction set (i.e. the NxM "barrier" between colorable and uncolorable grid sizes) for all monochromatic-rectangle-free 4-colorings is now known.

Anyone feel up to trying 5-colorings? ;)

[Formal version, Fenner–Gasarch–Glover–Purewal, Open Question 5:] Find OBS5 and beyond! (OBS_c is the set of all grids G_{n,m} such that G_{n,m} is not c-colorable but all grids properly contained in G_{n,m} are c-colorable.)

## Notability evidence
Gasarch's $289 bounty for 17x17 (solved by Steinbach–Posthoff 2012, widely publicized); OBS_4 determined; OBS_5 stated open.

## Known partial results (per scout)
OBS_2, OBS_3, OBS_4 known (17x17 4-colorable: Steinbach–Posthoff 2012). For 5 colors, 25x30 is 5-colorable while e.g. 26x26 status was open (per Gasarch et al.).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
OBS_5 open as of arXiv v2 (2012) and later Gasarch writings; no complete determination found.

## Tractability notes (per scout)
Pure finite SAT/CSP instances; non-colorability proved via maximum rectangle-free set sizes (Zarankiewicz numbers z(n,m;2,2)) when counting suffices, otherwise SAT with symmetry breaking (as Steinbach–Posthoff did for 17x17 c=4). Individual open grid sizes (e.g. 26x26, 22x30-type boundary cases) are concrete targets; full OBS_5 may be large but each case is decidable.

## Scores (orchestrator, initial)
N = 3, T = 0.3

## C. Ledger record (`scripts/ledger.py show rectangle-free-grid-5-coloring`, verbatim)

```json
{
 "slug": "rectangle-free-grid-5-coloring",
 "status": "PARTIAL",
 "N": 3,
 "T": 0.3,
 "title": "rectangle-free-grid-5-coloring",
 "source_short": "TCS SE question 791 (open-problem tag)",
 "discovery_file": "mo_tcs",
 "scout_record": {
  "slug": "rectangle-free-grid-5-coloring",
  "statement": "Consider a $k$-coloring of the $n$-by-$m$ grid graph. A monochromatic rectangle exists whenever four cells with the same color are arranged as the corners of some rectangle. [...]\n\n[Original question: 4-colorability of the 17x17 grid — since solved.] Update: The obstruction set (i.e. the NxM \"barrier\" between colorable and uncolorable grid sizes) for all monochromatic-rectangle-free 4-colorings is now known.\n\nAnyone feel up to trying 5-colorings? ;)\n\n[Formal version, Fenner–Gasarch–Glover–Purewal, Open Question 5:] Find OBS5 and beyond! (OBS_c is the set of all grids G_{n,m} such that G_{n,m} is not c-colorable but all grids properly contained in G_{n,m} are c-colorable.)",
  "source": "'Grid k-coloring without monochromatic rectangles', cstheory.SE Q791, 2010-08-31, score 38. https://cstheory.stackexchange.com/q/791 ; S. Fenner, W. Gasarch, C. Glover, S. Purewal, 'Rectangle Free Coloring of Grids', arXiv:1005.3750 (v2 2012), Sec. 9.",
  "source_type": "TCS SE question 791 (open-problem tag)",
  "notability_evidence": "Gasarch's $289 bounty for 17x17 (solved by Steinbach–Posthoff 2012, widely publicized); OBS_4 determined; OBS_5 stated open.",
  "N_estimate": 3,
  "partial_results": "OBS_2, OBS_3, OBS_4 known (17x17 4-colorable: Steinbach–Posthoff 2012). For 5 colors, 25x30 is 5-colorable while e.g. 26x26 status was open (per Gasarch et al.).",
  "last_known_status": "OBS_5 open as of arXiv v2 (2012) and later Gasarch writings; no complete determination found.",
  "tractability_notes": "Pure finite SAT/CSP instances; non-colorability proved via maximum rectangle-free set sizes (Zarankiewicz numbers z(n,m;2,2)) when counting suffices, otherwise SAT with symmetry breaking (as Steinbach–Posthoff did for 17x17 c=4). Individual open grid sizes (e.g. 26x26, 22x30-type boundary cases) are concrete targets; full OBS_5 may be large but each case is decidable.",
  "T_estimate": 0.3
 },
 "t": "2026-11-27T19:08:05+00:00",
 "history": [
  {
   "t": "2026-11-27T14:58:09+00:00",
   "note": "discovered by scout"
  },
  {
   "t": "2026-11-27T15:01:06+00:00",
   "note": "lit-check batch 2 dispatched"
  },
  {
   "t": "2026-11-27T15:14:24+00:00",
   "note": "lit-check done. Target: settle any open cell (thin ones 11x36, 12x36, 16x31 by SAT/design constructions; 26x26 is the hard named case). Computer agent dispatched."
  },
  {
   "t": "2026-11-27T18:02:18+00:00",
   "note": "Computer agent settled 4/20 open cells (YES direction). Orchestrator re-verified grids. Dispatching: novelty lit-check, Lean formalization (decide), fidelity+counting verifier."
  },
  {
   "t": "2026-11-27T18:09:04+00:00",
   "note": "Verifier: CORRECT on all claims (grids re-checked 3 ways; FGGP definitions match; 12x37 and 13x36 exclusion = exact DP optimum 88/93 per colour, confirmed by column-pair counting; Z_12 construction regenerates grid). Gap closed: 13x35 certificate was missing, verifier built one from KTS(15) (grid_13x35.txt, grid_15x35.txt archived in compute/solutions). Awaiting novelty check + Lean."
  },
  {
   "t": "2026-11-27T18:09:39+00:00",
   "note": "Promoted to PARTIAL. Novelty check: no 11-/12-row 5-colourings in FGGP, Zelenskiy et al. (their block construction provably caps at width 35 for 11-12 rows), Steinbach-Posthoff (4 colours only), Gasarch sources."
  },
  {
   "t": "2026-11-27T19:03:35+00:00",
   "note": "Lean done: RectangleFree def = no i<i, j<j with four equal corners (+ proved equivalent to unordered form); rectFreeCheck soundness lemma; 10 theorems. Counting corollaries (12x37, 13x36 impossible) not formalized."
  },
  {
   "t": "2026-11-27T19:08:05+00:00",
   "note": "6.4 complete for the colourability part. Full 6.1-6.4 passed for the four cells; OBS_5 membership of G_{12,37}, G_{13,36} verified informally (counting + 13x35 certificate)."
  }
 ],
 "lit_verdict": "OPEN (med). OBS_5 undetermined. 2026 Zelenskiy et al. settle 6-10 rows. 20 open cells: 11x36-39, 12x36, 16x31-33, 17x31-32, 18-20x31, 26x26-29, 27x27-29. Squares: 26 <= b5(2) <= 28",
 "claimed_result": "Four previously open grid sizes are rectangle-free 5-colourable: 11x36, 11x37, 11x38, 12x36 (explicit colourings, 3 independent checkers incl. orchestrator). Corollaries: 12 rows -> max width exactly 36; new OBS_5 members G_{12,37}, G_{13,36}",
 "result_summary": "Four previously open grid sizes (11x36, 11x37, 11x38, 12x36) admit rectangle-free 5-colourings (explicit certificates); hence the max 5-colourable width for 12 rows is exactly 36, and G_{12,37}, G_{13,36} (and transposes) are new members of OBS_5. Remaining open cells: 11x39, 16-20x31, 16x32-33, 17x32, 26x26-29, 27x27-29.",
 "verification_level": "FORMAL (certificates): Lean 4 + Mathlib kernel-checked colourability of 11x36, 11x37, 11x38, 12x36 (decide +kernel, 0 sorry, axioms propext/Classical.choice/Quot.sound); Lean statement fidelity confirmed FAITHFUL by separate verifier; 6.1 fidelity CORRECT; 6.2 novelty NEW (med-high); 6.3 three independent checkers; OBS_5 corollaries rest on exact counting (verified, not formalized)"
}
```

## Suggested verdict (DRAFT): `partial`

Each of the four checked statements says: there exists a colouring c : Fin n → Fin m → Fin 5 with `RectangleFree c`, for (n, m) = (11, 36), (11, 37), (11, 38), (12, 36). The unfolded `RectangleFree` says there are no rows i < i' and columns j < j' with c i j = c i j' = c i' j = c i' j', which is exactly "no monochromatic rectangle" in the source (four cells of the same colour at the corners of a rectangle with sides parallel to the grid). The statements are faithful to what they claim: 5-colourability of four specific grids. They are special cases of the source question, Fenner-Gasarch-Glover-Purewal Open Question 5 ("Find OBS_5"), not the question itself: they settle four previously open cells of the 5-colour table, and the OBS_5 corollaries in the ledger (G_{12,37}, G_{13,36} are OBS_5 members) rest on counting arguments that are verified informally but not part of this submission. Hence partial, matching the claimed PARTIAL status. Axioms are the standard three (the certificates are checked by `decide`, no `Lean.ofReduceBool`).

## Command the maintainer would run (not run by the drafting agent)

```bash
.venv/bin/python scripts/ledger.py review 634dec1b-f094-4a0b-81e8-7ea705af82d5 --fidelity partial --report /home/trbf/.claude/jobs/af042333/tmp/reviews/rectangle-free-grid-5-coloring/fidelity.md
```

