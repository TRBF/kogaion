# Lemmas from round 1 (attempts 01 and 02)

Assembled on 2026-12-27 from the attempts' own "Useful lemmas" and "What was actually proved" sections. The round closed on 2026-11-27 without a critic, so no row has a verdict: `UNVERIFIED` rows are conjectures, not premises (ORCHESTRATOR §5.3). Notation is that of the attempts: h(G) is the least number of colours in a 2-homogeneous colouring of G.

| # | Statement | Status | Where |
|---|---|---|---|
| L1 | e_PP = e_SS + n/2 in every 2-homogeneous colouring of a cubic graph (half-edge count) | UNVERIFIED | attempts/01 Lemma 1 |
| L2 | For any map φ on the colours, φ∘c is 2-homogeneous iff φ properly colours the conflict graph C(c); hence h(G) = min_c χ(C(c)) | UNVERIFIED | attempts/01 Lemma 2, Cor. 3 |
| L3 | Type Lemma: the 2-homogeneous colourings with single map s are the proper colourings of H_s, so h(G) = min over admissible s of χ(H_s) | UNVERIFIED (formula compared with independent h-values for n ≤ 12) | attempts/01 Lemma 4 |
| L4 | Exact criterion for recolouring a single vertex | UNVERIFIED | attempts/01 Lemma 5 |
| L5 | The pentagonal prism has a 2-homogeneous 5-colouring with C(c) = K_5, so merging colours does not suffice | UNVERIFIED | attempts/01 Prop. 6 |
| L6 | For odd t ≥ 3 the Möbius ladder M_{4t} has a 2-homogeneous colouring with χ(C(c)) ≥ 5 | UNVERIFIED | attempts/01 Prop. 7 |
| L7 | Characterisation of involution-type colourings (even 2-factor plus a matching with no edge inside a cycle) | UNVERIFIED | attempts/01 Prop. 8 |
| L8 | Quotient characterisation: h(G) = min_s χ(Q_s); G is colourable iff some Q_s is loopless | UNVERIFIED | attempts/02 Lemma 2.2 |
| L9 | h(G) ≤ χ(Γ_c) for every 2-homogeneous c | UNVERIFIED | attempts/02 Lemma 3.1 |
| L10 | G has a split structure iff it has a 2-homogeneous 4-colouring with a good pairing of the colours | UNVERIFIED | attempts/02 Lemma 4.1 |
| L11 | Bridge decomposition: max_i h*(G[K_i]) ≤ h(G) ≤ max(4, max_i h*(G[K_i])) over the components K_i left after removing the bridges | UNVERIFIED | attempts/02 Theorem B, Cor. B1 |
| L12 | Gluing criterion across a 2-edge cut via 7 interface patterns; in a minimal counterexample no colouring has pattern CL on a 2-edge cut with simple closures | UNVERIFIED | attempts/02 Theorem P, Cor. P2 |

Obstruction reported by both solvers: any proof needs a coordinated, non-local change of the colouring (attempts/01 "What blocks the rest"; attempts/02: 4-colourability across a 2-edge cut is not local).
