# Verification report: r(d) = 3 for all 3 <= d <= 54 (attempts/02-recursive-probabilistic.md, section 5)

## Statement fidelity: MATCHES
Behague's Question 5 (Discrete Math 2019; Leader-60, Q2.1) asks for the least r such that SOME 1-factorization of Q_d has EVERY union of r distinct factors connected. The claim "r(d) = 3" needs two things.
- **Lower bound r >= 3.** If r = 2 worked, every pair would form a Hamilton cycle, so G[M] = K_d. Laufer/Behague Thm 1 (checked in compute/recursive/behague.txt, lines 72-76) says G[M] is bipartite for Q_d, d >= 2, so G[M] cannot be K_d when d >= 3. r = 1 is impossible trivially.
- **Upper bound.** One 1-factorization with every 3-union connected and spanning is enough. Monotonicity in r is automatic, because adding factors to a connected spanning union keeps it connected.

Both certificates (lifted bases and lit-check witnesses) were checked to be genuine 1-factorizations of Q_d with exactly d colours, each colour class a perfect matching.

## Proof check (Lemma 4, the Covering Lemma)
- **Well-definedness of the lift.** L(x + e_i) = L(x) + a_i, so both ends of {x, x+e_i} see the same base edge with label i. The certificates store tau per (vertex, label), so the condition needed is tau(y,i) = tau(y + a_i, i) and tau(y, .) a permutation of 0..d-1. I checked both conditions for every certificate. In all certificates the a_i are distinct and nonzero and span F_2^m (rank A = m), so there are no loops or parallel edges. (Even loops or parallel edges would be harmless with per-label indexing, but this case does not arise.)
- **Covering map.** The lift is a covering with deck group C = ker L acting by translation.
- **Component of x0 within its fibre.** It is {x0 + lambda(W) : W a closed walk at y0}, which is a subgroup of C. It equals the span of the fundamental-cycle labels: walk labels are additive mod 2 over edge multisets, and fundamental cycles are realised by lollipop closed walks.
- **Component count.** Components of pi^{-1}(K) are in bijection with C / Lambda_K, giving 2^{(d - rk A) - dim Lambda_K}. The proof is correct. Base point and spanning tree are handled correctly, and the multigraph case is irrelevant here.
- **Empirical check of the exact count formula.** My independent code (verification_compute/lemma_crosscheck*.py) compared the formula against explicit Q_d component counts on 4372 triples, using scrambled certificate bases and random A, tau with (m,d) up to (6,12). 1890 of these triples were disconnected, with component counts up to 512. Result: 0 mismatches.

## Independent computation (own code, verification_compute/)
- **covering_check.py** (own potential/union-find, F_2 rank, and an assertion that every cycle label lies in ker L). Run on all 49 certificate files (48 distinct d plus a duplicate d=48 copy). Every file has a proper, consistent base colouring, rank A = m, and **0 failing triples**. This covers d = 6, 7, 8, 11..54 (output in covering_all.out).
- **explicit_lift.py**, explicit Q_d with every triple checked using scipy connected_components:
  - d = 6, 7, 8, 11, 12, 13, 14 (explicit_small.out) and d = 15..20 (explicit_15_20.out): 1-factorization OK and 0 disconnected triples.
  - d = 19 and 20 go beyond the attempt's own explicit range.
- **explicit_sample.py**, d = 22 (2^22 vertices): the lift is a 1-factorization, and 60 random triples out of 1540 all have exactly 1 component (explicit_sample_d22.out).
- **witness_check.py** (own union-find), explicit in Q_d:
  - lit-check witnesses q5..q10 (d = 5..10): all are 1-factorizations with 0 disconnected triples (witness_check.out);
  - d = 3: the directional factorization works trivially;
  - d = 4: I found a witness by random search and verified it explicitly.
- **Coverage of d.** Base certificates exist for every d in 6..8 and 11..54. d = 3, 4, 5, 9, 10 rely on the lit-check witnesses or the trivial cases, and I verified each of them explicitly. **No d in 3..54 is missing.**

## Search criterion
The search objective (4 * #comp - 4 + rank deficit, summed over triples) is zero only if every triple is connected with full rank, so it is not a weaker criterion. In any case I did not rely on the search: all certificates were re-verified from scratch.

## Issues found
1. **The d >= 21 case depends on Lemma 4 (proof check, GAP-free).** For d = 21 and d = 23..54, connectivity in Q_d is certified only through the covering lemma. The lemma's proof is correct as written, and it agrees exactly with brute force on 4372 triples, including 1890 disconnected ones. Severity: none. It is a standard covering-space argument.
2. **Presentation of "previously known" (attempt, lines 6 and 5.5).** The attempt says "previously known: d <= 10", but for d = 5, 7..10 the only source is this project's own unpublished lit-check witnesses. Severity: MINOR (attribution, not correctness).
3. **Unused claim (section 4, "Conversely, every C-invariant 1-factorization arises this way").** This is stated without a careful proof, but nothing depends on it. Severity: MINOR.
4. **The lower bound r >= 3 is cited, not re-proved.** It relies on Laufer/Behague Thm 1, a published result whose statement I checked in the source text. Severity: none.

## Verdict: CORRECT (for the stated partial claim r(d) = 3 for every 3 <= d <= 54; nothing beyond d = 54 is claimed or proved)
How each d was independently confirmed:
- explicit Q_d, all triples: d = 3, 4, 5, 6, 7, 8, 9, 10, 11..20;
- explicit Q_d on a 60-triple sample plus the full covering criterion: d = 22;
- full covering criterion (own code) plus the verified Covering Lemma: d = 21 and 23..54.

## Confidence
High (about 95%). The lemma is a correct, elementary covering argument and was cross-validated against brute force, including many negative cases. Two independent implementations (theirs and mine) pass all certificates. The explicit lift checks up to d = 20 need no lemma at all. Remaining risk: the claim depends on the certificate files as stored, which I verified directly, so only file corruption after verification could undermine it.
