# Verification report: Kourovka 20.37 (Hooshmand), computational extension of BGV

Verifier V3, 2026-12-02. This is a fresh adversarial verifier. The previous verifier (V2) died mid-run. Its V2_* files were read and are used only as certificates to be re-checked, never as evidence on their own.

All V3 code and outputs are in `verification_compute/V3/` and are my own. None of it reuses `compute/` code or V2 code. Every file is under 200 KB.

## Claim under review

From `compute/report.md`: every simple group of order < 29120 is in F. Since F is closed under extensions, every finite group whose nonabelian composition factors have order < 29120 is in F, which extends the BGV bound of 10 000. The report also claims, separately, that L2(32), L2(41), L2(43), L2(47), U3(4) and L2(53) are in F, and that L2(49) is settled for a in {35, 40, 70, 75, 80}.

## Statement fidelity: PARTIAL

Kourovka 20.37 verbatim, checked in arXiv:1401.0300 (latest version, fetched 2026-12-02):

> 20.37. Is it true that for every finite group G and every factorization |G| = ab there exist subsets A, B ⊆ G with |A| = a and |B| = b such that G = AB? Cf. 19.35 in Archive. Comment of 2025: any minimal counterexample G must be a simple group without prime-index subgroups (Bildanov, Goryachenko, Vasil'ev, SEMR 17 (2020) 683–689; Hooshmand, Commun. Algebra 49 (2021) 2927–2933).

This matches `statement.md`. The result proved is a special case: groups whose nonabelian composition factors have order < 29120. It is not a solution of 20.37. Sz(8) (order 29120) is the first open case, and L2(49) and M12 (a = 270) also remain open. The result must be labelled PARTIAL. It must never be called SOLVED.

## (d) Reduction theorems quoted and checked

Source: BGV, arXiv:2005.12003v1. The text was extracted from the PDF and read in full.

- **Lemma 2.1.** "Let N be a normal subgroup of a finite group G. If N, G/N ∈ F, then G ∈ F."
  - I re-derived the proof. Split a = a0·ā with a0 dividing |N| and ā dividing |G/N|, which is always possible. Then G = U·N·V = (U A0)(B0 V).
  - Consequence: by induction on a composition series, a group is in F as soon as every composition factor is in F. Cyclic factors of prime order are trivially in F.
- **Lemma 2.2.** "Let a subgroup H of a finite group G belong to F. If a ∈ D(G), then a does not divide |H|."
  - Proof: H = AC, B = CT with T a transversal of H. Correct.
  - Combined with inversion symmetry (AB = G implies B⁻¹A⁻¹ = G, so a ∈ D(G) iff n/a ∈ D(G)), this gives the residue R1 = {a ≤ √n : neither a nor n/a divides the order of any proper subgroup}.
  - Hypothesis to check: every proper subgroup used must be in F. For the six groups of order 12180..25920, every proper subgroup has order ≤ 2520 (V3_filter.out, "maxproper"). Hence all its composition factors have order ≤ 2520 ≤ 10000, and the subgroup is in F by BGV Theorem 3. The hypothesis holds.
- **Theorem 3.** "Suppose that the order of every nonabelian composition factor of a finite group G does not exceed 10 000. Then G ∈ F."
  - This is a published computational result and was not re-run here.
  - Its Table 1 has no row for A7. A7 is nevertheless in F: A6 ∈ F has index 7, and 7 divides 2520 exactly once, so a or 2520/a divides 360, and Lemma 2.2 applies.
- **Coprime double-coset method (BGV §3).** If gcd(|H|, |K|) = 1, every HxK has size |H||K|. Take A = HA0 and B = B0K with A0B0 a full set of double-coset representatives. Then G = AB. I re-derived this and implemented it myself.
- **Hooshmand 2021.** Full text not accessed (paywall). The Kourovka comment attributes the same reduction to it, and the bound does not depend on it.

## (b) Simple groups of order < 29120 and residual divisors

The simple groups were listed by GAP `AllSmallNonabelianSimpleGroups([1..32736])` (24 groups). I cross-checked the list against my own CFSG order enumeration, `V3_orders.py`. The two agree up to the known isomorphisms.

The groups with 10000 < n < 29120 are L2(29), L2(31), A8, L3(4), L2(37) and U4(2). A8 and L3(4) were told apart by class count: 14 and 10.

The residues were computed from ALL conjugacy classes of subgroups (`ConjugacyClassesSubgroups`), not from the maximal-subgroup library (`V3_filter.g/.out`). Both residues list only a ≤ √n; the case (b, a) follows by inversion.

| G | n | R0: no subgroup of order a or n/a | R1: BGV residue (needs explicit factorization) |
|---|---|---|---|
| L2(29) | 12180 | 20,21,35,42,70,84,87,105 | 21,35,42,70,84,87,105 |
| L2(31) | 14880 | 20,40,48,62,80,120 | 40,48,62,80,120 |
| A8 | 20160 | 14,40,42,45,63,80,84,90,126 | none |
| L3(4) | 20160 | 14,15,20,28,30,35,40,42,45,63,70,84,90,112,140 | 35,70,140 |
| L2(37) | 25308 | 57,148 | 57,148 |
| U4(2) | 25920 | 15,30,144 | none |
| Sz(8) | 29120 | 28,35,40,70,80,91,104,112,130,140,160 | 35,40,70,80,91,104,140,160 (open) |
| L2(32) | 32736 | 12,24,44,48,88,93,96,124,132,176 | 12,24,44,48,88,93,96,176 |

Every a in R0 \ R1 is covered by Lemma 2.2 applied to a proper subgroup lying in F, as checked above.

These R1 lists agree exactly with `compute/list_groups.out`. My full-lattice R1 for L2(41), L2(43), L2(47), L2(49), U3(4) and L2(53) (`V3_filter_big.out`) also agrees with `list_groups.out`.

## (a) The deleted files results_g2/g5/g8.json

The deleted files covered the following, according to `compute/verify_logs/results_g{2,5,8}.json.out` and `logs/g{2,5,8}.log`. Index i is the position in `AllSmallNonabelianSimpleGroups([10001..200000])`.

- **g2 = L2(31):** all 24 divisors a ≤ √14880, including R1 = {40, 48, 62, 80, 120}.
- **g5 = L2(37):** all 18 divisors a ≤ √25308, including R1 = {57, 148}.
- **g8 = L2(32):** all 24 divisors a ≤ √32736, including R1 = {12, 24, 44, 48, 88, 93, 96, 176}.

They were deleted because they exceed 5 MB. Only the claimant's GAP logs survive, so this evidence is unverifiable as it stands.

**Regenerated with own code.** `V3_lib.g` (my solver) and `V3_run.g` produce:
- `V3_L2_31.json`: all 5 R1 values, each found directly with N ≤ 16 double cosets.
- `V3_L2_37.json`: both R1 values, found directly.

As extra independent checks:
- `V3_run2.g` also regenerated `V3_L2_29.json` (all 7 R1 values) and `V3_L3_4.json` (35, 70, 140).
- My GAP run for L2(32) was killed at the 20-minute time limit before finishing. Its outcome is unknown, and nothing negative is claimed from it. Instead, the V2-produced certificate `../V2_L2_32.json` (all 8 R1 values) was checked by my own checker. Certificate checking does not depend on who generated the certificate.

The divisors outside R1 do not need certificates: Lemma 2.2 covers them.

## (c) Independent check of every surviving certificate

Two independent checks were run on every file.

- **`V3_check.py`** (numpy, own code):
  - rebuilds G by BFS closure of the generators and compares |G| with the stated order;
  - checks that A and B have no repeats, |A| = a, |B| = b, ab = |G|, and A, B ⊆ G;
  - checks that #{x·y} = |G| in the GAP convention (x·y)(i) = y(x(i)). The opposite-convention count is printed only to show that the test discriminates: it is far below |G| in almost every case.
- **`V3_ident.g`** (GAP): rebuilds G, checks that it is simple, identifies it with `IsomorphismTypeInfoFiniteSimpleGroup` (plus class count when n = 20160), and lists the a values found.

Results (`V3_check_main.out`, `V3_check_rest.out`, `V3_check_own2.out`, `V3_ident.out`): **all files OK, 23/23 simple, and every group identified as claimed.**

| File(s) | Group | Values of a verified |
|---|---|---|
| results_g1 | L2(29) | all 24 a ≤ √n |
| V3_L2_29 | L2(29) | 21,35,42,70,84,87,105 |
| V3_L2_31, V2_L2_31 | L2(31) | 40,48,62,80,120 |
| results_rem_g4 + rem2_g4, V3_L3_4 | L3(4) | 35,70,140 |
| V3_L2_37, V2_L2_37 | L2(37) | 57,148 |
| V2_L2_32 (+ V2_L2_32b) | L2(32) | 12,24,44,48,88,93,96,176 |
| rem_g9 + rem2_g9 | L2(41) | 28,35,56,70,105,120,123,140 |
| rem_g10 + rem2_g10 | L2(43) | 28,33,66,77,84,86,154,172 |
| rem_g11 + rem2_g11 | L2(47) | 69,92,94,138,141,184,188 |
| rem2_g12 + rem4_g12 | L2(49) | 35,40,70,75,80 only (105,120,140,210,240 open) |
| rem_g13 + rem2_g13 | U3(4) | 26,52,78,104,156,200 |
| rem_g14 + rem2_g14 | L2(53) | 36,39,78,117,156,159,212,234 |
| found_M12_135, found_M12_297 | M12 | 135, 297 (already in BGV; 270 open) |

In each case the verified set equals the full R1 list, except L2(49) and M12 as noted.

## Issues found

1. **Statement level (STATUS, not an error in the math).** The claim is a special case of 20.37. It must be recorded as PARTIAL. Any "solved" phrasing would be false.
2. **compute/report.md and verify_all.log** cite `results_g2/g5/g8.json`, which are not in the repo. The "ALL VERIFIED" lines for them were unreproducible. This is resolved by the regenerated small certificates (`V3_L2_31.json`, `V3_L2_37.json`, `V2_L2_32.json`), which should replace those references. Severity: GAP in the evidence trail, now closed.
3. **Dependence on BGV Theorem 3 (≤ 10 000).** This published computation was not re-run here. Its Table 1 omits A7, which is harmless because A7 is covered by Lemma 2.2. Severity: MINOR (cited published result).
4. **Size.** `compute/results_g1.json` is 4.5 MB, close to the 5 MB rule. `V3_L2_29.json` (180 KB) covers the same R1 values and is enough.
5. **Literature.** Hooshmand 2021 was not read. This is not needed for the bound.
6. **Novelty.** Novelty rests on `novelty_check.md` (2026-11-30). One quick re-search on 2026-12-02 found nothing newer.

No mathematical error was found in the chain BGV Thm 3 + Lemma 2.2 residue + explicit certificates + Lemma 2.1.

## Verdict

**Verified bound:** every finite group whose nonabelian composition factors all have order < 29120 is 2-factorizable for every factorization |G| = ab. This is conditional only on the published BGV Theorem 3 for orders ≤ 10 000.

**Also verified,** as individual groups in F: L2(32), L2(41), L2(43), L2(47), U3(4) and L2(53). All their proper subgroups have order ≤ 1378, so they are in F, and every R1 value has a checked certificate.

**Not verified / open:** Sz(8), L2(49) for a ∈ {105, 120, 140, 210, 240}, M12 for a = 270, and every group of order ≥ 29120 not listed above.

- Partial claim: **CORRECT**.
- Status for Kourovka 20.37: **PARTIAL** (it is not solved).

Confidence is high:
- Certificates were checked by two independent implementations (numpy and GAP).
- Residues were computed from complete subgroup lattices and agree with the claimant's lists computed from maximal subgroups.
- The reduction lemmas were read verbatim and re-derived.
