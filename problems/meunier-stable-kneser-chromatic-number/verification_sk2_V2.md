# Verification report (V2, independent; did not read V1/V3)

Target: attempts/01-hilton-milner-sk2.md. The claim is that chi(KG_s(sk+2,k)) = s+2 for all s >= 3, k >= 2 with 2s > k^2-k-4.

## Statement fidelity: MATCHES (special case n = sk+2 of the conjecture)
- The vertex condition s <= |i-j| <= n-s for all distinct i,j in K is the same as cyclic distance >= s. That is the same as every cyclic gap being >= s, which is Talbot's "(s-1)-separated" (a_{i+1}-a_i > kappa with kappa = s-1). I checked this against the verbatim text of talbot.txt, lines 71-75.
- The target n-sk+s at n = sk+2 is s+2. The theorem proves exactly this value (upper and lower bound) for the stated range. It makes no claim beyond that range.
- k = 2 is included. It is consistent: h = 0, confirmed by computation. It was also already known (Daneshpajouh-Meunier-Mizrahi).
- The range table checks out: k=4 needs s>=5, k=5 needs s>=9, k=6 needs s>=14, k=7 needs s>=20, k=8 needs s>=27. The boundary is sharp for the counting: at (s,k)=(4,4), (s+1)h = 45 = |V|, so the argument fails, as the attempt says.

## Checks performed
1. **Talbot Theorem 3 (verbatim, talbot.txt lines 486-489).** It reads: "Let k >= 2, r >= 1, n >= (k+1)r and A in [n]_k^(r) be intersecting; then |A| <= |A*_1| ... Moreover A*_1 is the unique extremal family up to isomorphism." The attempt's paraphrase is accurate. The hypotheses hold with kappa = s-1 >= 2 (s >= 3), r = k, and n = sk+2 >= sk. The star size C(n-kappa*r-1, r-1) = C(k+1, k-1) = C(k+1,2) matches the direct count. "Up to isomorphism" forces a common point under either reading, so the deduction h <= C(k+1,2)-1 is valid.
2. **Step 1 (parametrisation).** Recomputed |V| = (sk+2)(k+1)/2 and |St(p)| = C(k+1,2) by brute-force enumeration in all tested cases.
3. **Step 4 (base case n = sk+1).** The reduction to the circular clique via b = s*a is correct: sk = -1 mod N, so s is invertible. The independence bound alpha = k is correct because N >= 3k+1. So chi = ceil((sk+1)/k) = s+1. This is Meunier's known result, and the proof given here is self-contained and correct.
4. **Step 5 (star removal).** The map iota: Z_{n-1} -> Z_n \ {p} preserves cyclic order. Exactly one gap (the one across the seam) grows by 1, so iota(K) is s-stable and avoids p. Disjointness is preserved because iota is injective, so the embedding is an induced subgraph. The logic "a class inside St(p) means the other s colours colour V \ St(p)" is correct.
5. **Step 6 counting.** (sk+2)(k+1) <= (s+1)(k^2+k-2) expands to 2s <= k^2-k-4. The algebra and the direction are both correct. The upper-bound colouring min(min K, s+2) is valid: the last class is the single set {s+2, 2s+2, ..., sk+2}, whose wrap gap is s+2.
6. **Fresh computation** (verification_compute/V2_h_chi.py, output in V2_h_chi_out.txt). The vertices are built by brute force over combinations using the literal |i-j| condition. Max non-star intersecting families were computed by exact CP-SAT, and colourability was tested by CP-SAT.
   - h = C(k+1,2)-1, OPTIMAL, for (s,k) = (3,3), (5,3), (7,3), (3,4), (4,4), (5,4), (6,4), (7,4), (3,5), (5,5), (9,5), (11,5), (14,6).
   - h = 0 (no non-star intersecting family) for (3,2) and (4,2).
   - Control at s = 2 (kappa = 1): h equals the full star size (6 at k=3, 10 at k=4). Uniqueness fails there, matching Talbot's Theorem 2 exception at n = 2r+2. The s >= 3 restriction is therefore needed and is used correctly.
   - chi = s+2 is confirmed directly for (3,2), (4,2), (3,3), (5,3), (7,3) and (5,4): not (s+1)-colourable, but (s+2)-colourable.
7. **Spot check of Talbot's uniqueness proof** (verification_compute/V2_talbot_lemma12.py).
   - In Lemma 12, the explicit set B = {1, k+2, a3-1, ..., ar-1} is often NOT k-separated: there were 1043 failures in the tested range, e.g. k=3, r=4, n=23, A = {11,15,19,23}, where the wrap gap breaks.
   - However, an exhaustive search found that a valid disjoint B in A*_{1,k+2} always exists in the tested range (0 failures). So the claim of the lemma survives, but Talbot's written proof of it is wrong as stated.
   - The last sub-case of Lemma 11 ("shift ... until we obtain a set ... disjoint from A") is also only sketched.

## Issues found
1. **Step 2, reliance on Talbot 2003 Theorem 3 (uniqueness part).** The whole infinite family depends on it, and it was not re-proved. Severity: GAP-lite / MINOR.
   - The theorem is published and refereed, and the paraphrase is accurate.
   - Its uniqueness proof has at least one demonstrably wrong explicit construction (Lemma 12, first part; see check 7) and a hand-waved sub-case (Lemma 11).
   - The statement is corroborated by exact computation at n = sk+2 in 12+ (s,k) pairs here, plus the attempt's own tables. No counterexample was found.
   - The attempt flags this dependence honestly. Anyone citing the result should cite Talbot's theorem, not claim a self-contained proof.
2. **Step 3 (lower bound h >= C(k+1,2)-1).** This step is not used by the theorem. It is correct and confirmed by computation. No issue.
3. **Novelty (not a correctness issue).** Chen-Parker-Zerbib (arXiv 2607.12912) already prove Hilton-Milner-type theorems for s-stable sets and cite Talbot's EKR bound. Their HM results are for s = 3 or large n, not for n = sk+2 with odd s >= 5, as far as their abstract and theorem list show. The "new cases" claim (odd s >= 5, 3 <= k, k^2-k-4 < 2s, n = sk+2) should be checked by the lit-checker against that paper's full text, and against Jonsson and Chen's "almost s-stable" paper. Severity: not a proof defect.

No error found in the argument itself: not in statement fidelity, the base case, star removal, the counting inequality, or the edge cases k=2 and the 2s = k^2-k-4 boundary.

## Verdict: CORRECT (conditional on Talbot 2003 Thm 3 uniqueness, a published refereed theorem; the attempt states this dependence explicitly)
If the lab's standard requires every cited uniqueness proof to be airtight, downgrade to GAP: Talbot's written proof of Lemma 12 contains a false explicit construction, although the lemma's claim appears true.

## Confidence
About 85%.
- The derivation from Talbot is fully checked, and every elementary step was re-derived and confirmed by independent code.
- The remaining risk is the correctness of Talbot's uniqueness proof for all (s,k) in the range. It is strongly supported numerically up to k = 6 (incl. (14,6), the first k=6 case in range) but rests on a terse published argument with at least one sloppy step.
