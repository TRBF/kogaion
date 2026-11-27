# Attempt: induction on |A| (insertion), small-n base cases, explicit constructions

## Summary (3 lines)
Attempted: an insertion induction on |A|, rigorous small-n cases, and explicit constructions (APs, cosets, rectifiable sets, few-collision sets).
Proved: the conjecture for every odd-order abelian G when |A| ≤ 5 (by hand) and when |A| ∈ {6, 7} (computer-assisted certificate covering all odd-order groups at once); for every arithmetic progression A (explicit orderings for all n); for every coset of a subgroup (self-contained product construction); for A ⊂ Z_p with 4^{|A|−1} < p (rectification plus zigzag); and for A with fewer than (n−1)(n−2)/4 nontrivial additive quadruples. Also proved an obstruction: cosets of subgroups of order n are never reachable by single-element insertion, so the plain insertion induction cannot work as stated.
Verdict: PARTIAL.

## Statement as attacked (verbatim)
Kourovka 21.130 (Z.-W. Sun): "Let G be a finite additive abelian group with |G| odd. Then any subset A of G with |A| = n > 2 can be written as {a_1,…,a_n} in such a way that all the sums a_1+a_2, a_2+a_3, …, a_{n−1}+a_n, a_n+a_1 are distinct."

Terminology: a *good cycle* of A is a cyclic ordering with the n adjacent sums pairwise distinct. Colour each edge ab of K_A by a+b. A good cycle is a rainbow Hamilton cycle.

## Argument

### 0. Basic facts (|G| odd throughout)
- (F1) a+b = a+c ⇒ b = c. So adjacent edges of a cycle never collide. A cycle is bad iff two **disjoint** edges ab, cd have a+b = c+d. Each colour class is a matching.
- (F2) Since |G| is odd, x ↦ 2x is an automorphism, and 2^k y = 0 ⇒ y = 0.
- (F3) Invariance. If C is good for A, then C+t is good for A+t (all sums shift by 2t), and σ(C) is good for σ(A) for any automorphism σ. More generally, let φ: A → H be injective with a+b = c+d ⇒ φ(a)+φ(b) = φ(c)+φ(d) (an injective Freiman 2-homomorphism). If φ(C) is good in H, then C is good in G.
- (F4) The odd-order hypothesis is needed. In Z_2^2, A = G gives a+b+c+d = 0 for any 4-cycle, so opposite edges always collide.

### 1. n = 3
The sums are a+b, b+c, c+a. Any two of them share an element, so by (F1) they are distinct. **Proved.** (Only cancellation is used here, not odd order.)

### 2. n = 4
K_4 has three perfect matchings: M1 = {ab, cd}, M2 = {ac, bd}, M3 = {ad, bc}. Each Hamilton 4-cycle is the union of two of them, and its two pairs of opposite edges are exactly those two matchings. Call a matching *bad* if both its edges have the same sum. By (F1), a 4-cycle is good iff neither of its two matchings is bad.

Claim: at most one matching is bad. Suppose a+b = c+d and a+c = b+d. Subtracting gives b−c = c−b, so 2(b−c) = 0, so b = c by (F2), a contradiction. The other pairs of matchings are handled the same way by symmetry. Hence at least two matchings are good, and their union is a good cycle. **Proved for all odd-order G.** (In Z_2^2 all three matchings are bad.)

### 3. n = 5 (by hand)
Write A = {a_1..a_5}. For v ∈ A let Q_v = A∖{v}. By §2, Q_v has at most one bad perfect matching. Call it M_v if it exists, and let k be the number of v for which it does. K_5 has 12 Hamilton cycles.

- (a) A cycle C is bad iff C ⊇ M_v for some v. Proof: a collision is a pair of disjoint same-sum edges. Those two edges span a 4-set Q_v and form its bad matching, which is unique. The converse is immediate.
- (b) Exactly 4 Hamilton cycles contain a given 2-matching {ab, cd}. Let e be the fifth vertex. Then e is adjacent to one endpoint of ab (2 choices) and one endpoint of cd (2 choices), and these choices determine the cycle.
- (c) If v ≠ w and both M_v and M_w exist, then they are edge-disjoint. A shared edge would put three edges into one colour class, but a colour class is a matching and K_5 has no matching with 3 edges. The union M_v ∪ M_w has 4 edges: v has degree 1 (it lies in Q_w but not Q_v), w has degree 1, and the other three vertices have degree 2. The edge vw is not in the union, since M_v avoids v and M_w avoids w. So the union is a Hamilton path from v to w, and exactly one Hamilton cycle (the path plus vw) contains both.
- (d) No cycle contains three distinct M's. They are pairwise edge-disjoint by (c), so that would need 6 edges.

Let B_v be the set of cycles containing M_v. By (c) and (d), inclusion–exclusion is exact:
|∪ B_v| = 4k − C(k,2), which is at most 10 for 0 ≤ k ≤ 5 (the values are 0, 4, 7, 9, 10, 10).
So at least 12 − 10 = 2 of the 12 cycles are good. **Proved for all odd-order G.** The bound is sharp: the computer finds a pattern (e.g. A = Z_5) with exactly 2 good cycles.

### 4. n = 6 and n = 7 (computer-assisted, valid for ALL odd-order abelian G)
**Reduction.** Given A = {a_1..a_n} ⊂ G, let P_A = {r ∈ Z^n : Σ r_i a_i = 0}. Then:
- (i) P_A is closed under Z[1/2]-span: if 2^k r ∈ span_Z(P_A) then Σ r_i a_i = 0 by (F2).
- (ii) e_i − e_j ∉ P_A, since the a_i are distinct.

An *edge-pair relation* is a vector e_a+e_b−e_c−e_d with {a,b} ∩ {c,d} = ∅. A cycle is bad iff it contains disjoint edges ab, cd whose relation lies in P_A. Let S_A = P_A ∩ {edge-pair relations}. Then S_A is "closed", meaning every edge-pair relation in span_{Z[1/2]}(S_A) is in S_A, and "consistent", meaning no e_i − e_j lies in span_{Z[1/2]}(S_A).

It therefore suffices to show that **every closed consistent S admits a Hamilton cycle containing no relation of S**. No realizability question arises, because every actual A produces such an S.

**Enumeration.** We use an include/exclude DFS over the edge-pair relations. Including a relation adds its whole Z[1/2]-closure, and branches that would force an excluded relation or an e_i − e_j are discarded. Membership in the Z[1/2]-span is tested exactly: take an integer echelon basis, solve for the unique rational coefficients, and require every denominator to be a power of 2.

Results (`patterns.py`; C port `patterns.c`, which gives identical counts for n = 4, 5, 6):

| n | relations | Hamilton cycles | closed consistent patterns | patterns with no good cycle |
|---|---|---|---|---|
| 4 | 3 | 3 | 4 | 0 (min #good = 1) |
| 5 | 15 | 12 | 162 | 0 (min #good = 2) |
| 6 | 45 | 60 | 8,901 | 0 (min #good = **1**) |
| 7 | 105 | 360 | 942,909 | 0 |

**Sanity check** (`sanity_Zclosure.py`). If closure is taken over Z instead of Z[1/2] (allowing 2-torsion), n = 4 fails as it should. The Z_2^2 pattern with all three matchings bad appears.

**Conclusion.** The conjecture holds for |A| ∈ {6, 7} in every odd-order abelian group. The n = 6 bound is tight: there is a closed pattern with exactly one good cycle. **[GAP: computer-assisted.]** The proof is an exact integer/rational computation, not floating point. It is independently checkable by re-running `patterns.c` or `patterns.py`. It has not been formally verified.

n = 8 (210 relations, 2520 cycles) was not attempted. Extrapolating the counts (×~100 per step) puts it at about 10^8 patterns, which is feasible in C with a few CPU-hours plus symmetry reduction.

### 5. Arithmetic progressions (all n, all odd G)
Let A = {a + i d : 0 ≤ i < n} with the elements distinct. Then ord(d) = m is odd and m ≥ n. The map i ↦ a + i d from Z_m is injective, and a_i + a_j = 2a + (i+j)d. So A is good iff {0..n−1} ⊂ Z_m has a cyclic order whose integer sums are distinct mod m.

**Criterion.** For an ordering of {0..n−1}, the integer sums lie in [1, 2n−3]. Two distinct ones coincide mod an odd m ≥ n iff they differ by exactly m, since the difference is ≤ 2n−4 < 2m. Such a pair has opposite parities. Let O be the odd sums and E the even sums. Then **the ordering is good for every odd m ≥ n iff the integer sums are distinct and |o − e| ≤ n−1 for all o ∈ O, e ∈ E.**

- **n odd.** Use the natural order 0, 1, …, n−1. The sums are O = {1, 3, …, 2n−3} and E = {n−1}, all distinct. Also |o − (n−1)| ≤ n−2. ✓
- **n even.** Use a recursive family C_n with three invariants: (I1) E = {2, 4, …, 2n−4}; (I2) O = {n−3, n+1}; (I3) C_n contains the edges {0, n−2} and {1, n−1}.
  - Base case: C_4 = (0, 2, 3, 1) has sums 2, 5, 4, 1. ✓
  - Step N → n = N+2: add 1 to every label of C_N. This makes the sums E+2 = {4..2n−6} and O+2 = {n−3, n+1}, and by (I3) the edges {1, n−3} and {2, n−2} are present. Insert 0 into edge {2, n−2} and n−1 into edge {1, n−3}. This removes the sums n and n−2 and adds 2, n−2, n, 2n−4. The new E is {2..2n−4} and O is unchanged. The new edges {0, n−2} and {1, n−1} restore (I3).
  - All sums are distinct, because E consists of distinct evens and O of distinct odds. Every o ∈ O and e ∈ E satisfy |o − e| ≤ max(n+1−2, 2n−4−(n−3)) = n−1. ✓

  Example: C_10 = (3, 1, 9, 7, 5, 6, 8, 0, 2, 4).

**Proved** for every AP in every odd-order abelian group. `ap_verify.py` checks n ≤ 120 and every odd m in [n, 2n+1].

(Earlier candidates fail: the zigzag order and the natural order fail for some m when n is even. The reason is the criterion above.)

### 6. Subgroups and cosets
- **Lemma (harmonious product).** Let H have a good ordering h_0..h_{p−1} of all of H, and let K have one, k_0..k_{q−1}, with |K| odd. Order H × K row by row: (h_0, k_0), …, (h_{p−1}, k_0), (h_0, k_1), …, (h_{p−1}, k_{q−1}). The within-row sums are (s_i, 2k_j) with s_i = h_i + h_{i+1}, for 0 ≤ i ≤ p−2. The row-transition sums, including the wrap from the last row to the first, are (s_{p−1}, t_j) with t_j = k_j + k_{j+1}. These are all distinct:
  - the s_i are distinct, the 2k_j are distinct (q is odd), and the t_j are distinct;
  - the transition sums differ from the within-row sums in the first coordinate.
- Z_m with m odd: the order 0, 1, …, m−1 has sums 2i+1 (mod m, including the wrap), which are distinct.
- By the structure theorem, every odd-order abelian group therefore has a good ordering of all its elements. This agrees with Beals–Gallian–Headley–Jungreis 1991 for the odd case.
- A coset a + H follows by translation (F3).

**Proved** for A = any coset of any subgroup (`product_and_zigzag.py` checks several products). The case A = G∖{a} is cited from BGHJ (see lit_check) and was not re-proved.

### 7. Torsion-free model, midpoints, and rectification
- **Zigzag lemma (ordered groups).** If a_1 < … < a_n in an ordered abelian group, the order a_1, a_3, a_5, …, (even indices descending), …, a_4, a_2 is good. Its edges are a_1a_2, the edges a_ia_{i+2}, and a_{n−1}a_n, with sums a_1+a_2 < a_1+a_3 < a_2+a_4 < … < a_{n−2}+a_n < a_{n−1}+a_n. The inequalities hold because a_i + a_{i+2} < a_{i+1} + a_{i+3}.
- Midpoint view: since 2 is invertible, distinct sums is equivalent to distinct midpoints (a+b)/2. In Z_p the zigzag fails only through "wrap-around": two integer sums differing by exactly p.
- **Rectification (G = Z_p).** Suppose p > 4^{n−1} and WLOG 0 ∈ A. Apply pigeonhole to the p vectors ({λa/p})_{a∈A∖0} ∈ [0,1)^{n−1}, split into 4^{n−1} boxes of side 1/4. This gives μ ≢ 0 with μa ≡ r_a (mod p) and |r_a| < p/4 for all a. Since μ is invertible mod p, a ↦ r_a is injective. Also, a+b = c+d ⇒ r_a + r_b ≡ r_c + r_d with |difference| < p ⇒ equality in Z. By (F3) and the zigzag lemma, **the conjecture holds for A ⊂ Z_p with |A| < 1 + log_4 p.**
- This fails for general cyclic Z_m: μ need not be a unit there, so the map need not be injective. [GAP for non-prime groups.]
- Empirical: "some affine image plus sorted zigzag" is good for most subsets of Z_p, but not all. In Z_11 there are 45 failures among 1002 subsets containing 0, e.g. Z_11∖{1, 2}. So it is not a universal strategy.

### 8. Few collisions (probabilistic/union bound)
Let Q(A) be the number of unordered pairs of disjoint edges {ab, cd} with a+b = c+d.
- Each such pair lies in exactly 2(n−3)! of the (n−1)!/2 Hamilton cycles: contract the two edges into blocks, count (n−3)!/2 cyclic arrangements, and multiply by 2² orientations.
- So if Q(A) < (n−1)(n−2)/4, some cycle is good. **Proved.** This covers near-Sidon sets.

Second result: Albert–Frieze–Reed (Electron. J. Combin. 2 (1995) R10, "Multicoloured Hamilton cycles"). Their theorem: if each colour is used at most cn times, with c < 1/32 and n large, then K_n has a rainbow Hamilton cycle. **[GAP: citation from memory, not re-verified this session; the web budget was exhausted.]** It would give the conjecture for large n whenever every s has at most cn representations s = a+b with {a, b} ⊂ A. That excludes APs and cosets, where representation counts are about n/2.

### 9. The insertion induction (main assigned strategy) and why it does not close
Setting: C′ is a good cycle of A′ = A∖{x} with sum set S′, and we insert x into the edge a_i a_{i+1}.

**Lemma 9.1 (exact criterion).** Let B = {v ∈ A′ : v + x ∈ S′}. The insertion at a_i a_{i+1} gives a good cycle iff a_i ∉ B and a_{i+1} ∉ B.
- The new sums are a_i + x and x + a_{i+1}. They differ from each other, and each differs from the removed sum a_i + a_{i+1}, by (F1).
- So a collision happens iff one of them lies in S′.

Consequently a good position exists iff A′∖B contains two cyclically consecutive vertices of C′. A vertex cover of C_{n−1} needs ⌈(n−1)/2⌉ vertices, so **if |(x + A′) ∩ S′| < ⌈(n−1)/2⌉, insertion succeeds.** The only a priori bound is |B| ≤ n−1, so plain counting gives nothing in general.

**Lemma 9.2 (reverse view).** A good cycle C of A arises by inserting x iff, with u and w the neighbours of x in C, the "shortcut sum" u + w is not in S(C). Then C − x is good, because u + w differs from u + x and x + w.

**Proposition 9.3 (obstruction).** If A = a + H is a coset of a subgroup with |H| = n, then **no** good cycle of A arises from a good cycle of A∖{x} by inserting x, for any x.
- Proof: A + A = 2a + H has exactly n elements. So every good cycle has S(C) = A + A, and every shortcut sum u + w ∈ A + A = S(C). Apply Lemma 9.2.
- Hence any insertion induction must treat cosets, at least, as separate base cases. §6 handles them.

**Computation** (`insertion_stats.py`, `nonreachable.py`):
- Exhaustively, for Z_9, Z_11, Z_13, Z_15, Z_17, Z_3^2 and 4 ≤ n ≤ 8, the only sets not reachable by insertion are:
  - the coset {0, 3, 6, 9, 12} ⊂ Z_15 (n = 5);
  - **all 9 sets Z_3^2 ∖ {pt}** (n = 8).
- By contrast, the sets Z_9 ∖ {pt} are reachable. So near-cosets can also block insertion, and whether they do depends on the group.
- Stronger hypothesis Q1, "some x such that *every* good cycle of A∖{x} extends", on random samples of 15 8-sets per group:
  - Z_11, Z_13 and Z_3^2: 0 of the samples satisfy it. These are the dense cases, n/|G| ≥ 0.6.
  - Z_15: 10 of 15. Z_17: 13 of 15. Z_19: 13 of 15. Z_23: 15 of 15.
  - For n = 6 it holds for about 96% of sets.
  - So "any good cycle of A∖x extends" fails systematically for dense A.

**Verdict on the strategy.** Single-element insertion cannot be the induction step as stated. A workable inductive hypothesis would have to (a) exempt cosets and near-cosets of subgroups, which are handled by harmonious constructions, and (b) carry information about *many* good cycles, e.g. one for every forbidden vertex-set B of size < (n−1)/2. I could not formulate one that provably propagates. **[GAP: no induction step proved.]**

## What was actually proved (precise)
For every finite abelian group G of odd order and every A ⊆ G with |A| = n, a good cyclic ordering exists whenever any of the following holds:
1. n ∈ {3, 4, 5}. By hand: §1–3. For n = 5 there are at least 2 good cycles.
2. n ∈ {6, 7}. Computer-assisted exact certificate covering all odd-order abelian groups simultaneously: §4.
3. A is an arithmetic progression, with explicit orderings (§5). For even n the single ordering C_n works in every Z_m with m odd and m ≥ n.
4. A is a coset of a subgroup (§6, self-contained proof).
5. G = Z_p and 4^{n−1} < p (§7).
6. Q(A) < (n−1)(n−2)/4 (§8).
7. Every ordered (torsion-free) abelian group, for comparison: zigzag.

Also proved: the exact insertion criterion (Lemmas 9.1 and 9.2) and the obstruction Prop. 9.3.

## What blocks the rest
- Insertion induction is impossible as stated: cosets (Prop. 9.3) and, in Z_3^2, complements of a point are unreachable. No stronger hypothesis that provably propagates was found.
- The pattern-enumeration certificate grows by about 100× per step in n (162 → 8,901 → 942,909). It cannot reach general n.
- Rectification gives only n = O(log p) in Z_p and needs a substitute for non-prime groups. The medium-density regime (n ~ |G|/2) is untouched.

## Useful lemmas (independently checkable)
- **L1 (n = 4).** In a 4-set, at most one perfect matching is monochromatic. Proof: two would force 2(b−c) = 0.
- **L2 (n = 5).** Bad matchings M_v, M_w are edge-disjoint, and their union is a v–w Hamilton path. Hence #bad cycles = 4k − C(k,2) ≤ 10 < 12.
- **L3 (AP criterion).** An ordering of {0..n−1} is good in every Z_m (m odd, m ≥ n) iff its integer sums are distinct and every odd sum is within n−1 of every even sum.
- **L4.** The recursive even-n AP family C_n with invariants (I1)–(I3).
- **L5.** The harmonious product lemma (H × K, with |K| odd).
- **L6.** Injective Freiman-2 maps into an ordered group transfer good cycles back (zigzag). In Z_p every set of size < 1 + log_4 p is rectifiable this way.
- **L7.** Union bound: Q(A) < (n−1)(n−2)/4 suffices.
- **L8.** Insertion criterion (B-set) and shortcut criterion; the coset obstruction.
- **L9.** Reduction of fixed-n to "closed consistent relation patterns" over Z[1/2]. This gives a finite certificate for each fixed n, covering all odd-order groups.

## Computational evidence
All files are in `/data/code/conjecturesgobrr/problems/kourovka-21-130-sun-distinct-cyclic-sums/compute/induction/`:
- `patterns.py`, `patterns.c` (compiled as `patterns_c`; run `./patterns_c n 0`): certificate for n ≤ 7. Outputs are in `n7_full.txt` and `n7_pruned.txt`.
- `patterns_pruned.py`: Python version of the failure-only search (slow).
- `sanity_Zclosure.py`: with Z-closure the n = 4 case fails, as it must.
- `ap_verify.py`: AP constructions for n ≤ 120 and all relevant odd m. `ap_search.py`, `ap_even_pattern.py`, `ap_reversal.py`, `ap_window.py`, `ap_sym.py`, `ap_k_odd*.py`: exploratory searches.
- `product_and_zigzag.py`: harmonious products; affine-zigzag failure counts in Z_11..Z_19. `zigzag_minfail.py`: searches for the smallest failing size. It timed out after 1200 s with no output, so no result is recorded.
- `insertion_stats.py`, `nonreachable.py`: insertion statistics and the list of non-reachable sets.
