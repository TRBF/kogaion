# Computation report: Kourovka 20.37 (Hooshmand), 2-fold subset factorizations of small simple groups


> **Deleted artifacts (2026-12-02).** `results_g2.json`, `results_g5.json` and `results_g8.json` were over 5 MB and were removed from the repository (see `.gitignore`); the small certificates under `../verification_compute/V3_*` replace them as evidence. To regenerate them run, from this directory, `bash run_all.sh 2 5 8` (inputs `groups/g2.json`, `groups/g5.json`, `groups/g8.json` are still here; about an hour each with GAP 4.16 via `tools/gap.sh`).

## What was computed
- Definition: for |G| = ab we want A, B ⊆ G with |A| = a, |B| = b and AB = G. Since |A||B| = |G|, this is the same as every g having exactly one expression g = xy. By inversion, (a,b) is solvable iff (b,a) is, so only a ≤ √|G| was considered.
- Groups: all nonabelian simple groups of order 10001..200000, listed by `AllSmallNonabelianSimpleGroups` (`list_groups.out`). For each group, the BGV Prop. 1(ii) filter was applied using the orders of the maximal subgroups: a is covered if a or b divides the order of some maximal subgroup. All the maximal subgroups involved have nonabelian composition factors of order ≤ 10000, so they are in F by BGV.
- Remaining a after the filter (independently re-derived; this agrees with the lit-check list except where noted):
  - L2(29): {21,35,42,70,84,87,105}
  - L2(31): {40,48,62,80,120}
  - A8: none
  - **L3(4): {35,70,140}.** The lit check omitted L3(4) entirely.
  - L2(37): {57,148}
  - U4(2): none
  - Sz(8): {35,40,70,80,91,104,140,160}
  - L2(32): {12,24,44,48,88,93,96,176}
  - **L2(41): {28,35,56,70,105,120,123,140}.** The lit check also listed 24, but 24 divides the order of the maximal S4, so it is filtered out.
  - L2(43), L2(47), L2(49), U3(4), L2(53): as in the lit check
  - M12: {135,270,297}
  - Lists for L2(59) … L2(73) are in `list_groups.out`; J1 has 24 remaining a's.

## Method and files (all under compute/)
- `list_groups.g` → `list_groups.out`: maximal-subgroup orders and the filtered lists (GAP, 33 s).
- `export_group.g`, `export_all.sh` → `groups/g<i>.json`: permutation generators plus representatives of subgroup classes taken from the maximal subgroups. The index i is the position in `AllSmallNonabelianSimpleGroups([10001..200000])`.
- `export_m12_subs.g` → `groups/M12_full.json`: all 120 M12-conjugacy classes of subgroups of order dividing 2^6·3^3·5·11, with M12 class fusion.
- `factor.py`: the solver, using the BGV coprime double-coset method.
  - Choose H, K ≤ G with |H| dividing a, |K| dividing b and gcd(|H|,|K|) = 1, so every (H,K)-double coset has size |H||K|.
  - Pick a random X with |X| = a/|H|, then solve exactly for Y with |Y| = b/|K| such that the products x·y hit each double coset exactly once.
  - The exact cover is solved by a C dancing-links solver (`dlx/dlx.c`) or CaDiCaL via pysat.
  - Output is A = HX, B = YK. Both orientations are tried (the swapped one is then inverted).
  - Each solution is self-checked by counting the |A||B| distinct products.
- `verify.g`, `verify_all.sh` → `verify_logs/*.out`: **independent GAP verification**. It rebuilds G from the generators, checks IsSimple and the simple-group type, checks A, B ⊆ G and their sizes, and checks that Size(Set(A*B)) = |G|.
- `probe.py`, `options.py`, `dump_instance.py`, `m12_270_try.py`, `tile_ls.py` (local search over X and Y jointly), `rank_obstruction.g` → `rank_obstruction_270.out`: diagnostics for the hard cases.
- Explicit factorizations (machine-readable JSON with permutations as 0-based image lists): `results_*.json` and `found_M12_135.json`, `found_M12_297.json`.

## Results

Every "explicit" entry below was verified independently in GAP (all files report `ALL FOUND FACTORIZATIONS VERIFIED: true`).

| G | order | a's done explicitly | status |
|---|---|---|---|
| L2(29) | 12180 | all 24 divisors a ≤ √n (`results_g1.json`) | **SETTLED** |
| L2(31) | 14880 | all 24 (`results_g2.json`) | **SETTLED** |
| A8 | 20160 | none needed (filter leaves nothing) | settled by BGV Prop 1(ii) |
| L3(4) | 20160 | 35, 70, 140 (`results_rem_g4.json`, `results_rem2_g4.json`) | **SETTLED** |
| L2(37) | 25308 | all 18 (`results_g5.json`) | **SETTLED** |
| U4(2) | 25920 | none needed | settled by Prop 1(ii) |
| Sz(8) | 29120 | none of {35,40,70,80,91,104,140,160} | OPEN (search not finished) |
| L2(32) | 32736 | all 24 (`results_g8.json`) | **SETTLED** |
| L2(41) | 34440 | all 8 remaining | **SETTLED** |
| L2(43) | 39732 | all 8 remaining | **SETTLED** |
| L2(47) | 51888 | all 7 remaining | **SETTLED** |
| L2(49) | 58800 | 35, 40, 70, 75, 80 | 105, 120, 140, 210, 240 OPEN (hard) |
| U3(4) | 62400 | all 6 remaining | **SETTLED** |
| L2(53) | 74412 | all 8 remaining | **SETTLED** |
| M12 | 95040 | 135, 297 (BGV's verified cases, reproduced) | **a = 270 OPEN** |

Consequence: every simple group of order < 29120 is in F. Since F is closed under extensions (BGV Prop. 1), **every finite group whose nonabelian composition factors have order < 29120 is in F**. This extends BGV's bound of 10000. Sz(8) is the first group not settled. Of the larger groups, L2(32), L2(41), L2(43), L2(47), U3(4) and L2(53) are also settled.

Typical (H,K) choices are in the logs. For example, for L2(29) with a = 21: H = C7 and K = 29:2, giving 30 double cosets, |X| = 3 and |Y| = 10.

## Hard cases and search effort (no counterexample claimed)
- **M12, a = 270, b = 352.** The coprime pairs with the fewest double cosets are:
  - (|H|,|K|) = (27,32) with N = 110 and |X| = 10. All 7 classes of K were tried with 2–4 random X each, and every exact cover was proved UNSAT.
  - (54,11) with N = 160 and |X| = 5. About 30 random X were tried with DLX at 2·10^7 nodes each: all came back UNKNOWN, with maximum search depth 28 of 32.
  - (54,1) with N = 1760. About 20 random X at 3·10^6 nodes each: all UNKNOWN.
  - A joint local search over X and Y with (54,11) reached 156/160 double cosets and no further.

  The class-disjoint generalization (allowing H and K whose nonidentity elements are in disjoint M12 classes) gave no better pairs. The Fourier/rank necessary condition (rank ρ(A) + rank ρ(B) ≤ deg ρ, with rank ρ(A) ≤ ⟨1_H^G, ρ⟩ and the dimension bounds) is satisfied by all 536 (H,K) options (`rank_obstruction_270.out`), so it gives no obstruction.
- **L2(49), a = 105.** With (21,8), N = 350 and |X| = 5; the SAT budget, DLX (reaching depth 51 of 70) and local search (reaching 339/350) all failed. The four a's 120, 140, 210, 240 were never reached because the run was killed while still on a = 105.
- **Sz(8), a = 35.** The best option is (7,64) with N = 65 and |X| = 5; local search reached 62/65. The other Sz(8) a's were not reached.
- Heuristic observation (floating point, heuristic only): the "random sets" estimate of the number of exact covers is ≥ 10^20 for the (54,11) case of M12, yet DLX and SAT fail. The obstacle looks like search hardness in the endgame (few candidate sets fit inside the last uncovered points), not non-existence. A better solver is the natural next step: a dedicated SLS for exact cover, CP-SAT, or making X structured, e.g. X inside a subgroup or X invariant under an automorphism.

## Surprises
- L3(4) is missing from the lit check's list of next cases, with remaining a's {35,70,140}; all three are now done. The lit check's L2(41) list contains a spurious 24.
- For PSL(2,q) with q ≤ 37, q = 32, and q ∈ {41,43,47,53}, the coprime double-coset method succeeded instantly whenever the double-coset count was small (N ≤ ~50). The hard cases are those where every coprime pair forces N ≥ 110.

## Limitations
- Sz(8), L2(49) (5 of its a's) and M12 a = 270 are unresolved by search. Nothing is proved about them, and no counterexample is claimed.
- Groups of order > 95040 were not searched; only their filtered lists were computed.
- The subgroup reps exported by `export_group.g` were deduplicated by a coarse invariant, so some subgroup classes may be missing. This affects only search completeness, never correctness: every reported factorization was checked directly.
- The machine was heavily loaded (load average about 48 on 16 cores), so runtimes are inflated. Total wall time was about 3 h.

## Commands
- `tools/gap.sh compute/list_groups.g`
- `compute/export_all.sh <idx...>`
- `python factor.py groups/gI.json results_gI.json [--a ...]`
- `compute/verify_all.sh <result files>`
- `python probe.py groups/M12_full.json 270 352 --ntries 4 --nodes 1000000`
- `python tile_ls.py groups/M12_full.json 270 54 11 0 1 20000 out.json`
