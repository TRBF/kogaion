# Verification report: Covering Lemma (Lemma 4, attempts/02-recursive-probabilistic.md §4)

Scope: statement.md, §0 notation, §4 (construction, Lemma 4 and its proof, the exact formula, Lemma 5). The verification.md file and other agents' reports were not read.

## Statement fidelity: MATCHES (for the role the lemma plays)
The lemma is a tool, not the problem. It is used to certify that the lifted 1-factorization M^tau of Q_d has every 3-union connected, which gives r(d) <= 3. Together with the known r(d) >= 3 (Laufer), that gives r(d) = 3. The certificates only need the "if" direction (Gamma_S connected and cycle labels span ker L imply M_S connected), and that direction is sound. The "only if" direction and the exact count are also correct.

## Checks performed
1. **Hypotheses.** The a_i must be distinct and nonzero, so that Gamma is simple and d-regular, the local map on edges is a bijection, and there are no loops. They must also span, so that L is onto, every fibre is a nonempty coset of C, and dim C = d - m. All 49 certificate files (base*_m*_d*.txt) satisfy this: the a_i are distinct and nonzero, rank(A) = m, and every a_i has odd weight. The verifier asserts 0 < a < N, but it does not assert distinctness or spanning. Neither is needed for soundness:
   - Repeated a_i: the colouring is indexed by (vertex, label), so it is a labelled multigraph, and the lemma still holds for it (checked below).
   - rank(A) < m: Gamma would be disconnected, so the "Gamma_S connected" test fails. The verifier is therefore conservative.
2. **Well-definedness and properness of the lift.** Both endpoints of {x, x+e_i} see the base edge {L(x), L(x)+a_i}, and since the labels are distinct the label pins down which edge it is. At x, the d colours are the tau-colours at L(x), which are all distinct. So each colour class is a perfect matching. Correct.
3. **Covering map.** At x, the edges in directions i map bijectively onto the edges at L(x) with label i. Colours are preserved, so this restricts to a covering M_S -> Gamma_S. Unique path lifting holds.
4. **Deck group and fibre.** The translations by k in C preserve L, so they preserve the colouring and M_S. They act simply transitively on each fibre, which is x0 + C.
5. **Monodromy.** The lift of a walk W from x0 ends at x0 + lambda(W). Conversely, any path from x0 to x0+k projects to a closed walk with lambda = k. So the component of x0 meets the fibre in exactly x0 + {lambda(W) : W a closed walk at y0}.
   - This set equals Lambda_K, defined using all cycles. lambda of a closed walk equals lambda of its odd-multiplicity edge set, which is a cycle-space element, i.e. an edge-disjoint union of cycles. In the other direction, every cycle is realised by a closed walk: go out to it, around it, and back.
   - So "all cycles", "all closed walks" and "a fundamental-cycle basis" all give the same span.
   - Base point: the potential formula p(y) + p(z) + e_i is exactly lambda of the fundamental cycle of the non-tree edge {y, z}, because the tree paths to the common ancestor cancel. Correct.
   - Lambda_K is contained in C because L(lambda(W)) is the sum of the a_i along a closed walk, which is 0.
6. **Counting.** Every vertex over K reaches the fibre over y0 by lifting a path. Two fibre points x0+k and x0+k' are joined iff k + k' is in Lambda_K, by applying the deck translation by k. So the components correspond to C/Lambda_K, and there are 2^{(d-m) - dim Lambda_K} of them. The exponent is correct, given dim C = d - m (this uses spanning).
7. **Part (iii).** Every pi^{-1}(K) is nonempty because L is onto. So the union is connected iff there is a single base component and Lambda = C. Correct.
8. **Independent recomputation.** I wrote my own checker, /tmp/vlA/chk.py, which shares no code with the authors' scripts. It uses m = 2..4 and d = m..9, and builds random proper base colourings by Kempe swaps starting from the label colouring. Some trials deliberately use repeated a_i (multigraph bases). It tests random colour sets S of every size 1..d. Results: 1924 and 1758 cases over two seeds, 0 mismatches between BFS in Q_d and the formula.
9. **Lemma 5.**
   - (a) Gamma_S is cubic and simple, with cycle rank N/2 + 1, so the condition N/2 + 1 >= d - m is correct.
   - (b) Some ker L vector has a 1 in coordinate i iff a_i is in span{a_j : j != i}. Every triple S must then meet label class i, so at most 2 colours are absent from label class i. That gives >= d - 2 colours and N/2 >= d - 2. Correct.

## Issues found
1. §4 "Construction", the converse sentence "every C-invariant 1-factorization arises this way (take m = d, L = id ...)": this only holds when C = ker L for some distinct nonzero a_i, i.e. when C has minimum distance >= 3. The parenthetical is muddled. It is not used anywhere. Severity: MINOR.
2. Proof of (ii): it shows that the component of x0 meets the fibre in x0 + Lambda_K, then says "components correspond to cosets". The step "the same holds at the other base points x0 + k" uses C-invariance (deck translations preserve M_S), and this is left implicit. Severity: MINOR (the step is immediate).
3. "Lambda_K ⊆ C" is asserted without its one-line reason (L(lambda(closed walk)) = 0). Severity: MINOR.
4. The hypotheses "distinct" and "spanning" are not asserted by base_verify.py. I checked them directly for all certificates, and they hold. In any case, a violation would either leave the lemma valid (repeated labels, multigraph) or make the check fail (non-spanning). Severity: MINOR, no effect on soundness.

No FATAL issues and no GAP issues found. The suspected trouble spots were checked and are fine:
- the exponent (d - m) - dim Lambda_K;
- multiple edges (excluded by hypothesis, and harmless anyway because edges are label-indexed);
- loops (excluded by a_i != 0);
- the base point and spanning-tree handling;
- cycles vs closed walks.

## Verdict: CORRECT
Lemma 4 and its proof are correct. The construction is a well-defined 1-factorization. The count formula is right, and the "if" direction used for the certificates is sound.

## Confidence: high (~95%)
This is a standard covering-space and voltage-graph argument (an F_2^d-voltage lift with group C), and every step was checked by hand. An independent brute-force recomputation, including multigraph bases, found 0 mismatches in about 3700 cases. Not covered here: whether each certificate actually passes the check, i.e. whether the claim r(d) = 3 for d <= 54 holds. That depends on running the verifier, which was outside this task.
