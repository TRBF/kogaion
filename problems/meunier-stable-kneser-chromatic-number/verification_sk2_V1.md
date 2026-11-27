# Verification report — attempts/01-hilton-milner-sk2.md (V1)

Claim: for s >= 3, k >= 2, 2s > k^2 - k - 4: chi(KG_s(sk+2,k)) = s+2 = n - sk + s.

## Statement fidelity: MATCHES (special case n = sk+2 of the AimPL 8.1 / Meunier question)
The AimPL condition s <= |i-j| <= n-s for all distinct i,j in K is exactly "cyclic distance >= s", and the attempt uses that.
n = sk+2 > sk lies in the conjecture's range, and the target n - sk + s = s+2 is correct.
This is a PARTIAL result for the conjecture as a whole, and the attempt says so honestly.

## Check of Talbot (arXiv math/0211314, fetched and read)
- Definition, verbatim: "k-separated r-sets ... A = {a1,...,ar} with a1 < a2 < ... < ar satisfying a_{i+1} - a_i > k for i = 1,...,r, where a_{r+1} = a1 + n."
  So kappa-separated means every gap is >= kappa+1, and s-stable is the same as (s-1)-separated. Correct.
- Theorem 3, verbatim: "Let k >= 2, r >= 1, n >= (k+1)r and A ⊆ [n]_k^(r) be intersecting then |A| <= |A*_1| where A*_1 = {A in [n]_k^(r) : 1 in A}. Moreover A*_1 is the unique extremal family up to isomorphism."
- Theorem 2 (kappa = 1), verbatim: "Let n >= 2r and A ⊆ [n]_*^(r) be intersecting then |A| <= |A*_1| ... Moreover, for n != 2r+2 the extremal family A*_1 is unique up to isomorphism. If n = 2r+2 then other extremal families exist."
  This confirms the s = 2 exception mentioned in the attempt.
- Hypotheses at kappa = s-1, r = k, n = sk+2:
  - kappa >= 2 holds because s >= 3.
  - n >= (kappa+1)r = sk holds.
  - Star size is C(n - kappa*r - 1, r-1) = C(k+1, k-1) = C(k+1, 2).
- Talbot's proof ends with "every set in A contains i+k+1 and so A ≃ A*_1". So "≃" means "is a star". The extremal family has a common point, and h <= C(k+1,2) - 1 follows.
- n = sk+2 is not ≡ 0 (mod s) for s >= 3, so Talbot's final argument takes the easy "n ≢ 0 mod (k+1)" branch.
- For k = 2 a direct argument suffices. A non-star intersecting family of 2-sets is a triangle. Three points pairwise at distance >= s need 3s <= 2s+2, which is impossible for s >= 3, so h = 0.

## Steps checked
1. Step 1 (|St(p)| = C(k+1,2), |V| = (sk+2)(k+1)/2): correct, and verified computationally.
2. Step 3 construction: correct.
   - The proof is correct: the t != t' bound uses |(t'-t)s + c| >= s-2 >= 1 with c in [-2,1].
   - Computed for (3,3),(5,3),(5,4),(7,4),(9,5),(4,4),(3,4):
     - K is a vertex.
     - Exactly two members of St(0) miss K, namely {0,s,..,(k-1)s} and {0,s,..,(k-2)s,(k-1)s+1}.
     - H is intersecting, has size C(k+1,2) - 1, and has empty common intersection.
3. Step 4 (base case):
   - b = s·a is a bijection, because s·k ≡ -1 is invertible mod sk+1.
   - K_b ∩ K_b' ≠ ∅ iff a' - a ≡ t with |t| <= k-1. Since N > 2k-2 these residues are distinct, so adjacency is exactly cyclic distance >= k, both directions. The graph is K_{(sk+1)/k}.
   - alpha <= k: the case N - alpha - beta <= k-1 would need N <= 3k-3, which is impossible.
   - So chi = s+1. SAT check: (s+1)-colourable and not s-colourable, in every case tested.
4. Step 5 (star removal): the seam gap grows by exactly 1 and all other gaps are unchanged. An empty colour class is handled, and the remaining s classes cover V \ St(p). Correct.
5. Step 6:
   - Upper bound: colour classes 1..s+1 are stars. Class s+2 forces span exactly (k-1)s, which gives a single set. The colouring is proper.
   - Arithmetic: (sk+2)(k+1) <= (s+1)(k^2+k-2) ⟺ 2s <= k^2-k-4. Verified.
   - Range table: k=4: s>=5; k=5: s>=9; k=6: s>=14; k=7: s>=20; k=8: s>=27. Correct.
6. Independent exact computation (CP-SAT, 2 workers):
   - h = C(k+1,2) - 1, solved to OPTIMAL, for (3,3),(5,3),(5,4),(7,4),(9,5),(4,4),(3,4).
   - h = 0 (INFEASIBLE) for (3,2),(5,2).
   - Direct SAT: KG_s(sk+2,k) is not (s+1)-colourable and is (s+2)-colourable for (3,3),(5,3),(5,4),(7,4),(3,2),(5,2),(4,4),(3,4).

## Issues found
1. Step 2: the theorem relies on Talbot's Theorem 3 uniqueness clause. Its proof is terse; for example, the last sub-case of Lemma 11 ("shifting ... until we obtain a set ... disjoint from A") is not spelled out. I did not re-verify it line by line. Severity: MINOR. It is a refereed published theorem, it is quoted and applied correctly with all hypotheses checked, and computation agrees in every case tested. The result is formally conditional on that citation.
2. Novelty claim ("settles infinitely many open cases"): I could not check it against the literature because the search budget was exhausted. In particular I could not check whether n = sk+2 for odd s is already covered by Chen, Jonsson, Frick or CPZ. Severity: MINOR. This does not affect correctness, but a lit-check is needed before claiming novelty.
3. "Previously computer-settled instances ... now get a uniform human proof": this is fine. No error.

No mathematical error found.

## Verdict: CORRECT (conditional only on Talbot 2003 Thm 3, which is applied correctly)
## Confidence: high (~90%)
Every self-contained step was checked by hand and the key ones independently by computation. Talbot's statement was quoted verbatim from arXiv and its hypotheses verified. The residual risk is (a) an undetected flaw in Talbot's uniqueness proof and (b) novelty, not correctness.
