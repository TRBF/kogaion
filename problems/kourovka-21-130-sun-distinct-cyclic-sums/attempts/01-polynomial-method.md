# Attempt: polynomial method (Combinatorial Nullstellensatz, coefficient formula, symmetry obstructions)

## Summary (3 lines)
Attempted: encode "cyclic ordering of A with distinct adjacent sums" as non-vanishing of an explicit integer polynomial and apply the Combinatorial Nullstellensatz over fields of odd characteristic. The coefficients are computed exactly with the Lason/Karasev–Petrov coefficient formula and CRT.
Proved: for every field F with char F != 2 and every 3 <= n <= 12, every n-subset A of F has a good cyclic ordering. So Sun/Kourovka 21.130 holds for all |A| <= 12 in every elementary abelian group Z_p^k with p odd, Z_p included. Also proved: structural lemmas explaining why the "obvious" coefficient vanishes (all even n, and n = p^k), and why the multiplicative (DKSS/Arsovski) encoding cannot work.
Verdict: PARTIAL. Only bounded n, only elementary abelian groups (fields). The coefficients show no closed form (large random-looking prime factors), so no uniform-in-n proof was found, and general odd-order abelian groups are out of reach of this encoding.

## Statement as attacked (verbatim)
Kourovka 21.130 (Z.-W. Sun): "Let G be a finite additive abelian group with |G| odd. Then any subset A of G with |A| = n > 2 can be written as {a_1, ..., a_n} in such a way that all the sums a_1+a_2, a_2+a_3, ..., a_{n-1}+a_n, a_n+a_1 are distinct."

Terminology: a cyclic ordering (a_1, ..., a_n) of A is **good** if those n sums are pairwise distinct.

## Argument

### 0. Tools

**Combinatorial Nullstellensatz (Alon 1999).** Let F be a field and f ∈ F[y_1..y_m] with deg f = Σ t_i, where the coefficient of ∏ y_i^{t_i} is nonzero. Then for any S_i ⊆ F with |S_i| > t_i there is s ∈ ∏ S_i with f(s) ≠ 0.

**Coefficient formula (Lason 2010; Karasev–Petrov 2012).** Let R be a commutative ring and f ∈ R[y_1..y_m] with deg f <= Σ t_i. Let C_i ⊆ R with |C_i| = t_i+1, where all differences of distinct elements of C_i are units. Put φ_i(z) = ∏_{c∈C_i}(z−c). Then
  [y^t] f = Σ_{c ∈ C_1×…×C_m} f(c) / ∏_i φ_i'(c_i).

*Proof.* Both sides are R-linear in f, so it suffices to take f = y^e with Σ e_i <= Σ t_i. The right-hand side then factors as ∏_i Σ_{c∈C_i} c^{e_i}/φ_i'(c). The univariate divided-difference identity gives Σ_{c∈C} c^e/φ'(c) = h_{e−t}(C), the complete homogeneous symmetric polynomial. This is 0 for e < t and 1 for e = t. It is a polynomial identity in Z[c_0..c_t][Δ^{-1}], so it holds in any commutative ring where the differences are invertible. Since Σ e_i <= Σ t_i, the product is nonzero only if e_i >= t_i for all i. That forces e = t, and then the product is 1, which matches the left-hand side. ∎

With C_i = {0,1,…,t_i} ⊆ Z we have φ_i'(c) = (−1)^{t_i−c} c!(t_i−c)!. So for f ∈ Z[y], [y^t]f is a finite rational sum of integers that is known a priori to be an integer, and it can be computed exactly.

### 1. The encodings

Write s_i = x_i + x_{i+1} (indices mod n), and V(z) = ∏_{i<j}(z_j − z_i).

**Observation 1 (adjacent sums are free).** If n >= 3 and the x_i are distinct, then s_{i+1} − s_i = x_{i+2} − x_i ≠ 0, since i+2 ≢ i (mod n). So only the n(n−3)/2 *non-adjacent* pairs {i,j} (j−i ≢ ±1 mod n) need a factor. Let NA be that set of pairs, each with i<j.

(a) Full symmetric encoding: P(x) = V(x)·V(s), deg n(n−1). The only admissible monomial with |A| = n is ∏ x_i^{n−1}. Write c_n for its coefficient.

(b) Reduced encoding ("cyc"): P'(x) = V(x)·∏_{(i,j)∈NA}(s_j − s_i). Its degree is <= C(n,2) + n(n−3)/2 = n(n−2). Admissible monomials have t_i <= n−1 and Σt_i = n(n−2).

(c) Pinned encoding ("cyc0"). Translating A by −a sends a good ordering to a good ordering, since every sum shifts by −2a. So we may assume 0 ∈ A, and we pin x_1 := 0. In variables y = (x_2, …, x_n) define
  Q(y) = V(y) · ∏_{(i,j)∈NA} (s_j − s_i)|_{x_1=0}.
The factors x_j − x_1 = y_j are dropped, because y_j will range over A∖{0}. Q is homogeneous of degree C(n−1,2) + n(n−3)/2 = n² − 3n + 1 = (n−1)(n−2) − 1. With S_i = A∖{0}, the Nullstellensatz allows t_i <= n−2. So the admissible monomials are exactly ∏ y_i^{n−2} / y_k for k = 2..n (one unit of slack).

**Lemma 1 (encoding is correct).** Let F be a field and A ⊆ F with |A| = n >= 3.
(b) If p' ∤ [x^t]P' for some admissible t (p' = char F, or char F = 0 and the coefficient ≠ 0), then A has a good cyclic ordering.
(c) If 0 ∈ A and [y^t]Q ≠ 0 in F for some admissible t, then A has a good cyclic ordering. Since we may translate, this covers every A.

*Proof of (c).* Since deg Q <= Σ t_i and the coefficient is nonzero, deg Q = Σ t_i. Apply the Nullstellensatz with S_i = A∖{0}, where |S_i| = n−1 > t_i. This gives y ∈ (A∖{0})^{n−1} with Q(y) ≠ 0. Then V(y) ≠ 0, so the y_i are n−1 distinct elements of the (n−1)-set A∖{0}. Hence (0, y_2, …, y_n) lists A, every non-adjacent pair of sums differs, and adjacent pairs differ by Observation 1.
*Proof of (b).* Same argument with S_i = A and |S_i| = n > t_i. ∎

The coefficients are integers that do not depend on F or A. So **one nonzero integer coefficient c_t settles every field whose characteristic does not divide c_t, simultaneously for all n-subsets.** Odd order enters only through the requirement char F ≠ 2, as §5 explains.

### 2. Why the symmetric coefficient fails (structural lemmas)

**Lemma 2 (reversal sign, full encoding).** Let ρ reverse the variables, (ρx)_i = x_{n+1−i}. Then P(ρx) = (−1)^{n−1}P(x). Hence **c_n = 0 for every even n**.
*Proof.* V(ρx) = (−1)^{C(n,2)}V(x). Next, s(ρx)_i = x_{n+1−i} + x_{n−i} = s_{n−i} (with s_0 = s_n). So s(ρx) is s with its coordinates permuted by τ: i ↦ n−i for i<n and n ↦ n. τ reverses 1..n−1, so sgn τ = (−1)^{C(n−1,2)} and V(s∘τ) = sgn(τ)V(s). The total sign is (−1)^{C(n,2)+C(n−1,2)} = (−1)^{(n−1)²} = (−1)^{n−1}. The monomial ∏x_i^{n−1} is ρ-invariant, so for even n, c = −c and hence c = 0 in Z. ∎

**Lemma 3 (translation kills c_n when n = |subgroup|).** If n = p^k with p an odd prime, then p | c_n.
*Proof.* Take a field F_q of characteristic p and an additive subgroup H ⊆ F_q with |H| = n. Apply the coefficient formula with all C_i = H, which is allowed because t_i + 1 = n. Then φ'(h) = ∏_{u∈H∖0} u =: κ ≠ 0 does not depend on h. So c_n ≡ κ^{−n} Σ_{x∈H^n} P(x) (mod p). P is invariant under diagonal translation x ↦ x + h·1, because both V(x) and V(s) are translation invariant. That action of H on H^n is free with orbits of size p^k, so the sum is ≡ 0. ∎
(Consistent with the data: 3 | 6 = c_3, 5 | 980 = c_5, 7 | c_7, 3^5 | c_9.)

**Lemma 4 (antisymmetry of the pinned coefficients).** Let ρ' reverse the cycle while fixing x_1, i.e. y_i ↦ y_{n+2−i}. Then Q∘ρ' = −Q for every n >= 4. Hence c_{ρ'(t)} = −c_t. In particular, for even n the "middle" monomial (deficit at position n/2+1) has coefficient 0.
*Proof.* The x-Vandermonde on n−1 variables gives the sign (−1)^{C(n−1,2)}. The new sums are s'_i = s_{n+1−i}, i.e. τ(i) = n+1−i, which maps NA to NA and reverses the order inside every pair. So each of the n(n−3)/2 factors changes sign. The total sign is (−1)^{C(n−1,2)+n(n−3)/2} = (−1)^{n²−3n+1} = −1, because n(n−3) is even. ∎

Conclusion of §2: the "natural" symmetric certificate (the analogue of the one used for Snevily/DKSS) is identically zero for all even n and divisible by p when n = p^k. A certificate has to break the dihedral and translation symmetry, which pinning x_1 (and using asymmetric monomials) does. For n = p prime the pinned coefficients are not ≡ 0 mod p (for example 17042 ≢ 0 mod 7).

### 3. Exact coefficient values

(Computed by `compute/poly/full_coeff.py`, `coeffs.py`, `coeffmod.c` + `driver.py`; independently re-verified, see "Computational evidence".)

Full symmetric c_n: c_3 = 6 = 2·3, c_4 = 0, c_5 = 980 = 2²·5·7², c_6 = 0, c_7 = 2292864 = 2⁷·3·7·853, c_8 = 0, c_9 = 87215071680 = 2⁶·3⁵·5·11·101963.
So the full encoding alone gives: n = 5 in every odd characteristic except 5 and 7; n = 7 except 3, 7, 853; n = 9 except 3, 5, 11, 101963.

Pinned Q, coefficient of ∏y^{n−2}/y_k (k = n, n−1, …, 2 listed left to right; antisymmetric by Lemma 4):
- n=4: −4, 0, 4
- n=5: 32, 24, −24, −32
- n=6: 520, 730, 0, −730, −520 (520 = 2³·5·13, 730 = 2·5·73: both divisible by 5)
- n=7: −17042 = −2·8521, −36058 = −2·11²·149, −16756 = −2²·59·71, and the negatives
- n=8: −1104264 = −2³3²7²313, −3409056 = −2⁵3²·7·19·89, −2501352 = −2³3²7²709, 0, … (all divisible by 3²·7)
- n=9: 137176976 = 2⁴·8573561, …, 229104212 = 2²·57276053, … (gcd 4)
- n=10: 30955393332 = 2²3²19²·67·73·487, 245676510948, 253828689882, 151934760144, 0, … (all divisible by 3)
- n=11: −11098103614834 = −2·17·31·193²·282679, …, −57741547347212 = −2²·19·759757201937, … (gcd 1)
- n=12: −2675124111304469 = −11²·51001·433490789, −293208158990595090 = −2·3·5·11·14341·61955900753, −381117960294483071 = −11·19·1021·1786024398139, −286808045286641461 = −11²·2370314423856541, −167036084528172288 = −2⁸·3·11·13²·116995643749, 0, then the negatives (gcd 11)

Empirical observation (not proved): for n = q+1 with q ∈ {5, 7, 9, 11} a prime power, p = char F_q divides every pinned coefficient (n = 6: 5; n = 8: 7; n = 10: 3; n = 12: 11). It fails for q = 3 (n = 4: coefficient 4). In each case the unpinned encoding P' supplies a monomial that avoids p.

### 4. Certificates: the main theorem

**Theorem A.** Let F be a field with char F ≠ 2 and 3 <= n <= 12. Then every A ⊆ F with |A| = n has a cyclic ordering whose n adjacent sums are pairwise distinct.

*Proof.* n = 3: if x_1+x_2 = x_2+x_3 then x_1 = x_3, so every ordering of 3 distinct elements is good. For 4 <= n <= 12, Lemma 1 applies once we show that for every odd prime p, and for characteristic 0, some admissible monomial has a coefficient not divisible by p (respectively nonzero). The table below gives, for each n, monomials whose coefficients have **no common odd prime factor**. Each coefficient is nonzero, which covers characteristic 0.

| n | encoding | exponent vector t | coefficient |
|---|---|---|---|
| 4 | cyc0 | (2,2,1) | −4 = −2² |
| 5 | cyc0 | (3,3,3,2) | 32 = 2⁵ |
| 6 | cyc0 | (4,4,4,4,3) | 520 = 2³·5·13 |
| 6 | cyc  | (5,5,4,2,5,3) | 476 = 2²·7·17 |
| 7 | cyc0 | (5,5,5,4,5,5) | −16756 = −2²·59·71 |
| 7 | cyc0 | (5,5,5,5,5,4) | −17042 = −2·8521 |
| 8 | cyc0 | (6,6,6,6,6,6,5) | −1104264 = −2³·3²·7²·313 |
| 8 | cyc  | (7,7,7,7,7,6,4,3) | 2270792 = 2³·17·59·283 |
| 9 | cyc0 | (7,7,7,7,7,7,7,6) | 137176976 = 2⁴·8573561 |
| 9 | cyc0 | (7,7,7,7,6,7,7,7) | 229104212 = 2²·57276053 |
| 10 | cyc0 | (8,8,8,8,8,8,8,8,7) | 30955393332 = 2²·3²·19²·67·73·487 |
| 10 | cyc  | (9,9,9,9,9,9,9,7,8,2) | 571397289503 (prime) |
| 11 | cyc0 | (9,9,9,9,9,9,9,9,9,8) | −11098103614834 = −2·17·31·193²·282679 |
| 11 | cyc0 | (9,9,9,9,9,8,9,9,9,9) | −57741547347212 = −2²·19·759757201937 |
| 12 | cyc0 | (10,10,10,10,10,10,10,10,10,10,9) | −2675124111304469 = −11²·51001·433490789 |
| 12 | cyc0 | (10,10,10,10,10,10,10,10,9,10,10) | −381117960294483071 = −11·19·1021·1786024398139 |
| 12 | cyc  | (11,11,11,11,11,11,11,11,11,11,9,1) | ≡ 3 (mod 11); exact value not computed |

("cyc0": variables y_2..y_n in order, x_1 = 0. "cyc": variables x_1..x_n of P'.) In each group of rows the odd parts have no common prime. For n = 12 the two cyc0 rows share only the prime 11, and the cyc row is nonzero mod 11 (computed in GF(121), since the grid needs 12 > 11 points). Its integer value is therefore nonzero, which is all that characteristic 0 needs; the cyc0 rows already cover characteristic 0. For example, for n = 8 the odd parts 3²·7²·313 and 17·59·283 share no prime. Given char F = p odd, pick a row with p ∤ coefficient and apply Lemma 1. ∎

**Corollary B.** Kourovka 21.130 holds whenever G is an elementary abelian p-group (p odd, G ≅ Z_p^k ≅ (F_{p^k}, +)) and |A| <= 12. In particular it holds for G = Z_p, every odd prime p, and |A| <= 12.
More generally, it holds for |A| <= 12 for every subset of any F_p-vector space (p odd) and of any torsion-free abelian group. The torsion-free case is already known. It reduces to characteristic 0 because a finite subset of a torsion-free group lives in some Z^d, and Z^d embeds additively in R.

**Corollary C (list version, free byproduct).** For each certificate row of type cyc0 with coefficient c and char F ∤ c, the conclusion is stronger. Let S_2, …, S_n ⊆ F∖{0} be arbitrary sets with |S_i| >= t_i + 1. Then there are pairwise distinct y_i ∈ S_i such that the cyclic sequence (0, y_2, …, y_n) has pairwise distinct adjacent sums. (Observation 1 needs 0 ∉ S_i, so that x_1 ≠ x_3 and x_{n−1} ≠ x_1.) The cyc rows give the analogous statement with no pinned vertex and arbitrary S_i ⊆ F.

**Corollary D (characteristic 2, side remark).** The certificates also decide characteristic 2 whenever some coefficient is odd. n = 11: −57741547347212 is even, but the n = 11 cyc0 coefficient 154629160807119 is odd. n = 10: 571397289503 (cyc) is odd. n = 12: −2675124111304469 (cyc0) is odd. So every 10-, 11- and 12-subset of any F_{2^k} (= Z_2^k) has a good cyclic ordering. For n = 4, 5, 6, 8, 9 every coefficient computed is even. This matches a brute-force search in Z_2^4 (`char2_check.py`), which finds bad n-subsets exactly for n ∈ {4,5,6,8,9} and none for n ∈ {7,10,11,12}. This is a good consistency check of the whole pipeline. For n = 7 all 1709 cyc coefficients are even although no bad 7-subset exists in Z_2^4. That is not a contradiction, since the Nullstellensatz is only sufficient. Larger Z_2^k were not searched.

### 5. Beyond fields: what the method can and cannot do for general odd-order G

**(i) Galois-ring version (proved, but weak).** The coefficient formula holds in any commutative ring when the grid differences are units (§0). Every finite abelian p-group embeds in a homocyclic group Z_{p^e}^r, which is the additive group of the Galois ring GR(p^e, r). So any odd-order G embeds additively into R = ∏_{p | |G|} GR(p^{e_p}, r_p). Applying Lemma 1 in R (the conclusion "Q(y) ≠ 0 in R" still forces every factor to be ≠ 0) gives the following.
**Proposition E.** Let G be a finite abelian group of odd order. Fix an additive embedding G ↪ R = ∏_{p | |G|} GR(p^{e_p}, r_p) as above. Let A ⊆ G with |A| = n, 3 <= n <= 12, be such that a − b ∈ R^× for all distinct a, b ∈ A. Then A has a good cyclic ordering. If every Sylow subgroup G_p is homocyclic (G_p ≅ Z_{p^e}^r = (GR(p^e,r),+)), the hypothesis is just: for each p | |G|, A maps injectively into G_p/pG_p.
*Proof.* Translate so that 0 ∈ A; translation preserves the unit-difference hypothesis. The unit-difference hypothesis is exactly what the coefficient formula (§0) needs for C_i = A∖{0}, with |C_i| = n−1 = t_i + 1 for t_i = n−2, and also for the smaller monomial exponent t_k = n−3. Since t_k + 1 = n−2 < n−1, there we use C_k = a subset of A∖{0} of size n−2, which also has unit differences. For n = 6, 8, 10, 12 we use the cyc rows with C_i ⊆ A of size t_i + 1 instead. Let m = exp(G) = ∏ p^{e_p}, which is also the characteristic of R. Pick any prime p | m. By §4 there is a certificate row with integer coefficient c, p ∤ c. Then c·1_R ≠ 0 (its p-component is nonzero in GR(p^{e_p}, r_p), because p ∤ c makes it a unit). The coefficient formula gives c·1_R = Σ_{y∈∏C_i} Q(y)/∏φ_i'(y_i), so Q(y) ≠ 0 for some y ∈ ∏C_i. Since Q(y) is a product, none of its factors is 0. As in Lemma 1, (0, y) is then a good cyclic ordering of A. For homocyclic G_p, a − b is a unit of GR(p^e, r) iff a − b ∉ pGR(p^e,r) = pG_p. ∎
(For non-homocyclic G_p the hypothesis depends on the embedding and is stronger than injectivity mod pG_p. I do not claim the weaker version.)
This only reaches "p-separated" sets, which have n <= p^{r} for each p. It does not reach, for example, A ⊆ pZ_{p²}, and that is exactly the non-field difficulty.

**(ii) Multiplicative (Dasgupta–Károlyi–Serra–Szegedy / Arsovski) encoding fails.** For cyclic G = Z_m (m odd), map a ↦ ω^a ∈ F_{2^s}^* or C^*. Sums become products and the polynomial is V(y)·∏_{NA}(y_j y_{j+1} − y_i y_{i+1}), of degree C(n,2) + n(n−3). The Nullstellensatz budget is n(n−1), so n <= 5 (with equality at n = 5). With x_1 pinned the degree is C(n−1,2) + n(n−3) > (n−1)(n−2) for n >= 4, so pinning does not help. At n = 5 the unique admissible coefficient (∏y^4) is **0** (computed, `mult5.py`). For even n there is also an a-priori reason: A = Z_n ⊆ Z_n (n even) has no good ordering, because the n sums would have to be all of Z_n, whose total is n/2, while the actual total is 2ΣA ≡ 0. Since μ_n ⊆ C, any nonzero integer coefficient would contradict this. So the Snevily-style multiplicative trick yields nothing here. The reason is that our constraint is quadratic in the multiplicative picture, while Snevily's (a_i + b_{π(i)}, with b fixed) is linear.

**(iii) Path version.** The path statement (n−1 sums a_1+a_2, …, a_{n−1}+a_n distinct) is implied by the cyclic one, so Theorem A gives it for n <= 12 in odd characteristic. Its own encoding (x_1 = 0 pinned at an endpoint, degree (n−2)², with n−2 units of slack) has many more admissible monomials, and small coefficients occur: ±1 at n = 6 (t = (3,4,3,3,3), (4,0,4,4,4)) and n = 7 (t = (4,2,4,5,5,5), (5,5,4,4,4,3)). But I found no family of monomials with a uniform closed form (`onezero.py`: coefficients with a single zero exponent are 0,2,−2 | 2,−4,−6,8 | 20,1,−50,−35,64 | …, with no pattern). **The general-n path version is NOT proved.**

## What was actually proved (precise)
1. (Theorem A) For every field F with char F ≠ 2 and every n with 3 <= n <= 12, every n-subset of F has a cyclic ordering with pairwise distinct adjacent sums. This gives Kourovka 21.130 for |A| <= 12 in all groups Z_p^k (p odd), in particular in all Z_p, and in all F_p-vector spaces. The proof is computer-assisted but fully certified: each certificate is an explicit integer coefficient, computed exactly by CRT under a rigorous size bound and re-verified by an independent implementation on a different grid: mod 2^61−1 in pure Python for n <= 11, and mod 13, 17, 19, 23 by the table-based GF(p²) code for the n = 11, 12 rows. The single exception is the n = 12 mod-11 row, which was computed only by `coeffgf.c`. That code was validated against known coefficients, including grids larger than p.
2. (Lemmas 2–4) Structural vanishing: the symmetric coefficient c_n is 0 for every even n, and p | c_n whenever n is a power of p. The pinned coefficients are antisymmetric under reversal.
3. (Prop. E) A Galois-ring extension to "unit-difference" (p-separated) subsets of general odd-order groups, for |A| <= 12.
4. (Corollary D) The same certificates give the characteristic-2 statement for n = 10, 11, 12.
5. Negative: the multiplicative DKSS/Arsovski encoding cannot prove anything for n >= 4. Lemmas 2–3 explain why the textbook Snevily-type certificate is useless.

Not proved: any statement for unbounded n. Nothing for non-elementary-abelian groups beyond Prop. E. Nothing for the path version for unbounded n.

## What blocks the rest
- **No closed form.** The certificate coefficients have large, irregular prime factors (8521; 8573561; 759757201937; the prime 571397289503). That strongly suggests no product formula of Dyson/Snevily type exists for these monomials, so a uniform-in-n nonvanishing argument would need a different idea. An example would be a clever choice of A (a geometric progression or a multiplicative coset in F_q) where the coefficient formula collapses to very few good orderings, letting one evaluate it in closed form mod p. I tried no such A systematically.
- **Cost.** Certifying n = 12 took 11 monomials × ~4·10^7 grid points × 9 CRT primes (about 1 hour on a loaded 16-core machine). n = 13 is about 12× more. This could be pushed to roughly n ≈ 13–14, but it never gives all n.
- **Characteristic p | c for every monomial.** For a fixed n there could in principle be an odd prime dividing *all* admissible coefficients. Then that characteristic would need a separate argument. For n <= 12 this does not happen.
- **Non-field groups.** Z_{p^e} (e >= 2) and mixed groups are not additive groups of fields. The ring version needs unit differences, so it covers only p-separated A. The multiplicative encoding is dead (§5(ii)). Arsovski's group-ring/character technique works for Snevily because the condition there is linear in the permutation. Ours is a rainbow Hamilton cycle condition, quadratic in the ordering.

## Useful lemmas (independently checkable, with proofs)
- **L0 (coefficient formula over commutative rings)**, §0. Full proof given.
- **L1 (adjacent sums free)**: distinct x and n >= 3 imply s_i ≠ s_{i+1}. One line.
- **L1' (translation pinning)**: WLOG 0 ∈ A and a_1 = 0. This reduces to n−1 variables over (A∖0), with degree exactly one below the Nullstellensatz budget (n−1)(n−2).
- **L2 (reversal sign)**: P∘ρ = (−1)^{n−1}P, so c_n = 0 for even n.
- **L3 (translation)**: p | c_n for n = p^k.
- **L4 (pinned antisymmetry)**: Q∘ρ' = −Q for all n >= 4.
- **Obstruction**: A = Z_n (n even) has no good ordering. So no polynomial certificate valid in characteristic 0 for the multiplicative picture can exist for even n. In the additive picture all certificates must be ≡ 0 mod 2 whenever some subset of some F_{2^k} is bad, which happens for n = 4, 5, 6, 8, 9.

## Computational evidence (files under `problems/kourovka-21-130-sun-distinct-cyclic-sums/compute/poly/`)
- `full_coeff.py`: exact c_n for the full encoding, n = 3..9.
- `coeffs.py`, `run_reduced.py`: exact pure-Python coefficient extraction (Fractions) for cyc0/cyc, n <= 8.
- `sympy_check.py`: symbolic expansion of Q for n = 4, 5, 6. Agrees with the grid formula.
- `coeffmod.c` (gcc -O3): coefficient mod a prime for the modes cyc0, cyc, path0. `driver.py MODE n [k]`: exact coefficients by CRT over ⌈(log₂ bound)/60⌉+2 primes > 2^61. The bound |coeff| <= (#grid points)·max|F| is rigorous because |φ'| >= 1. Results are in `res_<mode>_<n>.json`.
- `certificates.py`: selects the certificate rows of the table in §4.
- `verify_cert.py`: independent re-verification of every certificate mod 2^61−1 on a different, random grid (C_i = prefixes of random large integers). All rows n <= 10 and the first n = 11 row print OK (`log_verify11.txt`; the run was interrupted before the second n = 11 row, which `crosscheck_gf.sh` verifies instead).
- `char2_check.py`: brute force in Z_2^4, a consistency check of the evenness pattern.
- `mult5.py`: the multiplicative encoding coefficient for n = 5 is 0. Also: no bad 5-subsets in Z_m for even m <= 16.
- `onezero.py`: path-encoding coefficients with one zero exponent, n = 4..11 (no pattern).
- `log_cyc0_12.txt`, `res_cyc0_12.json`: exact n = 12 pinned coefficients (gcd 11).
- `coeffgf.c`: coefficients mod p computed in GF(p²), so grids may be larger than p. Validated against the known exact values (n = 5, 6, 8). `run12mod11.sh` → `log_cyc12_mod11.txt`: eight n = 12 unpinned coefficients mod 11 (values 3, 3, 4, 5, 4, 5, 4, 6, all nonzero). `crosscheck_gf.sh` → `log_crosscheck_gf.txt`: the n = 11, 12 certificates agree mod 13, 17, 19, 23.
- `driver_explicit.py`: exact CRT for explicit monomials (n = 12 unpinned exact run aborted as too slow; the mod-11 values are what the proof needs).
