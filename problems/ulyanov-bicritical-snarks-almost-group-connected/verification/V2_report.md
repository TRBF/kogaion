# Verification report (V2, adversarial): claims.md

Read only: statement.md, lit_check.md, claims.md. No attempts/, lemmas.md, or compute/ code was read.
My own scratch code is in `verification/V2/`. It uses nauty geng (built locally from `tools/nauty.tar.gz`, because the shipped binary is a Linux ELF), networkx, and pysat/CaDiCaL.

## Statement fidelity: MATCHES (for what is claimed)
- claims.md uses the source's definitions: snark = cubic, class 2, cyclically 4-edge-connected, girth >= 5; the boundary is out minus in; "almost-A-connected" means every nonzero zero-sum b is admissible. For a class-2 graph this is exactly the source's "all boundaries admissible except ∂f = 0", because b = 0 is never admissible (L0.5).
- The document says the problem remains OPEN. It does not claim a proof of 7.1. Nothing is overstated in the items I checked.

## Section 0 (L0.1–L0.10): CORRECT (confidence high)
- L0.2, L0.3: correct.
- L0.4 (JLPT count): I re-derived the character expansion. The sum over a ≠ 0 is |A|[χ_u = χ_v] − 1, and the powers |A|^{|F| − n + c(F)} are correct. Loops are correctly excluded.
- L0.5: correct.
- L0.6: correct.
- L0.7: correct.
  - D ∪ C = E holds because μ(κ) = 1.
  - g = χ_D + 2χ_C is odd exactly on D, and equals ±2 = 2 on C∖D.
- L0.8 (★): I checked it line by line.
  - Z2^2: c_H = 1 + t.
  - Z4: Σ_K ∂f_H ≡ 2(3|K| − 2|H[K]|) ≡ 2|K| (mod 4); the step from this to Σ_K c_H uses that |T∩K| is even.
  - **Numerical check** (`V2/test_criterion.py`): I compared brute force over all f ∈ {1,2,3}^E against the set of b produced by (★) over all H ⊆ E. I ran this for every connected cubic graph with n ≤ 8 (8 graphs) and for the Petersen graph, in both groups. The sets are identical in every case. Petersen gives 262143 = 4^9 − 1 admissible boundaries in each group.
- L0.9, L0.10: correct. The zero-sum bookkeeping is right: for Z4, Σβ ≡ |T|/2 is the 2-bit of Σb, using that n is even.

## Item 1 (lemmas and Corollary 1.5): lemmas CORRECT; computation partly re-checked
- **Lemma 3** (projection): T(σ∘b) = T_d(b) when σ(d) = 2. Correct.
- **Corollary 1.5:** correct. The T = ∅ case is handled by the swap σ in Z2^2 and by L0.10 in Z4.
- The remark "∅ ∈ Bad for every class-2 G" is correct: a connected spanning even subgraph of a cubic graph is a Hamiltonian cycle.
- **Independent Bad(G) computation** (`V2/bad_check.py`, `bad_exact.py`). This method is different from the pipeline's meet-in-the-middle method.
  - Every T covered by (random spanning tree ∪ any set of cotree edges) is good. This is a sound certificate.
  - Every T left uncovered was then decided exactly, by enumerating the whole coset H0 + cycle space and testing each member for connectivity.
  - Results:
    - Petersen: Bad = {∅}.
    - Both bicritical class-2 3-edge-connected girth-5 graphs on 18 vertices (the Blanuša snarks): Bad = {∅}.
    - n = 20: among the 13 class-2, 3-edge-connected, girth ≥ 5 graphs, exactly one is bicritical (its 190 pairs all colourable), and exactly that one has Bad = {∅}.
  - This agrees with Theorem 1(a) for n = 10, 18, 20 and with the count "1 bicritical at n = 20".
- **Not re-checked:** n ≥ 22, and the completeness of the HoG lists for n = 24–32. claims.md correctly marks the latter as taken on trust. The non-monotone counts 111/33/115/13/40328 are not evidence of an error: the pattern by residue of n mod 4 is plausible. I could not confirm the counts from the primary source.
- **MS Theorem 6 citation:** checked in the arXiv source (`flowcrit3.tex`). "Bicritical ⇔ 4-vertex-critical" holds for an arbitrary snark. Correct.

## Item 2 (Theorem 2.1, Corollary 2.2, Remark 2.3): CORRECT (confidence high)
- The forms of the 2-point boundaries are correct: c(1_u+1_v) in Z2^2, and a·1_u − a·1_v in Z4.
- (iii)⇒(i) in Z4 via G+e: the signs are right (e goes v→u, so the vertex balance is 0 at both u and v). Restricting a Z2^2-flow h on G+e gives the boundary h(e)(1_u+1_v). Correct.
- (i)⇒(ii) in Z2^2:
  - Non-adjacent case: uses simplicity and class 2. Correct.
  - Adjacent case: a1 + a2 = r1 + r2 = s'. If s' ≠ 0, setting t = s' gives a nowhere-zero flow, which is impossible; so a1 = a2 and r1 = r2. Correct.
- (i)⇒(ii) in Z4, a = 2 versus odd a: apply L0.7 with κ = c to get g(e) = 2, and with κ ≠ c to get g(e) odd, then negate if needed. The orientation bookkeeping (∂_G g(u) = g(e), ∂_G g(v) = −g(e)) is correct.
- **Numerical check** (`V2/test_thms.py`):
  - Graphs: every connected class-2 cubic graph with n ≤ 16, including bridged and triangle-containing ones. Results: 7 graphs with n ≤ 12, plus 34 with n = 14 and 212 with n = 16, 253 graphs in total (`V2/thms_14_16.log`: "class2 graphs tested 246 fails 0"). Also the 3 class-2 3-edge-connected girth-5 graphs on 18 vertices.
  - Test: for every pair u, v, colourable(G−u−v) equals admissibility of every one of the 3 Z2^2 values and the 3 Z4 values.
  - 0 failures.
- **Remark 2.3:** verified against the MS source.
  - Corollary 3 (critical ⇒ cyclically 4-edge-connected, girth ≥ 5) and Theorem 4 (G−{u,v} colourable ⇔ G/{u,v} has a nz 4-flow) are as quoted.
  - Caveat (MINOR): MS's "snark" allows loops and multi-edges. The dumbbell graph is a "snark" in their sense and is vacuously bicritical, yet it has a loop. Their Corollary 3 implicitly excludes it. This is harmless here, because claims.md's cubic graphs are simple.
  - The argument "bicritical ⇒ connected" is correct. Separately, a bridged cubic graph is never bicritical: by the parity lemma, the side opposite the deleted pair with its dangling edge is uncolourable.

## Item 3 (small supports): CORRECT (confidence high)
- **Theorem 3.1:**
  - The Z4 zero-sum nonzero triples are exactly the arrangements of {1,1,2} and {3,3,2}. I checked this by hand.
  - The G+w construction is right in both directions.
  - (iii)⇒(v): L0.7 with κ = φ(wt) gives g(wt) = 2, and conservation at w then forces g(ws) = g(ws') ∈ {1,3}. Correct.
  - Numerically, all 12 boundaries agree on every triple of every test graph: 0 failures.
- **Theorem 3.2:**
  - E1 degree table: correct.
  - (b): f0 + d·1_P gives the values c+d, c, d at x, y, z. Correct even when P passes through y.
- **Theorem 3.3 (KC at distance ≤ 2):** every case checked.
  - z ~ x: d ∉ {c, f(xz)} exists.
  - d(z,x) = 2 with common neighbour w = y: falls back to the adjacent case.
  - w ∉ {x,y}, t ≠ c: d = t works.
  - t = c: W is either comp_x(H_a), or a b/c Kempe cycle avoiding x and y. Swapping on that cycle preserves the boundary, leaves xw (colour a) fixed, and recolours wz to c, so d = b works.
  - Numerically (Corollary 3.4 test): 0 failures.
- **Corollary 3.4** and its bicritical-snark consequence: correct.
- **Theorem 3.5:**
  - The tree lemma is correct: ∂g(v) = Σ_{w≠v} D(w) = D(v) in characteristic 2.
  - g(xy) = D(y) = b(y) + 1, so f(xy) = b(y) ≠ 0.
  - The other tree edges number at most 2, each excluding at most 2 of the 6 permutations σ, so some σ survives.
  - The hypothesis is stronger than needed (only the leaf edge xy is used).
  - Numerically, every Z2^2 boundary on every connected 4-set S whose edges are all colourable pairs is admissible: 0 failures.
- **Lemma 3.6:** the construction of σ is well defined because r ≠ f(uv) and p ≠ p+q. Correct. Numerically: 0 failures.
- **Z4 consequences for |S| = 4 via Corollary 4.4:**
  - The argument that every 3-subset of a connected 4-set either induces an edge or has all three vertices adjacent to the fourth (hence pairwise at distance 2) is correct.
  - The 4-supports with all values odd in Z4 are correctly left open.

## Items 4–6 (skim)
- **Theorem 4.3:** I checked the zero-pattern proof by hand. Numerically, random b4 with |T| ≤ 2 against the shifted b2 (60 per graph) gave 0 mismatches.
- **Lemma 4.2, Lemma 4.5, Theorem 4.6:** correct. The congruences add over the blocks; Z' = Z △ R; summing over the blocks gives |R| ≡ |T|/2.
- **Proposition 5.2:** correct.
- **Theorem 5.3 and E1–E5:** correct, except a typo:
  - MINOR: E4's statement says "D ∪ W ⊆ comp_x", and W is undefined. The proof uses U = D ∪ {x}, and x ∈ comp_x holds trivially. It should read "D ⊆ comp_x(H_d(f°))".
  - (C1) ⇒ (ND) via σ(d) = 2 and L0.8: correct.
- **Item 6, Certificate A:** re-verified with my own SAT code.
  - 2 ~ 15, and G−2−15 is colourable.
  - G−2−6 and G−15−6 are not colourable.
  - Z2^2 (1,2,3) on {2,15,6} and Z4 (1,1,2) on {2,15,6} are both UNSAT.
  - d(6,2) = d(6,15) = 4.
- I did not re-check Certificates B and C, the counts 1360 versus 976, or the KC search extents.

## Issues found
1. E4 statement (Item 5): the undefined symbol "W" should be removed. MINOR.
2. Remark 2.3: MS's "snark" includes looped multigraphs (the dumbbell), so their Corollary 3 has an implicit exclusion. Within claims.md's simple-graph setting this has no effect. MINOR.
3. Item 1, n = 24–32: correctness rests on the completeness of the HoG lists, which is not re-derived. This is already disclosed in claims.md. GAP in coverage (disclosed), not an error.
4. Theorem 3.5: the hypothesis is stronger than needed. Cosmetic.

## Verdict per item
- §0: CORRECT (high).
- Item 1 lemmas and Corollary 1.5: CORRECT (high). Computation: consistent with my independent check at n = 10, 18, 20.
- Item 2: CORRECT (high).
- Item 3: CORRECT (high).
- Items 4–5: CORRECT on skim (medium-high). Item 6: Certificate A confirmed.
- I found no error that would change any status label.

## Confidence
High for §0 and items 2–3. Every step was checked by hand, and every claim was stress-tested with independent SAT and brute-force code on all class-2 cubic graphs with n ≤ 16 and on the girth-5 class-2 graphs with n = 18. The only tested condition that could fail and did not is the theorems' own statements.
