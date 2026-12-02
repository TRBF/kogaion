# Verification report: V3 (adversarial, §6.3)

Inputs read: statement.md, lit_check.md, claims.md only. I did not open attempts/, lemmas.md or compute/ code.
My own scripts are in `verification/V3/`: `core.py`, `realize.py`, `test_small.py`, `certs.py`, `kc_small.py`, `bic16.py`. Outputs are in `out12.txt`, `certs.out` and `kc_small.out`. Cubic graphs were generated with nauty geng, rebuilt locally (the binary under `tools/` is a Linux ELF and does not run on this Mac).

## Statement fidelity: MATCHES
- claims.md quotes Problem 7.1 and the source definitions (snark = cubic, class 2, cyclically 4-edge-connected, girth ≥ 5; bicritical; admissible; almost-A-connected) correctly.
- The overall status is OPEN. Nothing is claimed beyond the proved or computed special cases, and the dependence on external data (completeness of the HoG lists for n = 24–32, plus only a sample at n = 34) is stated openly.

## Numerical tests (own code, exact)
**Exact admissible sets.** For every class-2 connected cubic graph with n ≤ 12 (2 graphs at n = 10 including Petersen, 5 at n = 12), a DP over edges gave the exact set of boundaries of nowhere-zero f, for both groups (Z4 with a fixed orientation). All of the following asserts passed:
- **L0.8 / (★):** brute-force non-admissible sets equal the (★) prediction, computed from all partitions p(H) over all H ⊆ E (2^m subsets), for every bad T and every β, for ε = 0 and ε = 1.
- **Lemma 4.2:** using only the maximal partitions 𝓜_T gives the same answer.
- **L0.9:** good T are fully admissible.
- **Lemma 4.5 (shift lemma):** for every bad T, I solved for a shift set R over GF(2). Whenever R exists, β ↦ β + 1_R preserves the zero-sum property and admissibility.
- **Theorem 4.6:** where every T has a shift set, the counts are equal.
- **Theorem 4.3:** checked for every zero-sum Z4 boundary with |T| ≤ 2, including equality of the realization counts N (L0.4) at n = 10.
- **Theorem 2.1:** checked for all pairs.
- **Theorem 3.1:** all 12 boundaries on each triple have the same status, for all triples.
- **Corollary 2.2 and Corollary 1.5:** both hold.

**Other checks.**
- Bicritical class-2 connected cubic graphs with n ≤ 16: only Petersen (girth 5, cyclically 4-edge-connected). This is consistent with Remark 2.3.
- KC: 0 failing pairs over all class-2 connected cubic graphs with n ≤ 16 (2 + 5 + 34 + 212 graphs; 15,193 colourable pairs). This matches 6.1 ("0 failures n ≤ 16").

**Limitation.** In every graph I tested exactly, every bad T had a shift set. So the regime that matters for Item 7.5 (no shift set; the Z4 and Z2^2 counts differ) was not exercised. I did not reproduce the n = 22 count of 1360 vs 976 in Item 4's Remark; it is too large for my exact method.

## Per-item verdicts

**Item 0 (L0.1–L0.10): CORRECT (high).**
- I re-derived the (★) computation for both groups:
  - Z2^2: c_H = 1 + t.
  - Z4: Σ_K ∂f_H ≡ 2(3|K| − 2|H[K]|) ≡ 2|K| (mod 4).
- L0.7 is correct: (λ, μ) is bijective and g is odd exactly on D.
- JLPT character computation: correct.

**Item 1: Lemmas and Corollary 1.5 CORRECT. The computation itself was not re-run (outside my brief). The status "COMPUTED, conditional on HoG completeness for n = 24–32" is correctly qualified.**
- The counts 1, 2, 1, 2, 0, 111, 33 and the snark counts 1, 2, 6, 20, 38, 280, 2900 agree with the literature as I remember it. I did not check them against a source.

**Item 2: CORRECT (high).**
- Every step of Theorem 2.1 checks out:
  - the edge e from v to u in G+e, and the sign of the boundary at u;
  - in the u ~ v case, the argument that s' = 0;
  - the choice κ = c versus κ ≠ c in the Z4 direction.
- My exact tests confirm Theorem 2.1 for n ≤ 12.
- Remark 2.3 relies on Nedela–Škoviera / Máčajová–Škoviera for possibly bridged class-2 cubic graphs. I did not read that source, but numerically it holds for n ≤ 16. MINOR.

**Item 3: CORRECT (high for 3.1–3.6).**
- 3.3, the t = c case: the alternating cycle W avoids x and y, and xw ∉ W. This is fine.
- 3.5: the bound "at most |S| − 2 ≤ 2 edges, each excluding 2 of 6 permutations" is fine. g does not depend on σ at all.
- 3.6: fine.
- Z4 consequences: a 3-subset of a connected 4-vertex S with no induced edge must form a star with the fourth vertex, so its vertices are at distance 2. Fine.

**Item 4: CORRECT, with one MINOR wording slip.**
- (★★) from (★): checked.
- Zero-sum conditions: checked.
- Lemma 4.2 (coarsening): checked.
- Lemma 4.5 (shift lemma) and its zero-sum transfer (|R| ≡ |T|/2): checked.
- Existence cases for shift sets: checked.
- Theorem 4.6: checked.
- **Slip in the proof of Theorem 4.3.** "Σ_K β ≡ |K∩T|/2 = [K ⊇ T]" is false when T = ∅: [K ⊇ ∅] = 1 but |K∩T|/2 = 0, and "[u ∈ K]" is undefined there. For T = ∅ we have R = ∅ and b2 = b4 bitwise, so the zero patterns coincide trivially (L0.10).
  - Fix: treat T = ∅ separately in one line. Severity MINOR.
- Theorem 4.3's claim "any loopless graph" is fine, because it uses only L0.4.

**Item 5: CORRECT (high).**
- Prop 5.2: an even subgraph of a cubic graph has components that are cycles or isolated vertices. The condition |K∖S| even is exactly (C2)(S).
- E1 degree table: checked.
- E2: checked.
- E4 parity bookkeeping at x: |D| + [|D| odd] is even. x ∉ D because b(x) ≠ d. Checked.
- Proof of 5.3: checked.
- (C1) ⇒ (ND): σ(d) = 2 gives T(σ∘b°) = supp b°, and the H from L0.8 equals H_d. Checked.
- MINOR: the statement of E4 says "D ∪ W ⊆ comp_x" with W undefined. The proof uses only D ⊆ comp_x, and Theorem 5.3 supplies V∖supp b° ⊇ D. This is a typo; fix it.

**Item 6: CORRECT. Every certificate was reproduced with my own graph6 decoder and my own backtracking enumerator (no SAT, no lab code).**
- **Certificate A** (`S????A?O@_D?BAD@BOF??OW?Ao?M?CA_?`):
  - cubic, girth 5, edge connectivity 3, not cyclically 4-edge-connected, class 2;
  - 2 ~ 15, and G−2−15 is colourable;
  - exactly 648 realizations; missing z = {6, 18}, both at distance 4;
  - all 6 Z2^2 and all 6 Z4 boundaries on {2,15,6} and on {2,15,18} are non-admissible;
  - G−2−6 and G−15−6 are not colourable;
  - not bicritical.
- **Certificate B** (n = 28):
  - a snark (girth 5, cyclically 4-edge-connected, class 2);
  - G−0−1 is not colourable, and G−0−2 is colourable;
  - 1728 realizations; missing z = {1, 11};
  - all 12 boundaries on {0,2,1} and {0,2,11} are non-admissible.
- **Certificate C** (n = 26):
  - a snark, bicritical (all 325 pairs);
  - 96 realizations of 1·(1_3+1_9), all separating 10 from 18 in H_1;
  - 1·1_{3,9,10,18} is admissible (172 realizations), none of which joins 10 and 18 in H_1, consistent with the E2 equivalence;
  - the other 5 splits of S each work.
- I did not re-check: the counts of failing graphs at n = 18, 20, 22, 28; the bulk KC computation for n = 26–36; and the GKC0 counts for the 4 graphs and 91 four-sets.

**Item 7: CORRECTLY DESCRIBED.**
- Each "proved only for…" bullet matches what Items 2–4 actually prove.
- "Open even for 3-supports with all pairwise distances ≥ 3" is accurate.
- 7.5: the count inequality #NA_Z4 ≤ #NA_Z2^2 would indeed give almost-Z2^2 ⇒ almost-Z4, since 0 is always Z4-non-admissible. It is correctly labelled as observed, not proved.
- Nothing in this item is stronger than what was proved.

## Issues found
1. Item 4, proof of Theorem 4.3: the identity |K∩T|/2 = [K ⊇ T] fails for T = ∅. MINOR; one-line fix.
2. Item 5, statement of E4: undefined "W". MINOR typo.
3. Remark 2.3: the cited "critical ⇒ cyclically 4-edge-connected with girth ≥ 5" (including graphs with bridges) was not checked against the source by me. It is only numerically consistent for n ≤ 16. MINOR.
4. Item 4 Remark (1360 vs 976 at n = 22) and the bulk counts in Item 6: not independently reproduced. Also, my small-graph tests never hit a bad T without a shift set, so Theorem 4.6's boundary case was untested. Not an error.

## Verdict: CORRECT (items 0–7 as stated; two MINOR fixes)
## Confidence: high (about 90%)
Every proof step in Items 0–5 was re-derived by hand. The core lemmas (★, 4.2, 4.3, 4.5, 4.6, 2.1, 3.1) were confirmed exhaustively on all class-2 cubic graphs with n ≤ 12. The Item 6 certificates were reproduced with fully independent code. The remaining risk lies in the computational Item 1, which I did not re-run, and in external list completeness, which is disclosed.
