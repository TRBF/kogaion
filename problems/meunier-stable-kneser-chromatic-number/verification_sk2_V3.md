# Verification report (V3, adversarial, focus on cited results/definitions)
Target: attempts/01-hilton-milner-sk2.md. Claim: chi(KG_s(sk+2,k)) = s+2 for s>=3, k>=2, 2s > k^2-k-4.

## Statement fidelity: PARTIAL (proves the special case n = sk+2, s>=3, 2s > k^2-k-4), and the special case is stated faithfully
- Source definition: s <= |i-j| <= n-s for all distinct i,j in K. That is cyclic distance >= s, i.e. all cyclic gaps >= s. The attempt uses the same definition.
- Target value n - sk + s = n - s(k-1). This is Meunier's r=2 formula. At n = sk+2 it equals s+2.
- Talbot's definition: a_{i+1} - a_i > kappa cyclically, i.e. gaps >= kappa+1 (talbot.txt l.73-76). So s-stable = (s-1)-separated, with no off-by-one. The ranges kappa >= 2 and s >= 3 correspond correctly.

## Checks of cited results
1. **Talbot Thm 3** (talbot.txt l.486-488), quoted: "Let k >= 2, r >= 1, n >= (k+1)r and A in [n]_k^(r) be intersecting then |A| <= |A*_1| ... Moreover A*_1 is the unique extremal family up to isomorphism."
   - Uniqueness is asserted for the full range kappa >= 2, r >= 1, n >= (kappa+1)r, with no extra condition. The exception n = 2r+2 applies only to kappa = 1 (Thm 2).
   - The attempt's application uses kappa = s-1 >= 2, r = k, n = (kappa+1)r + 2, so all hypotheses hold.
   - In Talbot's uniqueness proof, at our n we have n ≡ 2 (mod kappa+1) and kappa+1 = s >= 3. So the proof takes the easy branch ("n not ≡ 0 mod (k+1)").
   - The sets A = {kappa+2, 2kappa+3, ...} and B = {1, n-(kappa+1)(r-1)+1, ...} are then disjoint. Residues: A's elements are 1 mod s but A does not contain 1; B's elements other than 1 are 3 mod s.
   - The induction on r goes to (n-kappa-1, r-1), which stays inside the same family n' = (kappa+1)r' + 2.
   - Base case r <= 2 ("trivial"): I checked r = 2. A triangle of kappa-separated 2-sets needs n >= 3(kappa+1). That is incompatible with n = 2kappa+4 when kappa >= 2. So stars are the unique maximum families.
   - "Up to isomorphism": the extremal family in Talbot's proof ends up with B_1 or B_{k+2} empty, i.e. it is a star. Under any reading, a family isomorphic to A*_1 via a bijection of the ground set has a common point. So the deduction "a non-star intersecting family has size <= C(k+1,2)-1" is valid.
2. **Borg–Feghali** (simple.txt l.55): this paper reproves only the bound, not uniqueness. The attempt says so correctly, and it does not rely on it.
3. **Star size**: n - kappa*r - 1 = k+1, so the star has C(k+1,k-1) = C(k+1,2) members. This matches the parametrisation count k + C(k,2) (excess 2 split as (2) or (1,1)). Hence |V| = (sk+2)(k+1)/2.
4. **Base case chi(KG_s(sk+1,k)) = s+1**: the attempt proves this itself (Step 4) rather than citing it, and the proof is correct.
   - There are sk+1 vertices K_b, one per rotation. Each is determined by the element after its gap of size s+1.
   - s is invertible mod sk+1. With b = s*a, two vertices are adjacent iff the cyclic distance of a and a' is >= k. This is the circular clique K_{(sk+1)/k}.
   - alpha = k: the arc argument uses N - alpha - beta >= N - 2k + 2 > k - 1.
   - chi >= N/k > s, and the colouring with s+1 colours is explicit.
   - No appeal to Zhu's survey is needed.
5. **Star removal (Step 5)**: the embedding j -> p+1+j enlarges only the seam gap, from 1 to 2. Adjacency is preserved because the map is injective. An empty colour class counts as "in a star". The step is correct.
6. **Upper colouring**: class s+2 is the single set {s+2, 2s+2, ..., sk+2}. Its wrap gap is s+2 >= s. The step is correct.
7. **Arithmetic**: (sk+2)(k+1) <= (s+1)(k^2+k-2) is equivalent to 2s <= k^2-k-4. I re-derived this and it is correct.
8. **s >= 3 vs k >= 2**:
   - s >= 3 is used for kappa >= 2 (Talbot uniqueness) and in Step 4 (N >= 3k+1).
   - k = 2 is covered: Talbot holds for r >= 1, and the counting needs only the upper bound h <= 2.
   - Step 3, the HM construction (which needs k >= 3), is not used by the main theorem.

## Independent computation
I wrote a fresh script (/tmp/v3/chk.py) using CP-SAT for the maximum non-star intersecting family and CaDiCaL for the colourings. Here n = sk+2 and h = the largest intersecting family with no common point.

| (s,k) | h | (s+1)-colourable? | (s+2)-colourable? |
|---|---|---|---|
| (3,2), (4,2), (5,2) | 0 (infeasible) | UNSAT | SAT |
| (3,3), (4,3), (5,3), (6,3), (7,3) | 5 = C(4,2)-1, OPTIMAL | UNSAT | SAT |
| (5,4), (6,4), (7,4) | 9 = C(5,2)-1, OPTIMAL | UNSAT | SAT |

These results confirm Talbot's uniqueness and the theorem in every tested case.

## Issues found
1. Step 2: the whole upper bound depends on Talbot's uniqueness proof (Lemma 11 is tersely written), which the attempt does not re-prove. It is a published, refereed theorem with exactly the needed hypotheses, and computation agrees. Severity: MINOR (citation dependence, not a gap).
2. Summary/novelty claims (e.g. "all odd s >= 5 ... were open") are not verified here; they do not affect correctness. Severity: MINOR.
3. Step 2 states "h <= C(k+1,2)-1 for k >= 1". For k = 1 this is vacuous, which is harmless. Severity: MINOR.

## Verdict: CORRECT (for the stated sub-family; PARTIAL relative to the full conjecture)
## Confidence: high (~90%). I read every step; Talbot's Theorem 3 states uniqueness for exactly this range, the definitions agree without an off-by-one, and exact solver checks on 11 parameter pairs agree with every intermediate claim and with the final value. The remaining risk is an undetected error inside Talbot's uniqueness proof, which the computations make unlikely.
