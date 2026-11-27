# Computation report — Kourovka 21.27 (saved by orchestrator from computer-agent hand-back; tables regenerable by make_report.sh)

**Result:** G = Δ(G)² (every element is a product of two derangements) for every transitive action of each group listed below (checked for all maximal point stabilisers; Δ_K ⊆ Δ_H for H ≤ K). ~1200 exact tests, 3 pipelines, 0 failures. No counterexample.

**Test:** N(g) = (1/|G|) Σ_χ S_χ² conj(χ(g))/χ(1), S_χ = Σ_{C⊆Δ} |C|χ(C); exact cyclotomic arithmetic; N(g) checked to be a non-negative integer; G = Δ² iff N(g) > 0 ∀g.

**Phase 1 (ctbllib Maxes + fusions, 83 groups):** rank ≥ 2: U4(2), S4(4), S6(2), U4(3), G2(3), S4(5), L4(3), L5(2), U5(2), 2F4(2)', O8+(2), O8-(2), 3D4(2), G2(4), O7(3), S6(3), G2(5), U6(2), L6(2), S8(2), O8+(3), L7(2) (up to Aut), F4(2); plus L3(q), U3(q) q ∈ {3,4,5,7,8,9,11}, Sz(8), Sz(32), 15 L2(q), A5–A13, 21 sporadics (reproduces BF).
**Phase 2 (AtlasRep / P1 permutation reps):** S4(7), U4(4), U4(5), O8-(3), O10±(2), U7(2); L4(4), L4(5), L5(3), L4(9), L8(2).
**Phase 3 (ClassicalMaximals 1.1 + fix, all maximal subgroups):** S4(7), S4(8), S4(9), U4(4), U4(5), L4(4), L4(5), L4(9), L5(3), U5(3), U5(4), S6(4), S6(5), O7(5), O8-(3), O9(3), O10+(2), O10-(2), O12-(2), U7(2), L8(2), S10(2), S8(3). Partial: O12+(2) (4/20 maxes).

**BF Remark 3.17 open cases settled:** L_n(q), H ≤ P1 or P_{n−1}: n=4, q ∈ {2,3,4,5,9}; n=5, q ∈ {2,3}; n=6,7,8, q=2. In each a single derangement class C gives G = {1} ∪ C². 74 of 237 phase-1 rank-≥2 pairs lie outside BF's general theorems (insoluble H, δ ≤ 1/2): all TRUE (tables_phase1_not_covered_by_BF.md).

**Validation:** brute force (separate code, no ctbllib) on 47 actions of A5, L3(2), A6, L2(11), M11, U3(3), L3(3), U4(2), A7 — exact match; phase1 vs phase3 (index, δ) multisets identical for 13 groups; AtlasRep/P1 vs phase3: all 21 permutation characters match; ctbllib fusion sources vs phase3: 24/24 (+1 expected non-max).

**Observations:** no near-misses (min N(g)/(|Δ|²/|G|) ≥ 0.78 in rank ≥ 2; worst 2F4(2)' on 2^2.[2^8]:S3, δ = 89/325 = BF extremal). BF Conjecture 7 (G = {1} ∪ CD for one pair of derangement classes) held everywhere checked except (L3(2), S4) = BF's exception.

**Bug found (report upstream):** ClassicalMaximals 1.1 gap/ClassicalMaximals.gi ~line 3433, epsilon = −1 branch of non-degenerate C1 subgroups: both Add calls pass epsilon_0 = 1; second should be −1 ⇒ O_i^-(q) ⊥ O_{n−i}^+(q) stabilisers never returned for Ω^-_n(q). Workaround minusfix.g; outputs for O8-(2), O10-(2) agree with ctbllib.

**Not covered:** G2(q) q ≥ 7, 3D4(q) q ≥ 3, 2F4(8), F4(3), E6(2), 2E6(2), larger; classical groups without library tables (L5(4), L6(3), S4(11)); U6(4); O12+(2) partial.

Files: derange.g, run1.sh, core.g, myccc.g, permrep.g, classical.g, run3.sh, minusfix.g, bruteforce_check.g, fusionsrc_check.g, solubility.g, summarize.py, newcases.py, compare*.py, make_report.sh; tables_*.md; out/.
