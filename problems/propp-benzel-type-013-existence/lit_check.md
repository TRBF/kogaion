# Lit check: Propp Problem 4 (existence of type-013 benzel tilings when CL invariant <= 0)
Date: 2026-11-27

VERDICT: SOLVED (unrefereed preprint, Lean-formalized; construction independently re-verified by computer here)

## CITATION(S)
- A. C. Li, "An Explicit Collar Recursion for Type-013 Benzel Tilings", Zenodo 10.5281/zenodo.22834418 (v1.0.2, 2026-09-18). Earlier versions: 22306023 (v1.0.0) and 22306246 (v1.0.1), both 2026-09-04. Concept DOI 10.5281/zenodo.22306022. Also on SSRN, 10.2139/ssrn.7410520.
  - Lean 4 code: github.com/crabsatellite/benzel-problem4. Archived as Zenodo software 10.5281/zenodo.22306077 (concept 10.5281/zenodo.22306076).
  - Theorem 2.1: every valid (a,b)-benzel with nonpositive Conway–Lagarias invariant has a type-013 tiling. Corollary 5.2 adds a tiling whose L = -I left stones lie on an explicit straight "spine".
  - The paper's AI declaration says it was produced with the author's "Proof Engine" pipeline using OpenAI Codex. The author is an independent researcher.
- Prior partial results that the proof relies on (all refereed):
  - Kim–Propp, "A pentagonal number theorem for tribone tilings", EJC 30(3) (2023) P3.26, arXiv:2206.04223. Theorem 3: a bone-only tiling exists iff (a,b) are paired pentagonal numbers k(3k±1)/2. This is exactly the case I = 0. Bone-only tilings are type-013 tilings, so Problem 4 already held whenever I = 0.
  - Defant–Li–Propp–Young, arXiv:2209.05717 (Combin. Theory 2023), Thm 1.2. Tilings by left stones plus two bone orientations exist iff (a,b) = (3n,3n) or (3n+1,3n+2), up to swapping a and b. Type 012 is a subset of type 013, so this already settled Problem 4 for d = a-b in {0, ±1}. DLPY do not state this consequence for Problem 4.
  - Defant–Foster–Li–Propp–Young, arXiv:2403.07663 (SIAM J. Discrete Math. 2025). Contains nothing on type 013. It treats types 102/112/1-1-2 via compression.
  - What these leave: before Li, Problem 4 was open exactly for |d| >= 2 and L = -I >= 1.

## What exactly Li proves
- **Normal form.** I <= 0 forces a+b ≡ 0 (mod 3). Then a = (3d²+d)/2 + 3L and b = (3d²-d)/2 + 3L, with d = a-b and L = -I >= 0.
- **Necessity.** A type-013 tiling has no right stones, so I = -(#left stones) <= 0. This direction is immediate from Conway–Lagarias, and Propp already notes it.
- **Sufficiency (the open direction).** Induction on L.
  - "Collar" lemma: for R,T >= 0 with 2R+T >= 2 and R+2T >= 2, B(2R+T+3, R+2T+3) splits into four pieces:
    - B(a-3, b-3) translated by (1,-2);
    - one left stone;
    - R horizontal bones and T diagonal bones in two boundary chains;
    - 2M-3 vertical bones, one per column.
  - Base cases: L = 0 comes from Kim–Propp (also re-proved inside the Lean development). B(3,3), B(4,5) and B(5,4) are given as explicit tilings.
- **Scope.** The proof covers all (a,b), with both directions settled. Nothing about existence remains.

## Verification I did
1. **Region and tile conventions match Propp.**
   - Li's B(a,b), {A <= j-i, k-j, i-k <= B} with k = 1-i-j, A = 1-a, B = b-1, is word for word Propp's barycentric definition (arXiv source arxiv-revised.tex, around line 160).
   - Li's invariant formulas equal Propp's divided by 3, since Propp counts area and Li counts stones.
   - Li's validity range 2 <= a <= 2b, 2 <= b <= 2a contains Propp's table range.
   - Li's left stone is not a translate of B(2,2), which Propp says is the right stone, so S really is the left stone.
   - Brute-force T_013 with Li's tile set reproduces Propp's table: (3,3)=3, (4,5)=9, (5,7)=2, (6,6)=144, and (3,4)=(4,4)=(5,5)=0.
2. **Collar lemma checked by exhaustive set computation.** Disjointness, containment, and exact cover of B(a,b) minus the translated inner benzel all hold for every allowed R,T in 0..20, with 0 failures. Script: /tmp/b4/chk/collar.py.
3. **Base tilings.** B(3,3), B(4,5) and B(5,4) are valid.
   - The pdftotext rendering of the paper misaligns the superscripts in (32). The Lean file FiniteCarrier.lean shows the last tile of B(5,4) is H^(1) at (2,-2), and with that it is correct.
4. **Normal form.** Checked for every valid (a,b) with a,b < 200 and I <= 0 (1010 cases).
5. **End-to-end.**
   - I computed bone-only base tilings by exact search for (7,5), (5,7), (15,12) and (12,15).
   - I then built the full recursive tiling for every valid (a,b) with a,b < 46, |d| <= 3 and I <= 0 (91 benzels). Each one is an exact type-013 cover. Script: /tmp/b4/chk/e2e.py.
6. **Lean source** (GitHub clone, 5661 lines, toolchain v4.16.0 + Mathlib).
   - `grep sorry|admit|^axiom|native_decide|implemented_by|extern` finds nothing.
   - The main theorem is `publication_problem4 : ∀ a b : ℤ, ValidBenzel a b → NonpositiveInvariant a b → HasType013Tiling a b`.
     - `ValidBenzel` is 2<=a<=2b ∧ 2<=b<=2a.
     - `NonpositiveInvariant` is the three-residue numerator <= 0, which matches Propp's formula.
     - `HasType013Tiling` is ∃ Finset Placement with `IsTiling (inBenzel a b)`, meaning every region cell is covered by exactly one placement and all placement cells lie in the region.
     - `TileKind` has only the constructors leftStone, bone0, bone1, bone2, so right stones are excluded by type.
     - `inBenzel` uses the same d0, d1, d2 coordinates as above.
   - I judge the statement faithful.
   - **NOT DONE:** compiling the Lean project. A `lake exe cache get && lake build` run was refused by the sandbox permission classifier, so the "kernel-checked, trust=0" claim is the author's (KERNEL_STATUS.md) and not independently replayed. Given checks 2–5, this matters little.

## Status acknowledgements
- Propp's status page (faculty.uml.edu/jpropp/benzels.html, Last-Modified 2025-08-06) still lists "Problem 4: Open". It predates Li's preprint, so there is no acknowledgement either way.
- No refereed publication. No arXiv version (the arXiv API search "benzel" finds only 2206.06472, 2209.05717 and 2403.07663).
- Ferudun (Zenodo 10.5281/zenodo.23483633, 2026-10-19, on Problem 7) credits Li's 2026 preprints for Problem 6 only and does not mention Problem 4.

## WHAT REMAINS OPEN
- Existence: nothing.
- Enumeration of T_013(a,b) is open (Li §7). So is the structure of the full tiling space beyond the collar injection.
- Related open problem: Problem 7 (type-103 existence when I >= 0) remains open apart from partial results.

## BEST KNOWN BOUNDS / PARTIAL RESULTS
- Full solution, as above.
- Pre-2026: I = 0 (Kim–Propp) and d ∈ {0, ±1} (DLPY, via type 012).

## QUERIES RUN (all 2026-11-27)
1. Zenodo API: records/22834418, 22306022, 22306076, 22306077, 22834418/versions, 23483633.
2. curl faculty.uml.edu/jpropp/benzels.html, plus a HEAD request for Last-Modified.
3. arXiv e-print source for 2206.06472, 2209.05717, 2403.07663, 2406.18419, 2206.04223 (grep for 013, "Problem 4", "left stone", theorem statements).
4. arXiv API: all:benzel.
5. OpenAlex: filter cites:W4401356004 (the Propp PSPUM paper), and search "benzel tilings".
6. Semantic Scholar API: citations of arXiv:2206.06472.
7. git clone github.com/crabsatellite/benzel-problem4, then grep the Lean sources.
8. WebSearch "Propp Problem 4 type 013 benzel tilings left stones Conway-Lagarias invariant" and WebSearch "\"benzel\" tilings 2026 preprint": **NOT RUN**, because the session's web-search budget was exhausted (200/200). No Google Scholar or zbMATH access either. OpenAlex and Semantic Scholar were used for forward citations instead.

## SOURCES CHECKED
- zenodo.org/records/22834418: Li paper v1.0.2. Claims a complete resolution of Problem 4. I read it in full (11 pp).
- zenodo.org/records/22306077 / github.com/crabsatellite/benzel-problem4: Lean source with no sorry or axioms, and a faithful statement. Not compiled by me.
- faculty.uml.edu/jpropp/benzels.html: "Problem 4: Open", last modified 2025-08-06, which is stale.
- arXiv:2206.06472 (Propp): exact statement, region definition and T_013 table. All match.
- arXiv:2206.04223 (Kim–Propp): Thm 3, bone-only tilings iff paired pentagonal numbers. This gives the I = 0 case.
- arXiv:2209.05717 (DLPY): Thm 1.2 on type 012, which implies Problem 4 for |d| <= 1.
- arXiv:2403.07663 (DFLPY): no type-013 content.
- arXiv:2406.18419 (Byun–Ciucu–Lee): type 112 only. Nothing on 013.
- OpenAlex / Semantic Scholar citations of Propp: only Li's two preprint series and Ferudun's are 2026 benzel works. There are no competing claims or refutations.
- zenodo.org/records/23483633 (Ferudun): deals with Problem 7. It credits Li's work only for the (n,2n-3) row of Problem 6 and does not mention Problem 4.

## NOTES
- The proof is elementary: an explicit constructive collar with closed-form coordinates. It is easy to check, and I re-verified it mechanically. I see no gap.
- The only caveats are that it is unrefereed and not acknowledged by Propp.
- Recommend that the orchestrator mark this SOLVED and not spend effort on it.
