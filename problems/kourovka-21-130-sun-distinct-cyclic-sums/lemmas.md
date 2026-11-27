# Lemmas surviving round-1 critique (see verification_round1.md)

Conjecture (Sun / Kourovka 21.130): A ⊆ G, |G| odd abelian, |A| = n > 2 ⇒ cyclic ordering with n distinct adjacent sums.

| # | Statement | Status | Novelty | Where |
|---|---|---|---|---|
| L1 | n = 3, 4, 5: true in every odd-order abelian G (hand proofs; n=5 via two bad matchings forming a Hamilton path, ≥2 good cycles) | CORRECT | KNOWN (Shimizu repo), cleaner proof | attempts/03 §2 |
| L2 | n = 6, 7: true in every odd-order abelian G, via exhaustive check of halving-closed consistent relation patterns (8,901 / 942,909 patterns) | CORRECT (computer-assisted; n=6 independently re-enumerated; n=7 logic audited) | NEW | attempts/03 §3, compute/induction/patterns.c |
| L3 | Every arithmetic progression {x+kd: 0≤k<L}, 3 ≤ L ≤ ord(d), in every odd-order abelian G (explicit orderings; recursive even-L family C_4=(0,2,3,1) → C_{L+2}) | CORRECT (indep. re-implemented, odd m ≤ 201) | probably NEW for (m+1)/2 < L < m−√m | attempts/02 Thm B, attempts/03 §4 |
| L4 | Zigzag ordering works for any A with an injective Freiman 2-homomorphism into an ordered group; in particular A ⊆ Z_p with p > 4^{n−1} | CORRECT | FOLKLORE/KNOWN (rectification + Sun Rem. 1.2) | attempts/02 Thm A |
| L5 | Cosets of subgroups (product lemma) | CORRECT | KNOWN (BGHJ 1991) | attempts/03 §5 |
| L6 | If #pairs of disjoint edges with equal sums < (n−1)(n−2)/4 then a good cycle exists | CORRECT | FOLKLORE | attempts/03 §6 |
| L7 | Conditional: max colour class ≤ c₀ n ⇒ good cycle (Albert–Frieze–Reed) | CORRECT (conditional) | FOLKLORE | attempts/02 Thm C |
| L8 | Plain single-element insertion induction fails for cosets/near-cosets (provable obstruction) | CORRECT | minor | attempts/03 §9 |
| L9 (claimed, under verification) | n ≤ 12 in every Z_p^k, p odd, via Combinatorial Nullstellensatz certificates | UNVERIFIED | NEW if correct | attempts/01 |

Minor erratum: attempts/02 Thm B Case 2 prose at L=4 is wrong (ordering is 0,1,3,2); result unaffected.

Biggest obstacle: sets with a popular sum (colour class ~ n/2): near-cosets, dense subsets of coset progressions.
