# Attempt: rainbow Hamilton cycles in the sum-colouring of K_A (extremal / structural combinatorics)

## Summary (3 lines)
Attempted: recast the problem as finding a rainbow Hamilton cycle in the proper "sum-colouring" of K_A, then attack it through (i) ordered/Freiman embeddings, (ii) explicit constructions for structured A, and (iii) bounded-colour-class rainbow Hamilton cycle theorems.
Proved (elementary and self-contained, also machine-checked): **Theorem A**: the conjecture holds for every A that has an injective Freiman 2-homomorphism into an ordered abelian group. This covers subsets of 2-proper GAPs, all A ⊂ Z_p with p > 4^{|A|-1}, and more generally every A whose nonzero differences all have order > 4^{|A|-1}. **Theorem B**: the conjecture holds for **every arithmetic progression** {x+kd : 0≤k<L}, 3 ≤ L ≤ ord(d), in every odd-order abelian group, by explicit orderings. **Theorem C** (conditional on the Albert–Frieze–Reed theorem as cited): it holds for all large A in which no sum value is too popular (r_A(c) ≤ 2c_0|A| for all c), so for random sets of density below c_0.
Verdict: **PARTIAL**. The general case is not proved. Structured sets that are neither rectifiable nor APs (e.g. dense sets with many popular sums, unions of cosets, sets of density between c_0 and 1 − |G|^{-1/2}) remain open.

## Statement as attacked (verbatim)
Kourovka 21.130 (Z.-W. Sun). *Conjecture*: Let G be a finite additive abelian group with |G| odd. Then any subset A of G with |A| = n > 2 can be written as {a_1,…,a_n} in such a way that all the sums a_1+a_2, a_2+a_3, …, a_{n−1}+a_n, a_n+a_1 are distinct.

## Argument

### 0. Reformulation and basic invariances
**0.1 (sum-colouring).** Let K_A be the complete graph on A. Colour the edge {a,b} with c(a,b) = a+b ∈ G.
- *Proper.* If c(a,b) = c(a,b') then b = b'.
- *Colour classes.* The class of colour s is M_s = {{x, s−x} : x ∈ A, s−x ∈ A, x ≠ s−x}. Since |G| is odd, doubling x ↦ 2x is a bijection of G. So x = s−x has the unique solution x = s/2, and |M_s| = (r_A(s) − [s/2 ∈ A])/2 ≤ ⌊n/2⌋, where r_A(s) = #{(x,y) ∈ A² : x+y = s}.
- *The conjecture.* For every A with n ≥ 3, the sum-colouring of K_A has a rainbow Hamilton cycle (all n edge-colours distinct).

**0.2 (affine invariance).** Let α ∈ Aut(G) and t ∈ G, and put A' = α(A)+t. An ordering (a_i) of A has distinct cyclic sums iff (α(a_i)+t) does. This is because (α(a)+t)+(α(b)+t) = α(a+b)+2t, and α(·)+2t is injective. So we may translate, and apply automorphisms (e.g. dilation by a unit in Z_m), freely.

**0.3 (subgroup reduction).** If A ⊆ x + H for a subgroup H, then A − x ⊆ H, and all sums of pairs lie in H. So the problem for A in G is the same as the problem for A − x in H.

### 1. Theorem A (ordered embedding lemma)
**Definition.** A map φ : A → Γ into an abelian group Γ is a *(one-sided) Freiman 2-homomorphism* if a+b = c+d in G (a,b,c,d ∈ A) implies φ(a)+φ(b) = φ(c)+φ(d) in Γ.

**Theorem A.** Let (Γ, <) be a totally ordered abelian group: < is a total order with x<y ⇒ x+z<y+z. Suppose φ : A → Γ is an injective Freiman 2-homomorphism and n = |A| ≥ 3. Then A satisfies the conjecture.

*Proof.* Write A = {x_1,…,x_n} with φ(x_1) < φ(x_2) < … < φ(x_n), which is possible because φ is injective. Write y_i = φ(x_i). Consider the cyclic ordering ("zigzag")

  x_1, x_3, x_5, …, (the odd-indexed elements increasing), …, (the even-indexed elements decreasing), …, x_4, x_2,

closing back to x_1. Its edge set is {x_i, x_{i+2}} for i = 1,…,n−2, together with {x_1,x_2} and {x_{n−1},x_n}. This is a Hamilton cycle: the odd-indexed vertices form the path x_1x_3x_5…, the even-indexed ones form the path x_2x_4…, and the two paths are joined at the bottom by x_1x_2 and at the top by x_{n−1}x_n. (If n is odd, the top edge is x_{n−1}x_n with x_n on the odd path; if n is even, x_n is on the even path. Both cases give the same edge description.) That is n edges.

The images of their sums under φ satisfy
  y_1+y_2 < y_1+y_3 < y_2+y_4 < y_3+y_5 < … < y_{n−2}+y_n < y_{n−1}+y_n.
- First: y_2 < y_3.
- Middle: y_i+y_{i+2} < y_{i+1}+y_{i+3}, since y_i < y_{i+1} and y_{i+2} < y_{i+3}, adding two strict inequalities in an ordered group.
- Last: y_{n−2} < y_{n−1}.
So the n values φ(a)+φ(b) over the cycle edges {a,b} are pairwise distinct.

Suppose two cycle edges {a,b} ≠ {c,d} had a+b = c+d in G. The Freiman property would give φ(a)+φ(b) = φ(c)+φ(d), a contradiction. Hence the n sums in G are distinct. ∎

(Torsion-free groups are orderable, and φ = identity then recovers the torsion-free analogue noted by Sun.)

**Lemma A.1 (half-arc characters).** Let χ : G → R/Z be a homomorphism. Suppose χ(A) ⊆ [θ, θ+1/2) mod 1 for some θ. Let ℓ(a) ∈ [θ, θ+1/2) be the real lift of χ(a). Then ℓ is a Freiman 2-homomorphism A → R.
*Proof.* Suppose a+b = c+d. Then ℓ(a)+ℓ(b) ≡ ℓ(c)+ℓ(d) mod 1. Both sides lie in [2θ, 2θ+1), so their difference lies in (−1,1) and is an integer, hence 0. ∎

**Corollary A.2 (lexicographic combination).** Suppose χ_1,…,χ_k each satisfy the hypothesis of A.1, and a ↦ (χ_1(a),…,χ_k(a)) is injective on A. Then φ = (ℓ_1,…,ℓ_k) : A → (R^k, lex) is an injective Freiman 2-homomorphism, so A satisfies the conjecture. Here (R^k, lex) is a totally ordered abelian group.

**Corollary A.3 (2-proper GAPs).** Let A ⊆ P = {x + Σ_{j=1}^r k_j d_j : 0 ≤ k_j < L_j}. Assume P is *2-proper*: Σ m_j d_j = 0 with |m_j| ≤ 2(L_j − 1) forces all m_j = 0. Then A satisfies the conjecture.
*Proof.* 2-properness implies the coordinates k(g) ∈ Z^r of each g ∈ P are unique, so φ(g) = k(g) is well defined and injective. If a+b = c+d, then Σ_j (k_j(a)+k_j(b)−k_j(c)−k_j(d)) d_j = 0, and each coefficient has absolute value ≤ 2(L_j−1), so each coefficient is 0. Apply Theorem A with Γ = (Z^r, lex). ∎
In particular (r = 1): any A contained in an AP {x + kd : 0≤k<L} with L ≤ (ord(d)+1)/2.

**Corollary A.4 (large-order differences).** Suppose every nonzero element of A − A has order > 4^{n−1} in G. Then A satisfies the conjecture. In particular, for G = Z_p (p prime) the conjecture holds for all A with **p > 4^{|A|−1}**, i.e. |A| < 1 + log_4 p.
*Proof.* By 0.2, translate so that 0 ∈ A. The hypothesis is translation-invariant. Let Ĝ = Hom(G, R/Z), so |Ĝ| = |G|. Map χ ↦ (χ(a))_{a∈A∖{0}} ∈ (R/Z)^{n−1}, and partition (R/Z)^{n−1} into the 4^{n−1} boxes Π[k_a/4, (k_a+1)/4). Some box contains N ≥ |G|/4^{n−1} characters ψ_1,…,ψ_N. Let Λ = {ψ_i − ψ_1}. Every χ ∈ Λ has ‖χ(a)‖ < 1/4 for all a ∈ A (and χ(0) = 0), so χ(A) ⊆ (−1/4, 1/4), a half-open arc of length 1/2. Also |⟨Λ⟩| ≥ |Λ| = N ≥ |G|/4^{n−1}. Let K = ⟨Λ⟩^⊥ = {g : χ(g) = 0 ∀ χ ∈ Λ}. By duality for finite abelian groups, |K| = |G|/|⟨Λ⟩| ≤ 4^{n−1}, so every element of K has order ≤ 4^{n−1}. If a ≠ b in A were not separated by Λ, then a − b ∈ K, which contradicts the hypothesis. So the finitely many characters in Λ separate A, and Corollary A.2 applies. For Z_p, every nonzero element has order p. ∎

**Remark A.5 (cited, not re-proved).** Freiman's 2.4-theorem says: if A ⊂ Z_p, |A+A| ≤ 2.4|A| − 3 and |A| < p/35, then A lies in an AP of length ≤ |A+A| − |A| + 1 ≤ 1.4|A| − 2 < p/2. Combined with A.3, the conjecture therefore holds for all small-doubling sets in this range. Rectification theorems (Bilu–Lev–Ruzsa, Green–Ruzsa) extend A.4 to other "rectifiable" sets in the same way. Hypotheses are quoted from memory; [GAP: citation-level only].

### 2. Theorem B (all arithmetic progressions)
**Theorem B.** Let G be abelian of odd order, d ∈ G with m = ord(d), x ∈ G, and 3 ≤ L ≤ m. Then A = {x + kd : 0 ≤ k < L} satisfies the conjecture.

*Reduction.* By 0.3 and 0.2, translate by −x. Then A ⊂ ⟨d⟩ ≅ Z_m via kd ↦ k, so it suffices to treat I_L = {0,1,…,L−1} ⊂ Z_m with m odd and 3 ≤ L ≤ m. Below, "integer sums" are the sums computed in Z. All of them lie in [1, 2L−3] ⊆ [1, 2m−3]. Two distinct integers in [0, 2m−3] are congruent mod m iff they differ by exactly m, and then they have **opposite parity** because m is odd. This "parity rule" is used in every case.

**Case 1: L odd.** Ordering 0,1,2,…,L−1.
- Integer sums: 2i+1 for i = 0..L−2, i.e. all odd numbers 1,3,…,2L−3, plus the wrap (L−1)+0 = L−1, which is even.
- Odd vs odd: same parity, so distinct by the parity rule.
- Even L−1 vs odd: a collision needs an odd value L−1+m ≤ 2L−3, i.e. m ≤ L−2 (false), or L−1−m ≥ 1, i.e. m ≤ L−2 (false).
So the L sums are distinct mod m.

**Case 2: L even, 4 ≤ L ≤ m−3.** Let h = L/2. Use the identity ordering with h and h+1 swapped: 0,1,…,h−1, h+1, h, h+2, …, L−1.
- Integer sums: the odds 1,3,…,2h−3 (from i+(i+1), i ≤ h−2); then 2h, 2h+1, 2h+2; then the odds 2h+5, …, 2L−3; then the wrap L−1 = 2h−1.
- So the sums are all odd numbers in [1, 2L−3] except 2h+3, plus the two evens L and L+2. That is (L−1) − 1 + 2 = L values, pairwise distinct as integers.
- Mod m, an even e ∈ {L, L+2} collides only with the odd e+m or e−m. Here e+m ≥ L+m > 2L−3 because m > L−3, and e−m ≤ L+2−m ≤ −1 because L ≤ m−3.
So the sums are distinct.

**Case 3: L = m−1, m ≡ 1 (mod 4)** (m ≥ 5). Let k = (m−1)/2, which is even. Ordering: 0,1,…,k−1, then the swapped pairs (k+1,k), (k+3,k+2), …, (m−2,m−3). There are (m−1−k)/2 = (m−1)/4 pairs, an integer.
- Integer sums:
  - odds 1,…,2k−3 from the prefix;
  - the junction (k−1)+(k+1) = 2k = m−1;
  - inside a pair, (k+2j+1)+(k+2j) = 2k+4j+1;
  - between pairs, (k+2j)+(k+2j+3) = 2k+4j+3.
  - Together the last two give every odd number from 2k+1 = m to 2m−5.
  - Wrap: (m−3)+0 = m−3.
- So the sums are the odds in [1, 2m−5] except 2k−1 = m−2, plus the evens m−1 and m−3. Count: (m−2) − 1 + 2 = m−1 = L.
- Evens vs odds: m−1+m and m−3+m exceed 2m−5, and m−1−m < 0. Evens vs each other: m−1 ≠ m−3.
So the sums are distinct mod m. (General k was also analysed: only k = (m−1)/2 works.)

**Case 4: L = m−1, m ≡ 3 (mod 4).**
- *m = 7:* the ordering 0,2,1,5,3,4 has sums 2,3,6,1,0,4, which are distinct mod 7.
- *m ≥ 11:* let q = (m−7)/4 ≥ 1 and h = (m−1)/2. Take the identity on 0..m−2 and swap the entries at positions p and p+1 for each p ∈ {1,3,…,2q−1} ∪ {h} ∪ {m−3}. These positions are pairwise at distance ≥ 2. The ordering is
  0, 2,1, 4,3, …, 2q,2q−1, 2q+1, 2q+2(= h−1), h+1, h, h+2, …, m−4, m−2, m−3.
  Integer sums, and their residues mod m:
  - 0+2 = 2;
  - inside pairs, 4j−1 (j=1..q); between pairs, 4j+1 (j=1..q−1). Together these are all odds 3,5,…,4q−1 = m−8;
  - (2q−1)+(2q+1) = 4q = m−7;
  - (2q+1)+(2q+2) = 4q+3 = m−4;
  - (h−1)+(h+1) = m−1; (h+1)+h = m ≡ 0; h+(h+2) = m+1 ≡ 1;
  - odds 2i+1 for h+2 ≤ i ≤ m−5, i.e. m+4,…,2m−9, with residues the even numbers 4,6,…,m−9;
  - (m−4)+(m−2) = 2m−6 ≡ m−6; (m−2)+(m−3) = 2m−5 ≡ m−5;
  - wrap (m−3)+0 = m−3.
  The residues are 0, 1, 2, {odd 3..m−8}, {even 4..m−9}, m−7, m−6, m−5, m−4, m−3, m−1, which is exactly Z_m ∖ {m−2}. That is m−1 = L distinct residues. ∎

Cases 1–4 cover every L ∈ [3, m]: L odd → Case 1; L even ≤ m−3 → Case 2; L = m−1 → Cases 3/4. **Machine check:** `compute/rainbow/ap_construction.py` verifies the constructions for every odd m ≤ 401 and every 3 ≤ L ≤ m (0 failures).

*Why this matters:* APs give the most popular sum values. In an AP of length L, r_A(s) is about L for central s, so the colour classes have size about n/2, which is extremal for proper colourings. They are therefore exactly the sets where general bounded-colour-class rainbow theorems (§3) say nothing. For Z_p with (p+1)/2 < L < p − √p, these APs were covered neither by rectification (A.3) nor by Müyesser–Pokrovskiy (density ≥ 1 − p^{-1/2}).

### 3. Theorem C (few popular sums ⇒ true; conditional on a cited theorem)
**Cited theorem (Albert–Frieze–Reed, Electron. J. Combin. 2 (1995) R10).** There is an absolute constant c_0 > 0 such that, for n ≥ n_0, every edge-colouring of K_n in which no colour appears on more than ⌈c_0 n⌉ edges has a rainbow Hamilton cycle. [GAP: quoted from memory. The abstract states c_0 < 1/32; I recall a later correction to 1/64. The web-search budget was exhausted, so this could not be re-checked. Only "some absolute c_0 > 0" is used below.] The hypotheses are an arbitrary edge-colouring of K_n and a bound on each colour-class size; nothing else is needed.

**Theorem C.** If |A| = n ≥ n_0 and r_A(s) ≤ 2c_0 n for every s ∈ G, then A satisfies the conjecture.
*Proof.* By 0.1, |M_s| ≤ r_A(s)/2 ≤ c_0 n. Apply the cited theorem to the sum-colouring of K_A. ∎

**Corollary C.1 (random sets).** Let A be a random subset of G, with each element included independently with probability δ, where δ ≤ c_0/2 and δ|G| ≥ C log|G| for a large constant C = C(c_0). Then with probability 1 − o(1) the set A satisfies the conjecture.
*Sketch (standard Chernoff).*
- n ~ Bin(|G|, δ), so n ≥ δ|G|/2 w.h.p.
- For each s, the pairs {x, s−x} with x ≠ s−x are (|G|−1)/2 disjoint pairs, so |M_s| ~ Bin((|G|−1)/2, δ²), with mean ≤ δ²|G|/2 ≤ c_0 δ|G|/4.
- Chernoff gives P(|M_s| > c_0 δ|G|/2) ≤ exp(−Ω(c_0 δ|G|)). A union bound over the |G| values of s is o(1) once C is large.
- Then |M_s| ≤ c_0 n for all s, and Theorem C applies.

### 4. What I tried for the general case and where it breaks
- **4.1 Pósa rotations with colour constraints.** Take a longest rainbow path P = v_1…v_k with colour set C, |C| = k−1. The endpoint v_k has n−1 distinctly coloured edges, of which at most k−1 have colours in C, so v_k has ≥ n−k "free" edges. If one goes off P, P extends. Otherwise a free edge v_kv_i allows the rotation v_1…v_i v_k v_{k−1}…v_{i+1}, which replaces colour v_i+v_{i+1} by v_k+v_i. Unlike classical Pósa, the free-edge graph changes after each rotation because C changes. The usual expansion argument (|N(R)| < 2|R| for the endpoint set R) does not go through. [GAP: no control.] This is exactly the obstruction behind Andersen's conjecture, whose best general bounds are n − O(·) and not exact.
- **4.2 Insertion induction.** Given a rainbow cycle on A∖{a} with colour set S, inserting a between consecutive x,y works iff a+x ∉ S and a+y ∉ S. The bad set B = {z : a+z ∈ S} has |B| = |S ∩ (a + A∖{a})|. This can be about n for structured A (e.g. APs, where S and a+A overlap heavily), and then B covers every edge of the cycle. A stronger inductive hypothesis would be needed; I did not find one.
- **4.3 First moment / LLL.** The expected number of repeated-colour pairs in a uniformly random Hamilton cycle is Σ_s C(|M_s|,2)·4/((n−1)(n−2)), which is about E(A)/n² (E = additive energy). This proves the conjecture only for near-Sidon A. Lopsided-LLL / Albert–Frieze–Reed improves this to max|M_s| ≤ c_0 n (Theorem C) but not to |M_s| ≈ n/2.
- **4.4 Structure vs randomness (proposed route, not completed).** The sets not covered are those with popular sums (r_A(s) > 2c_0 n for some s). By Balog–Szemerédi–Gowers, many popular sums force large additive structure inside A (a dense piece of a coset progression). A full proof could proceed as follows:
  - (a) find a structured piece S ⊆ A (coset progression) of density ≥ ε in A;
  - (b) build a rainbow path through S with prescribed ends, using explicit constructions in the style of Theorem B and their GAP/coset generalisations (not done; the product/snake construction fails at row transitions when 2a_k = a_i + a_{i+1}, i.e. when A contains 3-term APs);
  - (c) handle A∖S, whose remaining colours are less concentrated, by Theorem C-type absorption;
  - (d) glue the pieces with colour-disjoint connections.
  Every one of (a)–(d) is a [GAP], and (d) is the crux: the colour classes of S and of A∖S interact via sums s+t with s ∈ S, t ∉ S. The Müyesser–Pokrovskiy machinery does this for near-complete A only.

## What was actually proved (precise)
1. (Theorem A) For any finite abelian G of odd order: if A (|A| ≥ 3) has an injective one-sided Freiman 2-homomorphism into a totally ordered abelian group, the zigzag ordering x_1,x_3,x_5,…,x_4,x_2 has pairwise distinct cyclic sums. Consequences, unconditional:
   - (A.3) every subset of a 2-proper generalised AP, in particular every subset of an AP of length ≤ (ord d + 1)/2;
   - (A.4) every A whose nonzero differences all have order > 4^{|A|−1}; in particular every A ⊂ Z_p with p > 4^{|A|−1}.
2. (Theorem B) Every arithmetic progression {x+kd : 0 ≤ k < L} with 3 ≤ L ≤ ord(d), in every finite abelian group of odd order. This includes A = Z_m and A = Z_m minus a point inside a cyclic group (already known via harmonious groups) and every intermediate length, with explicit orderings.
3. (Theorem C, conditional on the Albert–Frieze–Reed theorem as quoted) Every A with |A| ≥ n_0 and max_s r_A(s) ≤ 2c_0|A|. Hence random A of density ≤ c_0/2 (and δ|G| ≫ log|G|) w.h.p.

Not proved: the conjecture for general A, nor even the weaker path version (n−1 distinct sums along a Hamilton path) for general A.

## What blocks the rest
- General rainbow Hamilton cycle theorems for properly coloured K_n need colour classes of size ≤ c n with c well below 1/2. Additive colourings of structured sets have classes of size about n/2, and properly coloured K_n with classes that large need not have rainbow Hamilton cycles at all (Maamoun–Meyniel). So the group structure must be used in the dense/structured regime.
- Explicit constructions (Theorem B) handle one-dimensional progressions. Extending them to coset progressions and to subsets of them (not the full progression) is not done.
- No mechanism was found to glue a structured part and a pseudorandom part rainbow-ly (§4.4(d)).
- Pósa rotation fails because the set of usable edges depends on the current colour set (§4.1).

## Useful lemmas (independently checkable, with proofs above)
- L0.1: The sum-colouring is proper. |M_s| = (r_A(s) − [s/2∈A])/2 ≤ ⌊n/2⌋. Odd order makes doubling bijective.
- L0.2: Affine invariance. L0.3: reduction to the subgroup generated by A − x.
- Theorem A (zigzag in ordered groups) and Lemma A.1 (half-arc characters are Freiman homomorphisms).
- Corollary A.4 via the Bohr-set/annihilator bound |⟨Λ⟩^⊥| ≤ 4^{n−1}.
- Theorem B orderings (four explicit families) and the parity rule: integers in [0, 2m−3] congruent mod m (m odd) differ by exactly m and have opposite parity.

## Computational evidence
All code is in `/data/code/conjecturesgobrr/problems/kourovka-21-130-sun-distinct-cyclic-sums/compute/rainbow/`:
- `ap_construction.py`: verifies Theorem B for every odd m ≤ 401 and every 3 ≤ L ≤ m. 0 failures.
- `ordered_lemma.py`:
  - zigzag on 2047 random subsets of random 2-proper GAPs (rank 1–2) in Z_31, Z_101, Z_9×Z_27, Z_15×Z_45, Z_3×Z_81, Z_7×Z_49, Z_25×Z_25: 0 failures;
  - the A.4 construction (Bohr-set characters + lex zigzag) on 272 random sets with n ≤ 5 in Z_67, Z_257, Z_1031, Z_67×Z_71: characters always separated A, 0 failures.
- `intervals.py`, `intervals_even.py`, `interval_mminus1.py`, `mm1_family.py`, `mm1_swaps.py`: the exploratory searches that found the Theorem B families. Findings: the zigzag fails for even L ≥ (m+5)/2; the identity ordering works iff L is odd; the h↔h+1 swap works for even L ≤ m−3; no single- or double-block reversal works for L = m−1; the swap pattern {1,3,…,2q−1, h, m−3} was found for m ≡ 3 mod 4.
- `solver.py`: generic backtracking solver for rainbow cyclic orderings in Z_{m1}×…×Z_{mk}.
