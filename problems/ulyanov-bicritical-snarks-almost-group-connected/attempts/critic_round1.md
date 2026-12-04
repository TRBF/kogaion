# Critic, round 1: Ulyanov Problem 7.1 (bicritical snarks are almost-Z2^2- and almost-Z4-connected)

Date: 2026-12-01. Scratch code and logs: `attempts/critic_scratch/` (`kc_test.py`, `kc_nb.py`, `gkc_test.py`, `kc26.txt` to `kc32.txt`). Peak RAM well under 1 GB.

## 0. Statement fidelity
None of the three attempts claims to prove Problem 7.1. All three use the source's definitions verbatim: snark = cubic, class 2, cyclically 4-edge-connected, girth >= 5; ∂f = out − in; almost-A-connected = every zero-sum b ≠ 0 is admissible. No statement drift. The only "FULL" claims concern the converse direction and 2-point supports. Those are correct, but they are essentially already in the literature (§2).

## 1. Per-claim audit

### Solver A
| Claim | Weakest step checked | Verdict |
|---|---|---|
| Lemma 5(a,b) (extending a colouring of G−x−y) | Common neighbour of x,y (degree 1 in G−x−y, bijection); the x~y case: the colours of the two non-xy edges do not depend on the choice for xy, so a rainbow choice is available unless they are equal | CORRECT |
| Thm A(i) Z2^2, 2-supports | ⇐ needs G class 2 (stated) | CORRECT |
| Thm A(ii) Z4, 2-supports | Orientation: a new edge v→u with value c gives ∂ = c−c at u and −c+c at v. Tutte's flow-count independence holds for multigraphs (u~v gives a parallel edge). Z2^2→Z4 via two even subgraphs: λ_1(α)=0 forces λ_2(α)=1, so F(e)=±2=2. Odd values come from negation. Only zero-sum 2-supports in Z4 are c(1_u−1_v), so all three are covered | CORRECT |
| Cor A1/A2 (converse; reformulation) | Immediate | CORRECT, but not new (§2) |
| Thm B (|S|≤4, G[S] connected; criticality suffices) | g(xy)=D(y)=b(y)+α ≠ α because y∈S. For other tree edges, x and y lie on the same side, so g(e) is independent of σ. Each constraint kills exactly 2 of 6 permutations, there are at most 2 constraints, so ≥ 2 permutations survive | CORRECT |
| Thm C (|S|=3 with an edge) | Both subcases p=m and p≠m give three distinct values; S3 is regular on injective triples | CORRECT |
| Thm D (|S|=3, distance 2) | Fail-pattern algebra: both d_1 fail ⇔ s=t∉{c'}, which I checked by hand. Kempe step: P lies in G−w−y and x has degree 1 there. u_2 has exactly one edge to {w,y} coloured in {a,c'} (also when u_2 is adjacent to both w and y). All three cases for e_2 leave no fail pattern | CORRECT |
| Lemma P | Choice of σ is always possible | CORRECT |
| "Naive Kempe repair fails at n=26" | Concerns a single colouring, not KC; see §3 | CORRECT as stated, does not refute KC |

### Solver B
| Claim | Weakest step checked | Verdict |
|---|---|---|
| Thm 1 (criterion ★, both groups) | Z4 component sum: Σ_K σ = 0 needs every H-edge inside one component (true). 2(3|K|−2|H[K]|) ≡ 2|K| (mod 4). |T∩K| is even, so dividing by 2 is legal. Z2^2: c_H = 1+t. Join lemma: peel leaves of a spanning forest | CORRECT |
| Cor 2 (good T ⇒ all b with that T admissible) | Z4: Σβ ≡ |T|/2 is exactly the bit-1 part of the zero-sum condition | CORRECT |
| Cor 3(a–c) | (a) zero patterns coincide. (c) needs Bad ⊆ {∅} | CORRECT |
| Prop 4 (JLPT Fourier count) | Edge factor Σ_{a≠0}χ_u(a)χ̄_v(a) = |A|[χ_u=χ_v]−1; components give |A|[b(K)=0]. Valid for every zero-sum b, including nonzero b | CORRECT (classical) |
| Thm 5, Thm 6 | (d)⇒(a) for a=1: β=1_v, so |K_0| is even, the same condition as Z2^2 with β=0 | CORRECT; not new (§2) |
| Thm 7 (reduction to C1∧C2; C2 for |V∖S| ≤ 8) | The nine-point theorem (Holton–McKay–Plummer–Thomassen 1982, every 9 vertices of a 3-connected cubic graph lie on a cycle) is correctly recalled. Snark ⇒ 3-connected is correct | CORRECT, but **(C2) is redundant**: (C1) alone implies 7.1. For Z2^2, 2·1_S = (0,1)1_S is mapped by some σ ∈ GL(2,2) to (1,0)1_S, whose T = S is good under (C1). Z4 on {0,2}^V then follows by Cor 3(a). The compute report's "Lemma 3 + Corollary" already uses this. Equivalently, (C2)(S) ⇔ ∃H with odd(H)=S and every component of (V,H) of even order |
| Cor 3(d) | Marked GAP by B | Correctly labelled open |

### Solver C
| Claim | Weakest step checked | Verdict |
|---|---|---|
| Lemma K | (λ,μ) is bijective; reversing one D-cycle shifts g by 2 on that cycle | CORRECT |
| Thm 1 / Cor 2 (C1, C2) | Adjacent case: p1+p2 = r1+r2 forced. Z4 part as in A | CORRECT; not new (§2) |
| C3: 7.1 ⇔ "class-2 cubic, all 2-supports admissible ⇒ all" | Needs "bicritical class-2 cubic ⇒ cyclically 4-edge-connected, girth ≥ 5". This is Máčajová–Škoviera 1709.08111 Cor. 3 (from Nedela–Škoviera): every *critical* snark in their broad sense (connected cubic class 2) has this property, and bicritical implies critical (bicritical also forces connectivity) | FIXABLE GAP (cite MS Cor. 3; then CORRECT) |
| C4 = Lemma 4 (3-supports: group- and value-independent; G+w criterion) | (iii)⇒(v): conservation at w gives g(ws)+g(ws') = 2, so they are equal odd values. Sign at s: ∂_G(s) = g(ws) with ws oriented w→s. Six Z4 patterns {1,1,2},{3,3,2} | CORRECT. (Also follows from Prop 4: the zero patterns of (1,2,3) in Z2^2 and (1,1,2) in Z4 coincide) |
| C5 = Lemma 5 + Thm 6 | H_d-degrees at x: 1 or 3, never even. d ∉ {0,c,f0(xz)} exists | CORRECT (same content as A's Thm C, plus Z4) |
| Lemma 7 (c·1_S ⇔ cycle family) | Cycles entirely inside S are allowed (zero switches). Chords get colour c | CORRECT (= B's C2) |
| §5 separation constraints | b' = b + d(1_x+1_w) has b'(x) = b(x)+d ≠ 0 | CORRECT (not claimed as a result) |

**Summary of §1:** I found no WRONG step. Every PROVED claim survives. The only gaps are C3's citation and B's redundant (C2). "Criticality is enough" (A, Thm B) is legitimate: only adjacent pairs inside S are used.

## 2. The common core lemma, and novelty
The lemma reads: for class-2 cubic G and u ≠ v, a nonzero zero-sum b supported on {u,v} is admissible ⇔ G−u−v is 3-edge-colourable. Equivalently, one such b is admissible ⇔ all three are.

- The possible values are exactly b(u) = c, b(v) = c with c ∈ K for Z2^2, and b(u) = a, b(v) = −a with a ∈ {1,2,3} for Z4. Both forward directions and both backward directions check out, including adjacent u,v (A Lemma 5(b), C's p1+p2 = r1+r2 argument) and the Z4 sign convention.
- **It is already known in substance.** Máčajová–Škoviera, "Critical and flow-critical snarks coincide" (arXiv:1709.08111), Theorem 4: (i) G−{u,v} is 3-edge-colourable ⇔ (iii) G/{u,v} (u,v identified) has a nowhere-zero 4-flow. Their Theorem 6 says bicritical ⇔ 4-vertex-critical, which is why the House of Graphs lists used here are called `4_vertex_critical_snarks`. A nowhere-zero A-flow on G/{u,v} is exactly an f on G with ∂f(u) = −∂f(v). For class-2 G this value is nonzero, so it is precisely a 2-supported admissible boundary.
- Hence "almost-A-connected ⇒ bicritical" (the converse of 7.1) is a two-line corollary of MS Theorem 4. The only genuinely added detail is value-independence: all three values work, via S3 for Z2^2 and the Lemma K parity/sign control for Z4. This detail is easy.
- **Ledger consequence:** the converse must be recorded as "known (immediate from MS17 Thm 4)", not as a new result.

## 3. KC vs. solver A's n = 26 failure: resolved, no contradiction
- A's experiment tests *one fixed colouring* plus one Kempe switch at z. KC quantifies over *all* realizations f0 of c(1_x+1_y).
- I re-measured on graph index 5 of `4_vertex_critical_snarks.26.g6` (20 random non-adjacent pairs, ≤ 2000 colourings each). In 436 of 69,888 (colouring, z) instances, z lies in neither K_d. So locked single colourings do exist.
- KC itself holds there: `kc_test.py`, exact enumeration, stopping per pair once the cover is full. Every pair's union of K_d(f0) over realizations is all of V.
- **New evidence (critic):**
  - KC holds for every pair in **all** bicritical snarks on 26 (111), 28 (33), 30 (115) and 32 (13) vertices: `kc26.txt` to `kc32.txt`.
  - KC also holds for **every colourable pair** in **all** non-bicritical snarks on 20, 22 and 24 vertices, and in the first 60 on 26 vertices (`kc_nb.py`).
  - It holds as well in the 7 class-2 cubic graphs on 10–12 vertices from C's list, which have triangles and bridges.
  - Only non-colourable pairs fail, trivially, because they have no realizations.
- So the data suggest that **KC needs no bicriticality at all**: it appears to be a general fact about class-2 cubic graphs.
- An equivalent form, easy to prove: KC(x,y;z) ⇔ some realization g of a boundary supported on {x,y,z} has z in the component of x or y in H_{g(z)}(g). (⇒: f = f0 + d·1_P leaves P inside H_d(f). ⇐: add g(z) along that path.)

## 4. Conjecture B (= B's C1: every nonempty even T is odd(H) for a connected spanning H)
- C1 alone implies 7.1 for both groups (§1, B Thm 7 comment).
- C1 is a Hamiltonicity-type property. For |T| = 2 it requires, for every pair u,v, a spanning connected subgraph with all degrees 2 except deg(u), deg(v) ∈ {1,3}: a Hamiltonian u–v path, a lollipop, a theta or a dumbbell. For T = ∅ it would be a Hamiltonian cycle, which explains Bad ∋ ∅.
- Partial lever: if G−w is Hamiltonian, then C + wa, C + wa + wb and C + wa + wb + wc realise T = {w,a}, {a,b} and {w,a,b,c} for neighbours a,b,c of w. So hypohamiltonian snarks satisfy C1 for these local T.
- But bicritical ⊋ hypohamiltonian (Steffen), and C1 for distant pairs is a "Hamiltonian-connected-with-defects" statement. I know no tool for it in cyclically 4-edge-connected cubic graphs:
  - Jaeger/JLPT need 2 edge-disjoint spanning trees, impossible in cubic graphs;
  - Fleischner-type spanning-even-subgraph results concern 4-connected or square graphs.
- Assessment: C1 is plausibly **harder** than 7.1 and of a different (Hamiltonian) nature. It is not a good proof target.
- The weaker statement needed for Z2^2 is: ∃H with odd(H) = T(b) and Σ_K β ≡ |K| on every component (★ with ε = 0). It allows disconnected H and is colouring-flavoured.

## 5. Generalised Kempe cover (critic's experiment)
GKC(b',x,d): for every admissible b', x ∈ supp b', d ∉ {0, b'(x)}, every w ∉ supp b' lies in comp_x(H_d(f')) for some realization f' of b'. Together with its constant-boundary variant GKC0 (x,w ∉ supp b', d = c, b' = c·1_{S'}), it gives 7.1 for Z2^2 by induction on |supp b|:
- non-constant b: pick b(x) ≠ b(w), set b' = b + b(w)(1_x+1_w);
- constant b: set b' = b + c(1_x+1_w).

The base case is bicriticality, and KC is exactly GKC restricted to |supp b'| = 2.

Tests (`gkc_test.py`, random b' with |supp| ≤ 12, about 2000 (b',x,d) triples per graph, exact enumeration where the realization count was below 4000):
- **0 failures** on Petersen, both Blanuša snarks, the bicritical snarks on 20 and 22 vertices, graphs 5 and 17 at n = 26, and graph 3 at n = 28.
- GKC0: 0 failures on the same graphs.
- GKC is not vacuous: it **fails** in the first non-bicritical 24-vertex snark (4 failures with exact enumeration, 178 realizations).

## 6. Verdict and round-2 recommendation
Single most promising unexploited lever: **prove KC as a theorem about all class-2 cubic graphs** (if G−x−y is 3-edge-colourable, then for every z some realization of c(1_x+1_y) has z in a {c,t}-Kempe component of x). Reasons:
1. The data indicate that KC needs no bicriticality. Because it is universal, a minimal-counterexample argument can use 2- and 3-edge-cut reductions (a colourable 2-pole or 3-pole has free recolourings), which bicriticality-specific arguments cannot.
2. KC gives the full 3-support case for **both** groups at once, via C's Lemma 4.
3. KC is the base case of GKC, a data-supported induction hypothesis that would yield all of 7.1 for Z2^2.
4. A's Theorem D proof (distance 2) is in effect a KC proof for z at distance 2 from {x,y}'s pair partner, using a Kempe path ending at N(w) ∪ N(y). A distance induction carrying the GKC-strength hypothesis is the natural extension.

Also worth one cheap computer step before round 2: search for KC counterexamples in class-2 cubic graphs **with** 2- and 3-edge cuts (glued from colourable 2-poles and 3-poles). If KC fails there, KC must use cyclic 4-connectivity or bicriticality, which narrows the proof.

Z4 beyond 3-supports remains untouched. The available tool is Prop 4 (equal counts for equal zero patterns), which needs a pattern-matching Z2^2 boundary. That is not always available (e.g. Z4 b = 1_{a,b,c,d}).

Not STALLED: there is a concrete, falsifiable, data-backed lemma (KC) with a clear role.
