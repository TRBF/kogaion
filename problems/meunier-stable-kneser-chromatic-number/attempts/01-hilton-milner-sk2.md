# Attempt: Hilton–Milner formula h_s(sk+2,k) = C(k+1,2) − 1, then counting

## Summary (3 lines)
Attempted: prove the Hilton–Milner number h_s(sk+2,k) = C(k+1,2) − 1 and then use the counting step (with the star-removal lemma) to get Meunier's conjecture at n = sk+2.
Proved: for s ≥ 3 and k ≥ 3, h_s(sk+2,k) = C(k+1,2) − 1. The upper bound is exactly the uniqueness part of Talbot's EKR theorem for separated sets (J. London Math. Soc. 2003, Thm 3); the lower bound is an explicit construction. Hence **χ(KG_s(sk+2,k)) = s+2 for every s ≥ 3, k ≥ 2 with 2s > k² − k − 4**. This settles infinitely many cases that were open: every odd s ≥ 5 with 3 ≤ k and k² − k − 4 < 2s, e.g. s=5,7: k ≤ 4; s=9..13: k ≤ 5; s=15..19: k ≤ 6.
Verdict: FULL PROOF CLAIMED for the stated sub-family (s ≥ 3, n = sk+2, 2s > k²−k−4). It relies on Talbot's published uniqueness theorem, which I did not re-prove; that theorem is corroborated by exact computation for 28+ parameter pairs. PARTIAL with respect to the whole conjecture.

## Statement as attacked (verbatim)
"We define generalized Kneser graph KG_s(n,k) by its vertex set containing every size-k subset K ⊂ [n] with s ≤ |i−j| ≤ n−s (∀ i,j ∈ K), and its edge set containing every disjoint pair. Is it true that for n > sk, the chromatic number χ(KG_s(n,k)) = n − sk + s?"

Attacked sub-case: n = sk+2, so the target value is n − sk + s = s+2.

## Notation
- Z_n = {0,…,n−1} with cyclic order. For K ⊂ Z_n, the condition s ≤ |i−j| ≤ n−s for all distinct i,j ∈ K says exactly that the cyclic distance min(|i−j|, n−|i−j|) is ≥ s. If K = {x_1 < … < x_k}, this is the same as requiring every cyclic gap g_i = x_{i+1} − x_i (where x_{k+1} = x_1 + n) to be ≥ s. The gaps sum to n.
- V = V(KG_s(n,k)). St(p) = {K ∈ V : p ∈ K} is the star of the point p.
- A family F ⊆ V is *intersecting* if every two members meet. The independent sets of KG_s(n,k) are exactly the intersecting families, so every colour class of a proper colouring is intersecting.
- h_s(n,k) is the maximum size of an intersecting F ⊆ V that is contained in no star, i.e. ∩F = ∅ (h = 0 if no such F exists).
- Talbot's notation: [n]_κ^{(r)} is the set of r-subsets {a_1<…<a_r} of [n] with a_{i+1} − a_i > κ cyclically ("κ-separated"). So **s-stable = (s−1)-separated**: V(KG_s(n,k)) = [n]_{s−1}^{(k)}.

## Argument

### Step 1. Structure of V at n = sk+2
Let K ∈ V have gaps g_1..g_k. Each g_i ≥ s and Σ g_i = sk+2, so the excess vector (g_i − s) is nonnegative with sum 2. Either one gap is s+2 and the rest are s (type A), or two gaps are s+1 and the rest are s (type B).

**Parametrisation.** For b ∈ Z_n and a nondecreasing ε = (ε_0,…,ε_{k−1}) ∈ {0,1,2}^k with ε_0 = 0, set K(b,ε) = {b + ts + ε_t : 0 ≤ t ≤ k−1}.
- Consecutive gaps are s + ε_{t+1} − ε_t ≥ s, and the wrap gap is s + 2 − ε_{k−1} ≥ s. So K(b,ε) ∈ V, and its k elements are distinct.
- Conversely, take K ∈ V and any b ∈ K. List K cyclically from b: b = x_0, x_1, …, x_{k−1}. Put ε_t = x_t − b − ts, which is the sum of the first t excesses. Then ε is nondecreasing, ε_0 = 0 and ε_{k−1} ≤ 2.
- So K ↦ (choice of b ∈ K) gives exactly k pairs (b,ε) per vertex, and the pairs with b = p are in bijection with St(p).

The number of nondecreasing ε ∈ {0,1,2}^k with ε_0 = 0 is C(k+1,2): choose 1 ≤ i ≤ j ≤ k, the first index with ε ≥ 1 and the first index with ε = 2 (k meaning "none"). Hence
  |St(p)| = C(k+1,2) for every p,  and  |V| = n·C(k+1,2)/k = (sk+2)(k+1)/2.

Named vertices:
- A(b) = {b + ts} (ε ≡ 0).
- B(b,m) = {b,…,b+(m−1)s, b+ms+1, …, b+(k−1)s+1} for 1 ≤ m ≤ k−1.

(Computationally checked for 3 ≤ s ≤ 11, 2 ≤ k ≤ 7 whenever C(n,k) ≤ 3·10⁶: compute/hm_proof/check_all.py.)

### Step 2. The upper bound h_s(sk+2,k) ≤ C(k+1,2) − 1 (s ≥ 3)

**Theorem (Talbot 2003, J. London Math. Soc. (2) 68, 37–51, Theorem 3; arXiv math/0211314).** Let κ ≥ 2, r ≥ 1, n ≥ (κ+1)r, and let A ⊆ [n]_κ^{(r)} be intersecting. Then |A| ≤ |A*_1| = C(n−κr−1, r−1), where A*_1 = {A ∈ [n]_κ^{(r)} : 1 ∈ A}. Moreover A*_1 is the unique extremal family up to isomorphism.

*Hypotheses for us.* Take κ = s−1, r = k, n = sk+2.
- κ ≥ 2 ⇔ s ≥ 3.
- n = sk+2 ≥ (κ+1)r = sk holds.
- The star size is C(n − (s−1)k − 1, k−1) = C(k+1, k−1) = C(k+1,2), which matches Step 1.

*Consequence.* Let F be an intersecting family with |F| ≥ C(k+1,2). By the bound, |F| = C(k+1,2), so F is extremal. By uniqueness, F is the image of a star under an isomorphism.
- If "isomorphism" means a symmetry of the cycle (rotation or reflection), the image of a star is a star.
- If it means an abstract isomorphism of set systems (a bijection of ground sets carrying one family onto the other), then F still has a point common to all members, because A*_1 has one.

Either way ∩F ≠ ∅. Therefore every intersecting family contained in no star has size ≤ C(k+1,2) − 1:

  **h_s(sk+2,k) ≤ C(k+1,2) − 1 for all s ≥ 3, k ≥ 1.**

*Remarks on reliance.*
1. Talbot's uniqueness argument (Lemmas 11, 12 and the end of the proof of Theorem 3) is refereed, but parts are terse. For example, the final sub-case of Lemma 11 says "we construct B from C by shifting … until we obtain a set … disjoint from A". I did **not** re-verify Talbot's proof line by line. **[GAP-lite: dependence on a published theorem, not independently re-proved here.]** Exact computation agrees with it in every case tested (see "Computational evidence").
2. For κ = 1 (s = 2) uniqueness genuinely fails at n = 2r+2 = sk+2 (Talbot's Theorem 2 lists other extremal families). So s ≥ 3 is necessary for this step. The case s = 2 is Schrijver's theorem anyway.
3. Borg–Feghali (arXiv 2008.02342) give a simple proof of the bound only, not of uniqueness.

### Step 3. Lower bound h_s(sk+2,k) ≥ C(k+1,2) − 1 (s ≥ 3, k ≥ 3); not needed for the theorem
Let p = 0, and let K = {1 + ts + [t = k−1] : 0 ≤ t ≤ k−1} = B(1, k−1). Its gaps are s,…,s, s+1 and a wrap gap of s+1, so K ∈ V, and 0 ∉ K.

Let L = K(0,ε) ∈ St(0). All elements of L and K lie in [0, (k−1)s+2] ⊂ [0, n−1], so they are equal in Z_n iff equal as integers. Compare L_t' = t's + ε_{t'} with K_t = ts + 1 + [t=k−1]:
- If t ≠ t', then |(t'−t)s + ε_{t'} − 1 − [t=k−1]| ≥ s − 2 > 0, because s ≥ 3 and the correction term lies in [−2, 2].
- So L ∩ K ≠ ∅ iff ε_t = 1 + [t = k−1] for some t, that is, iff ε_t = 1 for some t ≤ k−2 or ε_{k−1} = 2.
- Hence L ∩ K = ∅ iff ε_{k−1} ≤ 1 and ε_t ∈ {0,2} for t ≤ k−2. By monotonicity this means ε_t = 0 for all t ≤ k−2 and ε_{k−1} ∈ {0,1}.
- So exactly two members of St(0) are disjoint from K: A(0) and B(0,k−1).

Put H = (St(0) \ {A(0), B(0,k−1)}) ∪ {K}. Then |H| = C(k+1,2) − 1, and H is intersecting.

H has no common point:
- Let L1 = K(0,(0,…,0,2)) = {0, s, …, (k−2)s, (k−1)s+2} and L2 = K(0,(0,1,…,1)) = {0, s+1, …, (k−1)s+1}.
- For k ≥ 3 both differ from A(0) and B(0,k−1), so both are in H.
- L1 ∩ L2 = {0}: a common nonzero element would force ts − t's = ±1 or (k−1−t')s = −1, both impossible for s ≥ 2.
- So any common point of H is 0, but 0 ∉ K.

Hence h_s(sk+2,k) ≥ C(k+1,2) − 1. With Step 2, **h_s(sk+2,k) = C(k+1,2) − 1 = (k−1)(k+2)/2 for all s ≥ 3, k ≥ 3.** (Construction checked by computer: check_all.py.)

### Step 4. χ(KG_s(sk+1,k)) = s+1 for s ≥ 3 (Meunier's base case; self-contained proof)
Let N = sk+1. A vertex has gaps that are all s except one gap of s+1, so V(KG_s(N,k)) = {K_b = {b + ts : 0 ≤ t ≤ k−1} : b ∈ Z_N}. These are N distinct sets: K_b determines b as the element following its unique gap of s+1.

Intersection condition:
- K_b ∩ K_{b'} ≠ ∅ iff b' − b ≡ (i−j)s for some i, j ∈ [0,k−1].
- Since sk ≡ −1 (mod N), s is invertible. Write b = s·a.
- Then the condition becomes a' − a ≡ t with |t| ≤ k−1.
- So KG_s(N,k) is the circulant on Z_N in which a ~ a' iff the cyclic distance d(a,a') ≥ k. (Checked by computer.)

Bound on independent sets. Let S be independent, so its points are pairwise at cyclic distance ≤ k−1. Fix x ∈ S; every point of S lies in [x−(k−1), x+(k−1)]. Let y = x + α and z = x − β be the extreme points of S in this window, with 0 ≤ α, β ≤ k−1. Then d(y,z) = min(α+β, N−α−β) ≤ k−1.
- The option N − α − β ≤ k−1 would force N ≤ 3k−3, which is false since N = sk+1 ≥ 3k+1.
- So α + β ≤ k−1, and S lies in an arc of ≤ k consecutive points. Hence α(KG_s(N,k)) ≤ k.

Therefore χ ≥ N/k > s, so χ ≥ s+1. The colouring a ↦ min(⌊a/k⌋, s) shows χ ≤ s+1: classes of k consecutive points, plus the last class {sk}. So χ(KG_s(sk+1,k)) = s+1.

### Step 5. Star-removal lemma (re-proved)
**Lemma.** Let s ≥ 3, k ≥ 2, n = sk+2. In every proper (s+1)-colouring of KG_s(n,k), no colour class is contained in a star; in particular no colour class is empty.

*Proof.* Fix p ∈ Z_n. Let ι : Z_{n−1} → Z_n \ {p}, j ↦ p+1+j, which is a bijection preserving cyclic order.

If K ⊂ Z_{n−1} is s-stable, then the cyclic gaps of ι(K) in Z_n equal those of K in Z_{n−1}, except that the gap of K that straddles the seam (between n−2 and 0) grows by 1. So all gaps are still ≥ s and ι(K) ∈ V \ St(p). Since ι is injective, K ∩ K' = ∅ ⇔ ι(K) ∩ ι(K') = ∅. So ι embeds KG_s(n−1,k) as an induced subgraph of KG_s(n,k)[V \ St(p)].

Suppose some colour class C ⊆ St(p); an empty class counts. Then the other s colours properly colour V \ St(p), and hence colour a copy of KG_s(sk+1,k). This contradicts Step 4. ∎

### Step 6. Counting, and the theorem
**Theorem.** Let s ≥ 3, k ≥ 2, n = sk+2, and 2s > k² − k − 4. Then χ(KG_s(n,k)) = s+2 = n − sk + s.

*Upper bound (standard).* Label the points 1..n and colour K by min(min K, s+2).
- For i ≤ s+1, class i lies in St(i), so it is intersecting.
- Class s+2 consists of the sets K ⊆ {s+2,…,sk+2}. The elements satisfy x_{t+1} − x_t ≥ s inside an interval with sk+2 − (s+2) = s(k−1) steps. This forces K = {s+2, 2s+2, …, sk+2}, a single set.

*Lower bound.* Suppose there were a proper (s+1)-colouring with classes C_1..C_{s+1}.
- Each C_i is intersecting, since it is an independent set.
- By Step 5, no C_i lies in a star.
- By Step 2 (for k ≥ 2; Talbot's theorem holds for all r ≥ 1), |C_i| ≤ C(k+1,2) − 1.
- Hence (sk+2)(k+1)/2 = |V| = Σ|C_i| ≤ (s+1)(C(k+1,2) − 1).

Multiplying by 2, this reads (sk+2)(k+1) ≤ (s+1)(k²+k−2). Expanding:
- left side = sk² + sk + 2k + 2;
- right side = sk² + sk − 2s + k² + k − 2.

So the inequality is equivalent to 2s ≤ k² − k − 4, which contradicts the hypothesis. Hence χ ≥ s+2. ∎

*Range of the theorem.*

| k | condition |
|---|---|
| 2 | all s ≥ 3 |
| 3 | all s ≥ 3 |
| 4 | s ≥ 5 |
| 5 | s ≥ 9 |
| 6 | s ≥ 14 |
| 7 | s ≥ 20 |
| 8 | s ≥ 27 |

In general the condition is s ≥ ⌊(k²−k−4)/2⌋ + 1, which is roughly k ≤ (1 + √(8s+17))/2.

*New cases relative to lit_check.md.*
- lit_check lists n = sk+2 as open for every odd s ≥ 5 and k ≥ 3 (open even granting Jonsson's unrefereed manuscript).
- Even s is Chen 2015. k = 2 is Daneshpajouh–Meunier–Mizrahi. (s,k) = (3,3) is Chen–Parker–Zerbib.
- The new cases are therefore: all odd s ≥ 5 and all 3 ≤ k with k² − k − 4 < 2s, at n = sk+2. That is (5,3),(5,4),(7,3),(7,4),(9,3..5),(11,3..5),(13,3..5),(15,3..6),… — an infinite family, with every k ≥ 3 eventually covered.
- The previously computer-settled instances (s ∈ {5,7,9,11,13}, k ∈ {3..6}, n = sk+2, from compute/report.md) that fall in this range now get a uniform human proof.
- Instances in the SAT list but outside the range, such as (5,5), (5,6), (7,5) and (13,6), are not covered by this theorem.

## What was actually proved (precise)
1. For s ≥ 3, k ≥ 3: h_s(sk+2,k) = C(k+1,2) − 1. The upper bound is Talbot's uniqueness theorem specialised to κ = s−1, r = k, n = sk+2; the lower bound is an explicit construction with a full proof (Step 3). For k = 2 the upper bound C(3,2) − 1 = 2 also holds (in fact h = 0 by computation).
2. Meunier's conjecture holds at n = sk+2 for all s ≥ 3, k ≥ 2 with 2s > k² − k − 4. This is conditional only on Talbot 2003 Theorem 3 (published, refereed); everything else is proved here.
3. The refined counting, in which each colour class must meet every embedded copy E_p of KG_s(sk+1,k) and not merely avoid lying in a star, gives no improvement. The maximum h' of such families equals h in every case computed (hprime.py), so the condition 2s > k²−k−4 is the limit of the counting method at n = sk+2.

## What blocks the rest
- For k² − k − 4 ≥ 2s (for example s = 3 with k ≥ 4, s = 5 with k ≥ 5, s = 7 with k ≥ 5), counting fails *intrinsically*. The bound h = C(k+1,2) − 1 is exact, and (s+1)h ≥ |V|. Since h' = h, the classes may each be of almost-star size, so a proof needs a global or topological argument, not a sharper Hilton–Milner bound.
- n ≥ sk+3 needs h_s(sk+e,k) for e ≥ 3. The data suggest h stabilises in s below lim |V|/c, but no Talbot-type uniqueness gives this directly: there h < star − 1 is needed, i.e. a genuine Hilton–Milner stability gap. Not attempted.
- Independence from Talbot: I tried a self-contained Katona-type proof via a "movie" (a cyclic sequence of nk vertices moving one element at a time, covering type B twice and type A once), together with the circular-clique structure of the type-A vertices for odd s. If the movie lemma holds with uniqueness, averaging gives 2|F| ≤ k² + k, i.e. EKR with uniqueness, for odd s. Computation confirms the movie's maximum intersecting position-set has size exactly k² for (s,k) ∈ {(3,3),(5,3),(5,4),(7,4),(7,5)}. I did **not** prove the movie lemma. **[GAP for the self-contained route only; the main theorem uses Talbot.]**

## Useful lemmas (independently checkable, with proofs)
- **L1 (parametrisation).** Every K ∈ V(KG_s(sk+2,k)) equals K(b,ε) for exactly k pairs (b,ε), one for each b ∈ K. Hence |St(p)| = C(k+1,2) and |V| = (sk+2)(k+1)/2. Proof in Step 1.
- **L2.** KG_s(sk+1,k) ≅ the circular complete graph K_{(sk+1)/k} via b = s·a; it has α = k for s ≥ 3 and χ = s+1. Proof in Step 4.
- **L3 (star removal).** Proof in Step 5.
- **L4 (HM construction).** Fix p and K = B(p+1,k−1). Exactly two members of St(p) are disjoint from K, namely A(p) and B(p,k−1), and (St(p) \ {A(p),B(p,k−1)}) ∪ {K} is a non-star intersecting family. Proof in Step 3.
- **L5 (arithmetic).** (s+1)(C(k+1,2) − 1) < (sk+2)(k+1)/2 ⇔ 2s > k² − k − 4.

## Computational evidence
All files are in /data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/compute/hm_proof/.
- check_all.py checks L1, L2 and L4 for 3 ≤ s ≤ 11, 2 ≤ k ≤ 7 (where enumeration is feasible) and prints the range table. Output: "all checks passed".
- hprime.py computes, by exact CP-SAT optimisation, h (non-star intersecting) and h' (intersecting and meeting every E_p). Results:
  - Here (hprime_out.txt): h = h' = C(k+1,2) − 1 for (3,3),(5,3),(3,4),(5,4),(7,4),(3,5),(5,5),(7,5),(9,5),(5,6),(11,3),(11,4),(11,5),(13,5),(14,6). (14,6) is the first k=6 case in the theorem's range, and there h = 20 = ⌊(|V|−1)/(s+1)⌋ exactly. (4,4) and (6,5) also give h = h' = C(k+1,2) − 1 (hprime_out.txt).
  - Together with the earlier table compute/hm_table_e2.txt (h = C(k+1,2) − 1 OPTIMAL for all s = 3..9, k = 3..7), this corroborates Talbot's uniqueness at n = sk+2 for 35+ (s,k) pairs.
- movie.py checks the movie construction: the max intersecting position-set equals k² in all tested cases.
- talbot.pdf / talbot.txt and simple.pdf / simple.txt are local copies of Talbot's arXiv paper and the Borg–Feghali paper.
