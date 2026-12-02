# Verification report: kourovka-21-27-derangement-products (verifier run 2, 2026-12-02)

Claim checked: `compute/report.md` (G = Δ(G)² for every transitive action of a list of simple groups), as amended by
`novelty_check.md`. I wrote my own code from scratch for this run (`verification_compute2/`). It uses no project code, and the
witness tests use no character tables. `verification_compute/` (the previous verifier, who died) was read; only its
`cm_orders.g` (CM 1.1 output) and `o8m3_missing.out` were reused, and only as reference data.

## Statement fidelity: PARTIAL (finite verification for a list of groups; the question itself stays OPEN)

- Kourovka 21.27 (verbatim in statement.md, checked against lit_check.md, which quotes the v50 source). It asks: "Let G be a
  finite simple transitive permutation group. Is it true that every element in G is the product of two derangements?"
  This is a universal statement, and LST's size bound is ineffective. A finite list of verified groups therefore proves
  nothing beyond those groups. The correct status is **PARTIAL**: new verified cases of the BF/LST conjecture.
- The literal reading includes abelian simple groups. **G = C_2 acting on 2 points is a literal counterexample**: its only
  derangement t satisfies t·t = 1, so t ∉ Δ². C_p with p ≥ 3 is fine. lit_check.md says C_p is "trivially true", which is
  wrong for p = 2. Kourovka, LST and BF clearly mean non-abelian simple groups. This is MINOR. It must **not** be claimed as
  a solution, but a write-up should say "non-abelian simple".
- "Every transitive action" correctly means every core-free H. Since G is simple, every proper H is core-free, and the
  action is faithful.

## (a) Reduction to maximal stabilisers: CORRECT

Let H ≤ K < G. Suppose x fixes a point gH of G/H, i.e. x ∈ gHg⁻¹. Then x ∈ gKg⁻¹, so x fixes gK. By the contrapositive,
every derangement on G/K is a derangement on G/H: Δ_K ⊆ Δ_H. Hence Δ_K² ⊆ Δ_H², and G = Δ_K² implies G = Δ_H². Every
proper H lies in some maximal K, so checking maximal K suffices.

The scout note ("need all H") is wrong, and lit_check/novelty_check are right. I also checked this empirically. For A5,
L3(2), L2(8), A6, L2(11), L2(13) and M11, I compared the sets of G-classes meeting H and K over all pairs of
subgroup-class representatives with H ≤ some conjugate of K: containment held every time ("monotone=true" in
small_all.g). Aut-invariance also holds. If H' = α(H) with α ∈ Aut(G), then Δ_{H'} = α(Δ_H). So the verdict for H is the
verdict for every Aut-image of H.

## (b) Class-structure-constant formula: CORRECT

Δ is a union of conjugacy classes, because the number of fixed points is a class function (π = 1_H^G, and a class is a
derangement class iff π = 0 on it). Frobenius' formula counts pairs x ∈ C, y ∈ D with xy = g (g fixed):
#{(x,y)} = |C||D|/|G| · Σ_χ χ(C)χ(D) conj(χ(g))/χ(1). Summing over C, D ⊆ Δ gives
N(g) = |G|⁻¹ Σ_χ S_χ² conj(χ(g))/χ(1), with S_χ = Σ_{C⊆Δ} |C| χ(C). Then G = Δ² iff N(g) > 0 for every class.

This matches derange.g, core.g and AnalysePi, and uses conj via GaloisCyc(·, −1). I checked it numerically against GAP's
independent `ClassMultiplicationCoefficient` summed over D×D (cmc.g). The two agree exactly on 9 actions, including
2F4(2)' on 2².[2⁸]:S3. That action has min N(g)/(|Δ|²/|G|) = 0.7826, which matches the report's "worst ratio ≥ 0.78". The
conservative branch in classical.g is also valid: it tests D0 ⊆ Δ, and D0² = G implies Δ² = G.

## (c) Own recomputation (verification_compute2/)

Method. Maximal subgroups come from GAP's `MaximalSubgroupClassReps` or from ClassicalMaximals **1.2**; ctbllib Maxes are
not used. For each G-class j, I decide whether it meets H by exact class identification. I then search for random
witnesses x with x ∈ Δ and x⁻¹g ∈ Δ, one search for every class representative g. A witness is a proof that g ∈ Δ². A
failure to find one would not be a disproof, but every search succeeded.

**Exhaustive brute force, all transitive actions (every subgroup class, not just maximal ones)** (small_all.g, ≤ 7920
elements). In every case, all classes lie in Δ²:

| G | actions | failures | min δ |
|---|---|---|---|
| A5 | 8 | 0 | 1/3 |
| L3(2) | 14 | 0 | 2/7 |
| L2(8) | 11 | 0 | 3/7 |
| A6 | 21 | 0 | 13/36 |
| L2(11) | 15 | 0 | 23/66 |
| L2(13) | 15 | 0 | 3/7 |
| M11 | 38 | 0 | 23/66 |

**All maximal actions, witness method** (mid.g, l44.g, o8m3.g). In every row below, every class has a witness. Every δ
equals the δ in compute/tables_* exactly.

| G (number of maximal classes) | indices | δ, single-class form |
|---|---|---|
| U4(2) (5) | 27, 36, 40, 40, 45 | δ = 40/81, 643/1296, 31/80, 67/160, 19/45 |
| 2F4(2)' (8) | 1600 ×2, 1755, 2304, 2925, 12480 ×2, 14976 | δ = 89/325 at index 2925, which is BF's extremal value |
| L4(3) (8) | 40 ×2, 117 ×2, 130, 2106, 8424, 10530 | P1: δ = 101/320 |
| L5(2) (5) | 31 ×2, 155 ×2, 64512 | P1: δ = 188/651 |
| L4(4) (8, from CM 1.2) | 85 ×2, 357, 1008, 24192, 38080, 45696, 48960 | P1: δ = 139/425 |
| **O8-(3) (all 10 CM 1.2 classes)** | 1066, 1107 ×2, 22960, 29848, 209223, 8159697 ×2, 19105632, 24479091 | min δ = 2507934037/5035698720 ≈ 0.4980 (both O7(3)-type classes) |

For O8-(3), the same-order pairs (indices 1107 and 8159697) are not conjugate: their orbit invariants differ in my
3-orbit permutation representation of degree 1066+1107+1107.

**P1 / P_{n−1} actions of L_n(q)** (l44.g, lnp1.g): every class has a witness for L4(5), L6(2) and L7(2), with δ = 625/1872,
5731/19845 and 358142/1240155. See the addendum for L5(3), L4(9) and L8(2).

## (d) Strong form G = {1} ∪ C² for a single derangement class C (BF Remark 3.17 cases)

I verified this by witnesses: for each non-identity class g, I found x ∈ C with x⁻¹g ∈ C, using exact class membership.
- L4(3) P1: C = class of order-20 elements, |C| = 303264.
- L5(2) P1: C = order 21, |C| = 476160.
- L4(4) P1: order 15. L4(5) P1: order 12.
- L6(2) P1: order 15. L7(2) P1: order 93.

For the other maximal actions of U4(2), 2F4(2)', L4(3), L5(2) and L4(4), a single class also works; they are listed in mid.out
and l44.out.

## (e) ClassicalMaximals 1.1 vs 1.2; S10(2); odd-q groups

- **S10(2), "10/12": the defect is NOT real. It is a bookkeeping artefact.**
  - `summarize.py` (parse_classical) adds `nmaxes` across runs. c7_part1 had nmaxes=10 and ran M1–M8; c7b re-ran only
    L{[9,10]} with nmaxes=2. That gives 10 + 2 = 12 as denominator, against 10 subgroups done.
  - CM 1.1 and CM 1.2 both return exactly 10 classes for Sp(10,2), with identical orders:
    - P1–P5;
    - Sp2×Sp8 and Sp4×Sp6;
    - Sp2(32).5;
    - O10±(2).
  - All 10 have VERDICT=true. M9 and M10 used the (valid) conservative test.
  - This agrees with the Kleidman–Liebeck/BHR pattern for q = 2. The C2 subgroups Sp2(2)≀S5 and GL5(2).2, and the C3
    subgroup GU5(2).2, lie in O10±(2), so they are not maximal. I did not check this against a printed table.
  - Conclusion: S10(2) is complete, assuming CM 1.2 is complete. novelty_check.md's "two maximal classes missing" is wrong.
- **The same artefact affects O8-(3) "11/11", O10-(2) "13/13" and O12-(2) "18/18". These counts are meaningless.** I
  compared the CM 1.1 and CM 1.2 orders for all 30 phase-3 groups (cm_orders_v12.out against
  ../verification_compute/cm_orders_v11.out). Only four groups differ: O8-(2), O8-(3), O10-(2) and O12-(2).
  - **O8-(3)**: the 1.1 run plus minusfix covered only **8 of the 10** true classes.
    - It contained two duplicate pairs: O7(3)-type at index 1107, and the order-1244160 class.
    - It also contained one non-maximal subgroup: order 26127360, type O2+(3)⊥O6−(3), which 1.2 drops.
    - The two classes that were missing are verified above under CM 1.2 (all 10 classes TRUE). The earlier verifier's
      ctbllib and direct checks agree.
  - O10-(2) and O12-(2): the 1.1+minusfix runs contain every CM 1.2 class, plus non-maximal O2+⊥O_{n−2}− extras and
    duplicates. Coverage is complete.
  - O8-(2) is also cross-checked against ctbllib in phase 1.
- The odd-q groups S4(7), S4(9), U4(5), L4(5), L4(9), L5(3), U5(3), S6(5), O7(5), O9(3) and S8(3) have identical order
  multisets in 1.1 and 1.2. The previous verifier's 1.1 conjugacy audit found no duplicates in them, so their 1.1 lists are
  the 1.2 lists. I did not rerun their full pipelines; O8-(3) was rerun in full.
- The bug wording in report.md must change. The bug was independently hit, but it had **already been fixed upstream in
  ClassicalMaximals 1.2** (PR #181; the duplicate/missing split classes are #187/#197), released 2026-11-27. The minusfix
  workaround fixed only the #181 half. The duplicate-class half went unnoticed in the phase-3 tables.

## Issues found
1. Statement level: this is a finite verification, so the status is PARTIAL, not a solution. The literal statement
   includes C_2, which is a degenerate counterexample; it should not be claimed, and a write-up should say
   "non-abelian". MINOR.
2. compute/tables_phase3_groups.md: the "#max classes done/total" column is computed wrongly (summarize.py sums nmaxes
   over re-runs). For S10(2) it reports a fake gap (10/12, really 10/10). For O8-(3) it hides a real one (reported 11/11;
   really 8/10 distinct maximal classes plus 1 non-maximal under CM 1.1). The O8-(3) gap is now closed by this run.
   GAP (bookkeeping), now resolved.
3. Phase 1: when ctbllib Maxes repeats a name, GetFusionMap returns one fusion, so one class is computed twice and the
   other not at all:
   - U4(3): A6.2_3, A7, L3(4) and U4(3)M12;
   - L4(3): 3^3:L3(3);
   - L5(2): 2^4:a8 and 2^6:(L3(2)×S3);
   - S6(3): L2(13);
   - L6(2): 2^5:L5(2) and P2L62.
   This is harmless: the twins are Aut-images and all five groups are redone in phase 3. Also, L7(2) Maxes is "up to
   Aut" (P1, P2, P3, 127:7). MINOR.
4. O8+(3) is not verified for every action. Phase 3 covered 27 of 50, with conservative δ. Drop it from the list, as
   novelty_check says. MINOR.
5. "Every transitive action" for the phase-3 groups depends on CM 1.2's maximal-subgroup lists being complete. The
   package claims completeness for dim ≤ 12 and cross-checks against BHR13 and Magma. This is an external trust
   assumption, stated here. MINOR.

No mathematical error was found. Every recomputed δ, verdict and single-class claim matches.

## Corrected claim (what may be recorded)

For each group below, I verified G = Δ(G)² for every transitive action, by checking all maximal point stabilisers;
Δ_K ⊆ Δ_H for H ≤ K. For the classical groups, this relies on ClassicalMaximals 1.2 being complete.

- **Groups:**
  - U4(2), S4(4), S6(2), U4(3), G2(3), S4(5), L4(3), L5(2), U5(2), 2F4(2)';
  - O8±(2), 3D4(2), G2(4), O7(3), S6(3), G2(5), U6(2), L6(2), S8(2), L7(2), F4(2);
  - S4(7), S4(8), S4(9), U4(4), U4(5), L4(4), L4(5), L4(9), L5(3), U5(3), U5(4);
  - S6(4), S6(5), O7(5), O8-(3), O9(3), O10±(2), O12-(2), U7(2), L8(2), S10(2), S8(3).
- **Excluded:** O8+(3) and O12+(2). They are partial.
- **New and substantive:**
  - BF Remark 3.17 open cases: L_n(q), H ≤ P1 or P_{n−1}, for (n,q) = (4,3), (4,4), (4,5), (4,9), (5,2), (5,3), (6,2),
    (7,2), (8,2). These satisfy the strong form G = {1} ∪ C² with one derangement class C. I re-verified this myself for
    (4,3), (4,4), (4,5), (5,2), (6,2) and (7,2).
  - The insoluble-H, δ ≤ 1/2 actions of U/S/O/exceptional groups.
  - Other actions are covered by BF (Lemma 3.22, soluble H, Theorem E).
- **ClassicalMaximals:** the bug was independently hit and had already been fixed upstream in v1.2 (PR #181; also #187/#197).
- **Status: PARTIAL** (computational; needs §6.4 handling: certificate or independent reimplementation exists for the
  re-verified sample only).

## Verdict: CORRECT as a PARTIAL computational result, after the corrections above. It is not a solution of 21.27.

## Confidence
High for the groups I recomputed myself, by character-free witnesses with exact class identification, giving 0
failures:
- A5, L3(2), L2(8), A6, L2(11), L2(13), M11;
- U4(2), 2F4(2)', L4(3), L5(2), L4(4), O8-(3);
- P1 of L4(5), L6(2), L7(2).

Medium-high for the rest. For those, the evidence is the project's three pipelines, whose δ values match mine exactly
wherever the samples overlap, together with the external completeness of CM 1.2.
