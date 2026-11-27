# Attempt: recolouring / colour-merging

## Summary (3 lines)
- **Attempted:** reduce any 2-homogeneous colouring of a cubic graph to ≤ 4 colours by merging colour classes, using a local recolouring step when plain merging is blocked.
- **Proved:**
  - (i) An exact merge criterion: merging works iff the merge map properly colours the conflict graph C(c).
  - (ii) A "Type Lemma": h(G) = min over admissible single-neighbour maps s of χ(H_s). The colourings with a fixed s are exactly the proper colourings of an auxiliary graph H_s, a union of n triangles. So merging can never get below χ(H_s), and any reduction has to change s.
  - (iii) Naive merging fails, with an explicit infinite family. The pentagonal prism (n = 10, the smallest case) has a 5-colouring with C = K_5. For every odd t ≥ 3, the Möbius ladder M_{4t} has a 2t-colouring with χ(C) ≥ 5.
  - (iv) A full characterisation of "involution-type" colourings. Within that class, 4 colours are not always reachable (M_12).
  - (v) Data:
    - single-vertex or single-flip local moves usually do not help: 43/45 bad types at n = 10 and 294/540 at n = 12 are isolated in the flip graph;
    - recolouring 1–3 vertices and then merging always reached ≤ 4 colours for n ≤ 12;
    - in the Möbius family, 2 vertices always suffice up to n = 44.
- **Verdict: PARTIAL.** These are structural lemmas and negative results for the naive approach. Problem 5.1 is not proved; the needed "bounded local reduction" step is open.

## Statement as attacked (verbatim)
"A proper coloring of vertices where in the open neighborhood of every vertex exactly k colors appear is k-homogeneous coloring. [...] **Problem 5.1** If a cubic graph admits a 2-homogeneous coloring, then 4 colors are always sufficient." (Lužar–Soták, arXiv:2511.02892, §5.)

Notation:
- G is a finite cubic graph and c : V → K is a 2-homogeneous colouring (proper, |c(N(v))| = 2 for all v).
- h(G) is the minimum |c(V)|, or ∞ if no such colouring exists.
- Problem 5.1 says: h(G) < ∞ ⇒ h(G) ≤ 4.

## Argument

### 1. Local structure: singles, pairs, triangles
Since |N(v)| = 3 and N(v) carries exactly 2 colours, the multiset of colours on N(v) is {p, p, σ} with p ≠ σ. Define:
- s(v) ∈ N(v), the **single** of v: the unique neighbour whose colour σ(v) appears once in N(v).
- P(v) = N(v) \ {s(v)}, the **pair** of v. Both vertices of P(v) carry the colour π(v).
- T(v) = {c(v), π(v), σ(v)}. These are three distinct colours, because c is proper and π(v) ≠ σ(v).

**Half-edge count (Lemma 1).** Label the end of edge vu at v by S if u = s(v), and by P otherwise. Every vertex has one S-end and two P-ends. Let e_SS, e_SP and e_PP be the numbers of edges with the indicated end labels. Then:
- counting S-ends gives 2e_SS + e_SP = n;
- counting P-ends gives e_SP + 2e_PP = 2n.

Subtracting gives **e_PP = e_SS + n/2**. In particular at least n/2 edges are PP.

The map s : V → V is a functional digraph, and its 2-cycles are exactly the SS edges. s is an involution iff e_SP = 0, iff e_SS = n/2 and e_PP = n.

### 2. The conflict graph and the exact merge criterion
**Definition.** The conflict graph C(c) has vertex set c(V). Two colours a ≠ b are adjacent iff {a, b} ⊆ T(v) for some v.

Equivalently, a ~ b iff some edge of G joins colours a and b, or some N(v) contains both a and b:
- An edge uv with colours {a, b} lies in T(u), since c(v) ∈ c(N(u)).
- A pair {a, b} ⊆ c(N(v)) lies in T(v).
- Conversely, every pair inside T(v) is of one of these two kinds.

So **C(c) is the union of the n triangles T(v)**. Every edge of C(c) lies in a triangle, and every colour has C-degree ≥ 2.

**Lemma 2 (merge criterion, exact).** Let φ : c(V) → L be any map. Then φ∘c is a 2-homogeneous colouring iff φ is a proper colouring of C(c).

*Proof.*
- (⇐) Take an edge uv. Then c(u)c(v) is a C-edge, so φ(c(u)) ≠ φ(c(v)), and φ∘c is proper. For each v, the colours π(v) and σ(v) are C-adjacent, so φ(π(v)) ≠ φ(σ(v)). Hence φ∘c(N(v)) = {φ(π(v)), φ(σ(v))} has exactly 2 elements.
- (⇒) Suppose φ(a) = φ(b) for some C-edge ab, and take v with {a, b} ⊆ T(v).
  - If one of a, b is c(v), say a = c(v), then some neighbour u has c(u) = b. Then φ∘c(u) = φ∘c(v), so φ∘c is not proper.
  - Otherwise {a, b} = {π(v), σ(v)}, and φ∘c(N(v)) has exactly 1 colour.

∎

**Corollary 3.** h(G) ≤ χ(C(c)) for every 2-homogeneous c. Moreover h(G) = min_c χ(C(c)): for an optimal c, merging cannot go lower, so χ(C(c)) = |c(V)| = h(G). So "plain merging always reaches ≤ 4 colours" is exactly the statement "χ(C(c)) ≤ 4 for every 2-homogeneous c of every cubic G".

Call c **stuck** if C(c) is complete on |c(V)| ≥ 5 colours. By Lemma 2, every sequence of pairwise merges starting from c ends at a colouring whose conflict graph is the quotient C(c)/φ, which is complete. Hence **χ(C(c)) ≥ 5 for some c on G ⇔ G has a stuck colouring.**

### 3. The Type Lemma: a cleaner reformulation
Call a map s : V → V with s(v) ∈ N(v) for all v a **type**. Given a type s:
- let P(v) = N(v) \ {s(v)};
- let ≡_s be the equivalence relation on V generated by p ≡ q whenever P(v) = {p, q};
- let H_s be the graph on the ≡_s-classes [x] whose edges are [u][v] for each uv ∈ E(G), together with [s(v)][P(v)] for each v ∈ V.

Call s **admissible** if H_s has no loop.

**Lemma 4 (Type Lemma).** The 2-homogeneous colourings of G whose single map equals s are exactly the maps x ↦ f([x]) with f a proper colouring of H_s. Consequently:
- G admits a 2-homogeneous colouring iff some type is admissible;
- **h(G) = min { χ(H_s) : s admissible }**;
- for every 2-homogeneous c of type s, C(c) is the image of H_s under the colouring f, and χ(C(c)) ≥ χ(H_s).

*Proof.*
- (⇒) Let c be 2-homogeneous with single map s.
  - For P(v) = {p, q} we have c(p) = c(q) = π(v). So c is constant on the generators of ≡_s, hence on its classes, and c = f∘[·] for a well-defined f.
  - Every G-edge uv has c(u) ≠ c(v).
  - Every v has c(s(v)) = σ(v) ≠ π(v) = c(P(v)).
  - So f is a proper colouring of H_s. In particular H_s has no loops, since a loop [x][x] would force f([x]) ≠ f([x]).
- (⇐) Let f be a proper colouring of the loopless graph H_s, and put c = f∘[·].
  - c is proper, because each G-edge is an H_s-edge.
  - For each v, the two vertices of P(v) are ≡_s-equivalent, so they get one colour. s(v) gets a different colour, because [s(v)][P(v)] ∈ E(H_s).
  - Hence |c(N(v))| = 2, and the single of v is s(v).

The formula for h follows by minimising over s. For the last claim: C(c) has an edge ab iff {a, b} ⊆ T(v) = f({[v], [P(v)], [s(v)]}), and {[v], [P(v)], [s(v)]} is a triangle of H_s (its three edges are H_s-edges: [v][s(v)] and [v][P(v)] are G-edges, and [s(v)][P(v)] is a type edge). So C(c) = f(H_s), and χ(C(c)) ≥ χ(H_s) because a proper colouring of C(c) pulls back along f to one of H_s. ∎

**Consequence for the strategy.** Call a type s **bad** if χ(H_s) ≥ 5. If c has a bad type, then no merge of c and no recolouring that keeps the same singles can reach ≤ 4 colours. A reduction step therefore *must change the single at some vertices*, i.e. change the type.

*Check of Lemma 4:*
- `typegraph.py` enumerates all admissible types of every connected cubic graph on n ≤ 12 vertices and computes min χ(H_s).
- The resulting h-distribution equals the independently computed one in `../report.md` exactly: n = 10: h = 3, 4, ∞ for 8, 8, 3 graphs; n = 12: 62, 22, 1. The same holds for n = 6 and 8.

### 4. Single-vertex recolouring: exact rule
**Lemma 5.** Let c be 2-homogeneous and x ≠ c(v). Recolouring only v to x gives a 2-homogeneous colouring iff all three of the following hold:
- (a) x ∉ {π(v), σ(v)};
- (b) x = σ(u) for every neighbour u with v ∈ P(u);
- (c) x ≠ π(u) for every neighbour u with s(u) = v.

*Proof.*
- Properness at v is (a), since c(N(v)) = {π(v), σ(v)}. N(v) itself is unchanged.
- The only other neighbourhoods that change are N(u) for u ∈ N(v). Vertices at distance ≥ 2 from v keep their neighbourhood colours.
- Suppose v ∈ P(u), with P(u) = {v, w}. N(u) changes from {π(u), π(u), σ(u)} to {x, π(u), σ(u)}. Here x ≠ π(u) because x ≠ c(v) = π(u). This has exactly 2 colours iff x = σ(u).
- Suppose s(u) = v. N(u) changes from {π(u), π(u), σ(u)} to {π(u), π(u), x}. This has 2 colours iff x ≠ π(u).
- Properness of the edges uv for u ∈ N(v) is covered by (a), because c(u) ∈ {π(v), σ(v)}.

∎

So v can be recoloured freely (to any x outside the ≤ 5 colours forbidden by (a) and (c)) only if v is the single of all three of its neighbours. If v ∈ P(u₁) ∩ P(u₂) with σ(u₁) ≠ σ(u₂), then v is frozen. The in-degrees of s sum to n, so on average a vertex lies in two pairs. Hence most vertices are frozen or forced, which matches the data in §7: a single-vertex recolouring rarely helps.

### 5. The naive merging approach fails, smallest case and an infinite family
**Proposition 6 (smallest counterexample to naive merging).** Let G be the pentagonal prism C_10(4,5), with V = Z_10 and i ~ i+4, i+5, i+6. Colour c(i) = ⌊i/2⌋ ∈ {0,…,4}. Then c is 2-homogeneous and C(c) = K_5. So c cannot be merged, although h(G) ≤ 4 (by computation; d = 1, see §7).

*Proof by hand.*
- Colour classes are {2j, 2j+1}. These are independent, since difference 1 is not in {±4, 5}.
- N(2j) = {2j+4, 2j+5, 2j+6} has colours {j+2, j+2, j+3}.
- N(2j+1) = {2j+5, 2j+6, 2j+7} has colours {j+2, j+3, j+3} (indices mod 5).
- So T(2j) = T(2j+1) = {j, j+2, j+3}. These triangles realise the differences 2, 3 and 1, i.e. all of Z_5 \ {0}, so C(c) = K_5.

By the exhaustive search in `stuck.py`, no cubic graph on ≤ 8 vertices has a stuck colouring. On n = 10 exactly 6 graphs have one: `I?BeeOwM?`, `I?bFB_wF?` (the prism), `I?bEHow[?`, `I?`bfAWF?`, `I?`cm`gM?`, `ICOfBaKF?`. One of them, `I?BeeOwM?`, is **bipartite**, so naive merging fails even in the bipartite case. On n = 12, 37 graphs have stuck 5-colourings and 5 graphs have stuck 6-colourings. On n = 14, 356 of the 509 graphs have a stuck 5-colouring and 67 have a stuck 6-colouring. ∎

**Proposition 7 (infinite family).** For odd t ≥ 3 let G = C_{4t}(2t−1, 2t). This is the Möbius ladder M_{4t}: the (2t−1)-jumps form a Hamiltonian cycle, because gcd(2t−1, 4t) = 1, and the 2t-jumps join antipodal vertices of that cycle, because 2t·(2t−1) ≡ 2t mod 4t. Let c(i) = ⌊i/2⌋ ∈ Z_{2t}. Then c is a 2-homogeneous 2t-colouring with χ(C(c)) ≥ 5.

*Proof.* Put m = 2t.
- *Proper.* The classes {2j, 2j+1} differ by 1, and ±1 ∉ {±(m−1), m} mod 2m for t ≥ 2.
- *Neighbourhood colours.* N(2j) = {2j+m−1, 2j+m, 2j+m+1}, where 2j+m−1 = 2(j+t−1)+1. So its colours are {j+t−1, j+t, j+t}. Likewise N(2j+1) has colours {j+t, j+t, j+t+1}. Both are 2-element sets.
- *Conflict graph.* T(2j) = {j, j+t−1, j+t} and T(2j+1) = {j, j+t, j+t+1}. Their differences are ±1, ±(t−1) and t, so C(c) = Cay(Z_{2t}, {±1, ±(t−1), t}).
- *Independence number.* Let I be independent in C(c). Group Z_{2t} into t antipodal pairs A_j = {j, j+t} for j ∈ Z_t.
  - I meets each A_j at most once, because of the difference-t edges.
  - If j ∈ I, then j±1 ∉ I (difference ±1). Also j+t+1 = j−(t−1) ∉ I and j+t−1 = j+(t−1) ∉ I (difference ±(t−1)). So I misses A_{j−1} and A_{j+1} entirely.
  - Hence the set {j ∈ Z_t : I ∩ A_j ≠ ∅} contains no two cyclically consecutive indices, and |I| ≤ ⌊t/2⌋ = (t−1)/2 for t odd.
- *Conclusion.* χ(C(c)) ≥ 2t / ((t−1)/2) = 4t/(t−1) > 4.

For t = 3 the graph C(c) is K_6. ∎

Computation (`family.py`, m = 2t ≤ 40) confirms χ(C(c)) = 5 for m ≡ 2 (mod 4), m ≥ 10, and χ = 6 for m = 6. For odd m = 2t+1 (prisms), the same colouring gives C(c) = Cay(Z_m, {±1, ±t}). This is K_5 for m = 5 and has χ ≤ 4 for 7 ≤ m ≤ 39.

**So the strategy "every 2-homogeneous colouring merges to ≤ 4 colours" is false, on infinitely many graphs.** A proof along these lines needs a recolouring step.

### 6. Involution-type colourings: characterisation, and 4 colours not reachable inside the class
**Proposition 8.** Let c be 2-homogeneous of type s, and suppose s is an involution (s(s(v)) = v for all v). Then:
- the S-edges form a perfect matching M, and F = E(G) \ M is a 2-factor in which **every cycle is even**;
- **no M-edge has both ends on the same F-cycle**;
- c alternates on each F-cycle Z between two colours α_Z ≠ β_Z;
- for every M-edge uv with u ∈ Z and v ∈ Z′: c(u) ∉ {α_{Z′}, β_{Z′}} and c(v) ∉ {α_Z, β_Z}.

Conversely, any even 2-factor F whose complementary matching M has no edge inside an F-cycle carries such a colouring. For example, give every cycle two private colours (2·|cycles| colours).

*Proof.*
- e_SP = 0, so every edge is SS or PP. Every vertex has exactly one S-end, so the SS edges form a perfect matching M. Every vertex has two P-ends, so the PP edges form a 2-factor F.
- For v on an F-cycle Z = (v_0 … v_{L−1}), P(v_i) = {v_{i−1}, v_{i+1}}, so c(v_{i−1}) = c(v_{i+1}).
  - If L is odd, stepping by 2 reaches every vertex, so c is constant on Z, which contradicts properness.
  - So L is even and c alternates between α_Z = c(v_0) and β_Z = c(v_1), with α_Z ≠ β_Z by properness.
- Let uv ∈ M with u ∈ Z and v ∈ Z′. Then s(u) = v, so c(v) ∉ {c(u), π(u)} = {α_Z, β_Z}, and symmetrically c(u) ∉ {α_{Z′}, β_{Z′}}. If Z = Z′, then c(v) ∈ {α_Z, β_Z}, a contradiction. So M has no edge inside an F-cycle.
- *Converse.* Take colourings satisfying the stated conditions. They are proper:
  - F-edges join α and β;
  - M-edges join c(u) and c(v), with c(v) ∉ {α_Z, β_Z} ∋ c(u).

  At each v, the pair P(v) consists of its two F-neighbours, both coloured with the opposite colour of its cycle. The single is its M-partner, whose colour lies outside {α_Z, β_Z}. So N(v) has exactly 2 colours.

∎

**Computation (`involution.py`).** We tested whether involution-type colourings exist, and whether one exists with ≤ 4 colours:

| n | graphs with an involution-type colouring | of which: with an involution-type ≤ 4-colouring |
|---|---|---|
| 8 | 2 | 2 |
| 10 | 0 | 0 |
| 12 | 11 | 10 |
| 14 | 12 | **0** |

The first failure is the Möbius ladder M_12 = `K?AEF@oM?w@o`. Every graph in the table still has h ≤ 4, via non-involution types. So **the involution class is not closed under "4 colours suffice"**, and a proof cannot stay within one structural class of types.

### 7. Local recolouring: what the data says
Let c be a stuck colouring with k colours. Three measures of how far c is from a ≤ 4-colouring:
- **one(c):** the best χ(C(c′)) over single-vertex recolourings c′ (including recolouring to a fresh colour).
- **d(c):** the minimum number of vertices whose colour must change so that the result is a 2-homogeneous ≤ 4-colouring that agrees with φ∘c elsewhere, for some map φ : c(V) → {0..3}. In words: recolour d vertices, then merge.
- **Type distances.** The flip distance and the Hamming distance from a bad type to the nearest good admissible type (χ(H_s) ≤ 4).

Results, all exhaustive over connected cubic graphs and over all stuck colourings or bad types up to colour permutation:

| n | stuck colourings (k=5 / k=6) | one(c) = 4 achievable | d(c) distribution | bad types | bad types isolated in flip graph | min Hamming distance bad→good type |
|---|---|---|---|---|---|---|
| 10 | 45 / 0 | 2 of 45 | d=1: 45 | 45 | 43 | 1:2, 2:5, 3:38 |
| 12 | 805 / 8 | 427 of 805 (k=5); 0 of 8 (k=6) | k=5: d=1:681, 2:114, 3:10; k=6: d=2:8 | 560 | 294 | 1:146, 2:208, 3:120, 4:27, 5:59 |

Möbius family of Prop. 7, plus the prism m = 5 (`family_dist.py`):

| m | 5 | 6 | 10 | 14 | 18 | 22 |
|---|---|---|---|---|---|---|
| n | 10 | 12 | 20 | 28 | 36 | 44 |
| d(c) | 1 | 2 | 2 | 2 | 2 | 2 |
| type Hamming distance | 2 | 4 | 4 | 4 | 4 | 4 |

So in this family a **bounded** local repair (2 vertices) followed by merging always works.

Interpretation:
- (1) Moves that keep the colouring 2-homogeneous at every step and change one vertex at a time are too weak. Most bad types have *no admissible neighbour at all* under a single flip. By Lemma 5 most vertices are frozen.
- (2) Changes of 1–3 vertices combined with a global merge sufficed in every stuck case with n ≤ 12, and 2 vertices sufficed in the Möbius family up to n = 44.

This suggests the following reduction step, which would prove Problem 5.1 by induction on the number of colours:

> **Conjecture R (bounded local reduction) [GAP — unproved].** There is an absolute constant D such that for every 2-homogeneous colouring c of a cubic graph with χ(C(c)) ≥ 5 there is a 2-homogeneous colouring c′ that differs from c on ≤ D vertices and has χ(C(c′)) < χ(C(c)).

Caution: even Conjecture R with a constant D does not obviously terminate at 4. The fixed vertices may introduce fresh colours, and the induction is on χ(C), not on the number of colours. With χ(C(c′)) < χ(C(c)) strictly, however, it does terminate at χ ≤ 4, and then Lemma 2 finishes. I found no argument for Conjecture R.

### 8. Attempts at a direct counting argument for "C(c) is never complete for k ≥ 5" (fails)
The prompt's counting idea cannot work, by Prop. 6. Still, the following true bounds are recorded:
- Each colour a has deg_C(a) ≤ 5|A|, where A = c^{-1}(a). The C-neighbours of a are of two kinds:
  - colours of N(A), and the colours π(x), σ(x) for x ∈ A: ≤ 2|A| in total, since c(N(x)) = {π(x), σ(x)};
  - for each v ∈ N(A), the colour of N(v) other than a: ≤ |N(A)| ≤ 3|A|.
- Hence a stuck k-colouring has every class of size ≥ (k−1)/5, and n ≥ k(k−1)/5.

These bounds are far from contradicting k = 5 (the prism has classes of size 2).

## What was actually proved (precise)
1. **Lemma 1:** e_PP = e_SS + n/2 in every 2-homogeneous colouring of a cubic graph.
2. **Lemma 2:** for any map φ, φ∘c is 2-homogeneous iff φ properly colours C(c). Hence h(G) = min_c χ(C(c)), and naive merging succeeds from c iff χ(C(c)) ≤ 4.
3. **Lemma 4 (Type Lemma):** h(G) = min over admissible types s of χ(H_s). Every colouring of type s has χ(C(c)) ≥ χ(H_s), so a bad type (χ(H_s) ≥ 5) can only be repaired by changing singles. The formula was checked computationally against the independent h-values for n ≤ 12.
4. **Lemma 5:** an exact criterion for recolouring a single vertex.
5. **Prop. 6:** the pentagonal prism has a 2-homogeneous 5-colouring with complete conflict graph K_5. By exhaustive search it is a smallest example; n = 10 is minimal, together with 5 other graphs on 10 vertices, one of them bipartite.
6. **Prop. 7:** for every odd t ≥ 3, the Möbius ladder M_{4t} has a 2-homogeneous colouring with χ(C) ≥ 5. So naive merging fails on infinitely many graphs.
7. **Prop. 8:** a characterisation of involution-type colourings (even 2-factor plus a matching with no edge inside a cycle). By computation, 4 colours are not always reachable inside this class; M_12 is the smallest example.

**Problem 5.1 itself is NOT proved.**

## What blocks the rest
- Plain merging is provably insufficient (Props. 6–7), so a genuine recolouring lemma is needed. By the Type Lemma, any such lemma must change the single map s at some vertices.
- Single-flip moves through admissible types are useless in most cases: most bad types are isolated, because most vertices are frozen (Lemma 5). The change therefore has to be a *coordinated multi-vertex* change (Hamming distance up to 5 in types at n = 12).
- I could not find a structural description of which coordinated changes always exist (Conjecture R). Kempe-type swaps along 2-coloured components do not preserve 2-homogeneity in general: a vertex outside the component can have neighbours of colours a and b in different components.
- There is also no known *a priori* constant bound on h(G) when it is finite. The merge approach would give one if χ(H_s) were bounded for some admissible s. But H_s is a union of n triangles on the classes of ≡_s, which can be huge (e.g. whole parity classes of a 2-factor cycle in the involution case), so its degrees are unbounded.

## Useful lemmas (independently checkable, with proofs)
All are proved in full above:
- Lemma 1 (half-edge count).
- Lemma 2 (exact merge criterion).
- Lemma 4 (Type Lemma: h(G) = min_s χ(H_s); colourings of type s ≡ proper colourings of H_s). This is the cleanest reformulation of Problem 5.1:

  > *Problem 5.1 ⇔ every cubic graph with an admissible type has an admissible type s with χ(H_s) ≤ 4.*
- Lemma 5 (single-vertex recolouring rule).
- Prop. 6 (pentagonal prism, C = K_5).
- Prop. 7 (Möbius ladders M_{4t}, t odd: χ(C) ≥ 5, via α(Cay(Z_{2t}, {±1, ±(t−1), t})) ≤ (t−1)/2).
- Prop. 8 (involution-type characterisation).

## Computational evidence (if any), with file paths
All files are in `/data/code/conjecturesgobrr/problems/luzar-sotak-2-homogeneous-cubic-four-colours/compute/recolouring/`. Graphs come from nauty `geng -c -d3 -D3`, and SAT is pysat CaDiCaL 1.5.3. Every SAT model is re-checked by a plain checker, and stuck models are also checked for a complete conflict graph.
- `stuck.py`: finds stuck colourings (exactly k colours used, C(c) = K_k). Results are in `stuck_n{6,8,10,12}.json`:
  - n = 6, 8: none;
  - n = 10: 6 graphs (k = 5);
  - n = 12: 37 graphs with k = 5 and 5 graphs with k = 6.
  - n = 14 (k = 5, 6 only): 356 graphs have a stuck 5-colouring and 67 graphs have a stuck 6-colouring (out of 509 connected cubic graphs on 14 vertices). Log in `stuck_n14.log`, data in `stuck_n14.json`.
- `recolour.py`: enumerates all stuck colourings up to colour permutation and computes one(c) and d(c). Output in `recolour_n10.{log,json}` and `recolour_n12.{log,json}`.
- `typegraph.py`: enumerates all admissible types and χ(H_s), and cross-checks the h-distribution (`types.log`, n = 6..12).
- `flips.py` / `flips.log` give flip distances. `hamming.py` / `hamming.log` give Hamming distances from bad to good types.
- `involution.py`: involution-type colourings, n ≤ 14 (table in §6).
- `family.py`: Prop. 7 family, χ(C(c)) for m ≤ 40. `family_dist.py` / `family_dist.log` give d(c) and the type distance for m ∈ {5, 6, 10, 14, 18, 22}.
- Compute footprint: ≤ 2 cores. The longest single run was the n = 14 stuck search.
