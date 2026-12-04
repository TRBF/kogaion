# Attempt: F, the Z4 half (transfer almost-Z2^2 ⇒ almost-Z4)

## Summary (3 lines)
Attempted: a transfer theorem "almost-Z2^2-connected ⇒ almost-Z4-connected" for class-2 cubic graphs, via solver B's criterion (★) rewritten as a covering problem over the partitions induced by T-joins.
Proved: (i) a per-T *shift lemma*: if a "shift set" R_T exists, the Z4 boundaries with odd-set T and the Z2^2 boundaries with first coordinate 1_T correspond bijectively, admissible to admissible. R_T always exists for |T| ≤ 2, for "solid" T, and for |T| = 4 unless all three pairings of T occur. (ii) Hence, for every cubic G, Z4 and Z2^2 agree boundary-by-boundary on |T| ≤ 2. If every nonempty T ∈ Bad(G) has a shift set, the non-admissible counts are equal and almost-Z4 ⇔ almost-Z2^2. (iii) The full transfer is equivalent to its restriction to bicritical snarks. (iv) Barrier: per-T covering data alone cannot give the transfer (abstract counterexample with three pairings).
Verdict: PARTIAL. The transfer theorem itself is NOT proved. What remains is bad T with |T| ≥ 4 and no shift set, which is exactly where the observed Z4/Z2^2 count differences sit.

## Statement as attacked (verbatim)
Problem 7.1 (Ulyanov, arXiv:2511.02892): "Every bicritical snark is almost-Z_2^2-connected and almost-Z_4-connected." Almost-A-connected: every zero-sum b: V → A with b ≠ 0 is ∂f for some nowhere-zero f: E → A (b = 0 is not, because G is class 2).
Strategy F, assigned target: show that for class-2 cubic G (or snarks, or bicritical snarks), almost-Z2^2 ⇒ almost-Z4, and ideally the converse.

## Notation (as in solver B)
- G = (V,E) is cubic, |V| = n (even), with a fixed orientation.
- Encode A ∈ {Z4, Z2^2} on {0,1,2,3}, where Z2^2 has 1 = (1,0) and 2 = (0,1).
- Each b: V → A is written b = t + 2β with t, β ∈ Z2^V, and T = supp t.
- For H ⊆ E, odd(H) is the set of odd-degree vertices of (V,H). 𝓗_T := {H ⊆ E : odd(H) = T}.
- p(H) is the partition of V into the vertex sets of the components of (V,H), including isolated vertices. 𝓟_T := {p(H) : H ∈ 𝓗_T}.
- Every block K of p ∈ 𝓟_T has |K∩T| even (handshake in the component).

Solver B's Thm 1 (audited CORRECT by the critic): a zero-sum b is A-admissible iff ∃H ∈ 𝓗_T such that for every component K of (V,H)
  Σ_{v∈K} β(v) ≡ |K| − ε|K∩T|/2 (mod 2), with ε = 1 for Z4 and ε = 0 for Z2^2.  (★)

## Argument

### Step 1. Covering reformulation
Put Z := V ∖ supp β. Then Σ_K β = |K| − |K∩Z|, so (★) becomes
  |K∩Z| ≡ ε|K∩T|/2 (mod 2) for every block K of p(H).  (★★)
Zero-sum conditions:
- Z2^2: |T| is even and Σβ is even. Since n is even, this means |Z| is even.
- Z4: |T| + 2Σβ ≡ 0 (mod 4), i.e. Σβ ≡ |T|/2, i.e. |Z| ≡ |T|/2 (mod 2).
- b = 0 ⇔ (T, Z) = (∅, V).

Say that p ∈ 𝓟_T *covers* Z for A if (★★) holds on every block of p. Then b is admissible iff some p ∈ 𝓟_T covers Z.

**Lemma 1.1 (coarsening).** Let p, q be partitions of V into blocks each meeting T evenly, with q coarser than p (every block of q is a union of blocks of p). If p covers Z for A, then so does q.
Proof. Let K' = K_1 ∪ … ∪ K_r with K_i blocks of p. Then |K'∩Z| = Σ|K_i∩Z| ≡ Σ ε|K_i∩T|/2 = ε|K'∩T|/2. The last equality is exact in the integers, because every |K_i∩T| is even. ∎
So only the maximal (coarsest) elements of 𝓟_T matter; call this set 𝓜_T. T is good iff the one-block partition {V} ∈ 𝓜_T, and then every Z of the right parity is covered (solver B's Cor 2).

### Step 2. The shift lemma
**Definition.** A *shift set* for T is a set R ⊆ V with |K∩R| ≡ |K∩T|/2 (mod 2) for every block K of every p ∈ 𝓜_T. (Only coarsest partitions are constrained; by Lemma 1.1 this suffices, because admissibility is decided by 𝓜_T alone.)

**Lemma 2.1 (shift lemma).** Let T be even and R a shift set for T. For β ∈ Z2^V, put b4 := 1_T + 2β ∈ Z4^V and b2 := (1_T, β + 1_R) ∈ (Z2^2)^V (first coordinate 1_T, second β + 1_R). Then:
(a) b4 is zero-sum in Z4 ⇔ b2 is zero-sum in Z2^2;
(b) b4 is Z4-admissible ⇔ b2 is Z2^2-admissible;
(c) β ↦ β + 1_R is a bijection of Z2^V. So, for this T, the non-admissible zero-sum Z4 boundaries with odd-set T correspond bijectively to the non-admissible zero-sum Z2^2 boundaries with first coordinate 1_T.
Proof.
- If T = ∅, then 𝓜_∅ consists of partitions whose blocks all have |K∩T| = 0, so R = ∅ is a shift set and the statement is solver B's Cor 3(a). Assume T ≠ ∅ below, or allow R = ∅ in that case.
- First, |R| ≡ |T|/2: sum the defining congruence over the blocks of any p ∈ 𝓜_T. The set 𝓜_T is nonempty, since 𝓗_T ≠ ∅ for even T in a connected graph. If G is disconnected, T must meet each component evenly, otherwise 𝓗_T = ∅ and both sides are non-admissible. Accordingly, assume 𝓗_T ≠ ∅.
- (a) Z4: Σβ ≡ |T|/2. Z2^2: Σ(β + 1_R) ≡ 0 ⇔ Σβ ≡ |R| ≡ |T|/2.
- (b) For b4, Z = V ∖ supp β. For b2, Z' = V ∖ supp(β + 1_R) = Z △ R. For every block K of every p ∈ 𝓜_T, |K∩Z'| ≡ |K∩Z| + |K∩R| ≡ |K∩Z| + |K∩T|/2. So p covers Z for Z4 (|K∩Z| ≡ |K∩T|/2) iff p covers Z' for Z2^2 (|K∩Z'| ≡ 0). By Lemma 1.1, admissibility is equivalent to covering by some p ∈ 𝓜_T, in both groups.
- (c) Clear. b4 = 0 ⇔ T = ∅ ∧ β = 0 ⇔ b2 = 0, because R = ∅ when T = ∅. ∎

**Lemma 2.2 (when shift sets exist).**
(i) If |T| = 2, T = {u,w}, then R = {u} is a shift set.
(ii) If T is *solid* (every p ∈ 𝓜_T has a block containing T), any R ⊆ T with |R| ≡ |T|/2 is a shift set.
(iii) If |T| = 4 and the pairings of T induced by the non-solid p ∈ 𝓜_T include at most two of the three pairings of T, a shift set exists.
Proof.
- (i) A block K meets T in ∅ or in T. In the first case |K∩R| = 0 = 0/2. In the second |K∩R| = 1 = 2/2.
- (ii) Each block meets T in ∅ or T. The second case gives |K∩R| = |R| ≡ |T|/2.
- (iii) For a non-solid p, each block meets T = {a,b,c,d} in ∅ or a 2-set, and the 2-sets form one of the pairings P1 = {ab|cd}, P2 = {ac|bd}, P3 = {ad|bc}. Say P3 does not occur. Take R = {a,d}. Each 2-set in P1 ∪ P2 differs from {a,d} and {b,c}, so it meets {a,d} in exactly one vertex, matching 2/2 = 1. Blocks containing all of T get |R| = 2 ≡ 4/2. Blocks with K∩T = ∅ get 0. The cases where P1 or P2 is missing follow by relabelling. ∎

**Theorem 2.3 (boundary-level agreement for |T| ≤ 2; any cubic graph).** Let G be a cubic graph and b4 = 1_T + 2β a zero-sum Z4-boundary with |T| ≤ 2. Then b4 is Z4-admissible iff the Z2^2-boundary (1_T, β + 1_R) is Z2^2-admissible, where R = ∅ if T = ∅ and R = {u} for a chosen u ∈ T otherwise. In particular, if G is almost-Z2^2-connected, every nonzero zero-sum Z4-boundary with |T(b)| ≤ 2 is admissible.
Proof. Lemmas 2.1 and 2.2(i). For the last sentence: b4 ≠ 0 ⇒ b2 ≠ 0 by 2.1(c). ∎
Remark. Via the JLPT count (solver B, Prop 4) the same choice even gives N_{Z4}(b4) = N_{Z2^2}(b2). For every K ⊆ V with |K∩T| even, K∩T ∈ {∅, T}, so b4(K) = 0 ⇔ Σ_Kβ ≡ [K ⊇ T] ⇔ Σ_K(β + 1_u) ≡ 0 ⇔ b2(K) = 0. For |K∩T| odd, neither sum is 0. The zero patterns are therefore identical on all K ⊆ V.

**Theorem 2.4 (conditional transfer, both directions; any cubic graph).** Suppose every T ∈ Bad(G) ∖ {∅} has a shift set. Then for every even T, Lemma 2.1 gives a bijection between the Z4-non-admissible zero-sum boundaries with odd-set T and the Z2^2-non-admissible zero-sum boundaries with first coordinate 1_T. For good T both sets are empty (B, Cor 2). Hence:
- #non-admissible zero-sum Z4-boundaries = #non-admissible zero-sum Z2^2-boundaries;
- G is almost-Z4-connected ⇔ G is almost-Z2^2-connected.
Proof. Every Z2^2-boundary has a unique first-coordinate support X. So the Z2^2 non-admissible set is the disjoint union over even X of the per-X sets, and likewise for Z4 over T. Sum the per-T bijections. 0 ↦ 0 is preserved, so "only 0 fails" transfers in both directions. ∎
This strictly extends solver B's Cor 3(c), which needs Bad(G) ⊆ {∅}. Theorem 2.4 allows bad T of size 2, bad solid T, and bad 4-sets with at most two pairings.

### Step 3. Reduction of the transfer to bicritical snarks
**Proposition 3.1.** Let G be a class-2 cubic graph. If G is not a bicritical snark, then G is neither almost-Z2^2- nor almost-Z4-connected; hence both implications almost-Z2^2 ⇒ almost-Z4 and almost-Z4 ⇒ almost-Z2^2 hold vacuously for G. So each transfer implication, over the class of class-2 cubic graphs, is equivalent to the same implication over bicritical snarks.
Proof. By solver B's Thm 5 (audited CORRECT; also immediate from Máčajová–Škoviera, arXiv:1709.08111, Thm 4), if some pair u ≠ v has G − u − v not 3-edge-colourable, G is neither almost-Z2^2- nor almost-Z4-connected. Then both implications hold vacuously. Otherwise G is bicritical. A bicritical class-2 cubic graph is connected: if G had two components, one would be class 2, and deleting u, v from another component would leave it intact. G is also critical (adjacent pairs). By Máčajová–Škoviera 1709.08111, Cor 3 (via Nedela–Škoviera), cited and checked by the critic (round 1, C3 row), G is cyclically 4-edge-connected with girth ≥ 5, i.e. a snark in the source's sense. **[Citation: taken from critic_round1 §1, row C3; I did not re-read the paper.]** ∎
Consequence: no transfer theorem for class-2 cubic graphs is easier than the same statement for bicritical snarks. In every bicritical snark computed (n ≤ 32 complete per HoG, 7 graphs at n = 34), Bad(G) = {∅}, so Theorem 2.4 applies there trivially. The data cannot discriminate between candidate transfer mechanisms on bicritical snarks. They can only be tested on non-bicritical snarks and general cubic graphs, where both properties fail anyway. So any test there is of a *boundary-level* or *per-T* transfer, which is stronger than the almost-level transfer.

### Step 4. Barrier: per-T covering data does not suffice
Per T, the Z2^2 question is: does ∪_{p∈𝓜_T} L_p ⊇ {Z : |Z| even}? Here L_p = {Z : |K∩Z| even ∀K ∈ p}. The Z4 question asks the same of the affine translates L_p + R_p, where R_p is any local shift for p. A per-T implication "Z2^2 covers ⇒ Z4 covers" is false for abstract set systems. Take V = T = {a,b,c,d} and 𝓜_T = {ab|cd, ac|bd, ad|bc}:
- Z2^2: every even Z is covered. ∅ and T are covered by any p; a 2-set Z is covered by the p having Z as a block.
- Z4: Z must satisfy |Z| ≡ 4/2 ≡ 0, and |K∩Z| ≡ 1 on both blocks. Z = ∅ fails for every p.
This is the configuration solver B mentioned in Cor 3(d). So a proof of the transfer must use more than the per-T family 𝓜_T. Either it uses graph structure that rules out "three-pairing" bad 4-sets without a shift set, or it couples different T. The latter is possible: the S3-symmetry of Z2^2 (Lemma 3 of the compute report) links X, Y and X△Y, while Z4 has only negation.

The data show that this barrier configuration really occurs in snarks, not only abstractly. In the 22-vertex snark with counts (1360, 976), the bad T without shift set are exactly the T where the per-T counts differ (see the computational section). In that graph the inequality goes the other way: Z4 is covered more often than Z2^2.

### Step 5. What would finish the Z4 half
By Theorem 2.4, almost-Z2^2 ⇒ almost-Z4 in G follows from either of:
(S) every T ∈ Bad(G) ∖ {∅} has a shift set; or
(C1) Bad(G) = {∅} (solver B; data-supported for all computed bicritical snarks).
Both are statements about the T-join structure of G, not about flows. (S) is strictly weaker than (C1) and holds (for all bad T) in all 5 non-bicritical 20-vertex snarks and 17 of the 18 non-bicritical 22-vertex snarks; it fails in the (1360,976) graph (48 of 67 nonempty bad T lack a shift set) and in the 24-vertex graphs with unequal counts. A conditional version that only uses the Z2^2 hypothesis per T:
(S') for every T ∈ Bad(G) ∖ {∅} without a shift set, the Z4 covering holds whenever the Z2^2 covering holds.
(S') was never violated in the data: no T was found with Z2^2 covered and Z4 uncovered (all snarks n = 20, 22; details below). **[GAP: (S) or (S') for bicritical snarks is unproved; it is the whole remaining content of the Z4 half.]**

## What was actually proved (precise)
1. Lemma 1.1 (coarsening) and the covering reformulation (★★) of solver B's Thm 1.
2. Lemma 2.1 (shift lemma): a per-T bijection Z4 ↔ Z2^2 preserving admissibility whenever a shift set exists.
3. Lemma 2.2: shift sets exist for |T| = 2, for solid T, and for |T| = 4 with ≤ 2 occurring pairings.
4. Theorem 2.3: in every cubic graph, a Z4-boundary with |T(b)| ≤ 2 is admissible iff an explicit Z2^2-boundary is, with equal flow counts. So almost-Z2^2 ⇒ every nonzero Z4 boundary with |T| ≤ 2 is admissible. Conversely, almost-Z4 ⇒ every nonzero Z2^2 boundary (x,y) with |supp x| ≤ 2 is admissible.
5. Theorem 2.4: if all nonempty bad T have shift sets, almost-Z4 ⇔ almost-Z2^2, with equal non-admissible counts.
6. Proposition 3.1: the transfer question for class-2 cubic graphs is exactly the transfer question for bicritical snarks (modulo the MS citation).
7. Step 4: an abstract obstruction showing that per-T arguments cannot prove the transfer without graph input.
NOT proved: almost-Z2^2 ⇒ almost-Z4 (or the converse) for bicritical snarks; (S); (S').

## What blocks the rest
- The only Z4 boundaries not handled are those with |T| ≥ 4, T bad and T lacking a shift set. For |T| = 4, "no shift set" forces all three pairings of T to be realised by coarsest T-join partitions, plus a linear dependency among the blocks. In bicritical snarks Bad = {∅} is observed, so no such T exists there in the data. Proving that requires Hamiltonian-type control of T-joins, i.e. (C1), which the critic judged harder than 7.1.
- Flow-level couplings (Kempe switches on a Z2^2 realisation to steer the component pairing of H1 = E_(1,0) ∪ E_(1,1)) were considered. A b/c Kempe switch changes H1, but I found no invariant controlling the resulting pairing.

## Useful lemmas (independently checkable, with proofs above)
- Lemma 1.1 (coarsening monotonicity, both groups).
- Lemma 2.1 (shift lemma) and Lemma 2.2 (existence of shift sets).
- Theorem 2.3 (|T| ≤ 2 agreement, with equal counts).
- Theorem 2.4 (conditional transfer).
- The quadratic identity behind the barrier: for even A, B ⊆ T, |A△B|/2 ≡ |A|/2 + |B|/2 + |A∩B| (mod 2). So q(K) = |K∩T|/2 mod 2 is linear on a family of blocks iff no dependency among the blocks has odd total pairwise T-overlap.

## Computational evidence
All scratch code is in attempts/F_scratch/.
- local_cover.py: per-T covering for Z2^2/Z4 on all connected simple cubic graphs with n ≤ 12 (geng built from tools/nauty.tar.gz). Results are in out_le10.txt and out_12.txt. Almost all of these graphs have Bad ∖ {∅} = ∅. The bridged ones fail everything in both groups. No per-T difference occurred.
- perT.py: per bad T, the number of uncovered Z for Z2^2 and Z4, on all non-bicritical snarks with n = 20 and 22 (Bad lists from compute/results). The sums match the compute pipeline's reported counts (+1 for b = 0) in every graph, an independent cross-check of the pipeline via a different method (T-join coset enumeration). Results: perT_20.txt, perT_22.txt. Only graph 16 at n = 22 (`U?`W@e?GKCGA?_?@G???O??g?@W?E??@cg??CG?G`, counts 1360/976) has differing T:
  - 16 four-sets with (uncov2, uncov4) = (24, 16);
  - 16 six-sets with (16, 0);
  - **no T with Z2^2 covered but Z4 uncovered**.
  (Correction to an earlier draft line: the differing T have sizes 4, 6 and 8: 16 four-sets with (24,16) and 16 sets of size 6 or 8 with (16,0); total difference 16·8 + 16·16 = 384 = 1360 − 976.)
- perT_R.py: shift-set existence (GF(2) solve over all blocks of all coarsest partitions). Results: perTR_22.txt, perTR_24.txt. See the "Data addendum" below.
- brute_shift.py: brute force over all 3^15 nowhere-zero f on two 10-vertex cubic graphs, one bridged with 255 bad nonempty T and one 3-connected. For every T with a shift set, Z4-admissibility of 1_T + 2β equals Z2^2-admissibility of (1_T, β + 1_R): 262,144 boundaries per graph, 0 mismatches. This checks Lemma 2.1 against actual flows, independently of Thm 1.
- Discrepancy note: compute/report.md lists 3 graphs with counts (4384, 4192) at n = 24, but results/snarks_24.jsonl contains 4 such non-bicritical graphs (indices 16, 19, 22, 36 among non-bicritical). So there are 6 differing graphs in total, not 5.

## Data addendum (perT_R.py)
- n = 20 (5 non-bicritical snarks): every nonempty bad T has a shift set (perTR_20.txt). Counts equal, as Thm 2.4 predicts.
- n = 22 (18 non-bicritical): 17 graphs: every bad T has a shift set (counts equal, consistent with Thm 2.4). Graph 16 (1360/976): 48 of 67 nonempty bad T lack a shift set. Among them, (uncov2, uncov4) ∈ {(16,0) ×16, (24,16) ×16, (8,8) ×16}. So "no shift set" does not force a difference, and every difference has uncov4 < uncov2. Every T with a shift set has equal per-T counts, as Lemma 2.1 predicts (cross-check: per-T sums from perT.py match the pipeline).
- n = 24, graph index 16 among non-bicritical (4384/4192): 26 of 75 nonempty bad T lack a shift set. Their (uncov2, uncov4) are (72,64) ×8, (16,0) ×8 and (64,64) ×10. The total difference 8·8 + 8·16 = 192 = 4384 − 4192 matches the pipeline.
- n = 24 graph 28 (7744/7232): 64 of 127 nonempty bad T lack a shift set. Their (uncov2, uncov4) are (72,64) ×16, (8,0) ×16, (16,0) ×16 and (64,64) ×16. The difference 128 + 128 + 256 = 512 = 7744 − 7232 matches the pipeline, and again uncov4 ≤ uncov2 per T. Graph 32 (7360/7232): not run (killed for time).
- Empirical pattern (all data): per T, uncov4(T) ≤ uncov2(T), and never uncov2(T) = 0 < uncov4(T). If this held in general (as a per-T statement for cubic graphs), it would give almost-Z2^2 ⇒ almost-Z4 at once. The barrier in Step 4 shows that such a statement needs graph input. **[OPEN CONJECTURE F*: for every cubic graph G and even T, the number of Z4-non-admissible zero-sum boundaries with odd-set T is ≤ the number of Z2^2-non-admissible ones with first coordinate 1_T.]** F* ⇒ (almost-Z2^2 ⇒ almost-Z4).

## Claims
- PROVED (any cubic graph): Lemma 1.1, the shift lemma 2.1, shift-set existence 2.2 (|T| = 2; solid T; |T| = 4 with ≤ 2 pairings), Theorem 2.3 (Z4 = Z2^2 boundary-by-boundary for |T| ≤ 2, including equal flow counts), and Theorem 2.4 (if all nonempty bad T have shift sets, then almost-Z4 ⇔ almost-Z2^2 and the non-admissible counts are equal).
- PROVED (modulo the MS 1709.08111 citation, checked by the critic): Prop 3.1. The transfer question for class-2 cubic graphs is the same as for bicritical snarks.
- PROVED: Step 4 barrier. Per-T covering data (the coarsest T-join partitions) cannot by itself imply Z2^2-covered ⇒ Z4-covered.
- NOT PROVED: almost-Z2^2 ⇒ almost-Z4 (or the converse) for bicritical snarks. The remaining case is exactly the Z4 boundaries with |T| ≥ 4, T ∈ Bad(G) and T without a shift set. Sufficient, unproved: (C1), (S), or Conjecture F*.
