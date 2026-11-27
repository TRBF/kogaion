# Verification report: relation-pattern certificate for |A| = 8, 9 (Kourovka 21.130, Sun)

Verifier run on 2026-11-27, using at most 8 cores (machine load ~60). My own code is in `verification_compute/patterns89/` (see `commands.txt` there). It shares no code with `enum.c`, `realise.py` or `indep_bfs.py`.

## Statement fidelity: MATCHES (special cases n = 8 and n = 9 of 21.130)

The claim is: for every finite abelian G of odd order and every A ⊆ G with |A| = 8 or |A| = 9, there is a cyclic ordering of A whose n adjacent sums (wrap-around included) are pairwise distinct. This is the verbatim conjecture restricted to n ∈ {8, 9}, with all groups quantified. Nothing more than that is claimed.

## 1. The reduction, re-derived by hand

Fix A = {a_1..a_n} ⊆ G with |G| odd, and let φ: Z^n → G send e_i to a_i.
- A *relation* is r = e_a + e_b − e_c − e_d with {a,b} ∩ {c,d} = ∅.
- P(A) is the set of relations with φ(r) = 0.

1. **P(A) is closed.** Suppose r ∈ span_{Z[1/2]}(P(A)), so r = Σ (m_i / 2^k) r_i with m_i ∈ Z and r_i ∈ P(A). Then 2^k r = Σ m_i r_i lies in ker φ, so 2^k φ(r) = 0. Multiplication by 2 is injective on G because |G| is odd, so φ(r) = 0 and r ∈ P(A).
   - Hence P(A) = span_{Z[1/2]}(P(A)) ∩ RELS exactly. A real set can never have a pattern that is a proper subset of its closure.
   - G is a Z[1/2]-module because 2 is invertible mod |G|. This is the only place where odd order is used, and the argument above uses it correctly.
2. **P(A) is consistent.** If e_i − e_j were in the Z[1/2]-span, the same argument would give a_i = a_j.
3. **Good cycles.** Two adjacent edges ab, ac can never have equal sums, since that would force b = c. So a Hamilton cycle has distinct sums iff no relation in P(A) has both of its edges on the cycle. Since n ≥ 4, every collision is of this disjoint-edge kind.
4. **Conclusion of the reduction.** P(A) belongs to the family F of closed consistent patterns. If every member of F has a good cycle, then A has a good ordering.

This is the correct direction: F may also contain patterns that no set realises, which only makes the check harder. Labelling the points 1..n is harmless because F is S_n-invariant.

**BFS completeness.** For any closed consistent T, add the elements of T one at a time with closure. Each closure lies inside T, because T is closed and span(S) ⊆ span(T). Each closure is consistent for the same reason. So the chain from ∅ reaches T. Children of σ(P) are the σ-images of children of P, so exploring one representative per orbit is enough.

## 2. Lemma (R), proved independently: TRUE

Let P be closed and consistent, and let M = Z[1/2]^n / span_{Z[1/2]}(P).
- Z[1/2] is a PID, so M ≅ Z[1/2]^f ⊕ T with T = ⊕ Z[1/2]/(d_i).
- 2 is a unit, so each d_i may be taken odd, and Z[1/2]/(d) ≅ Z/d. Therefore T is finite of odd order.

Let x_i be the image of e_i in M.
- By closedness, a relation r satisfies r(x) = 0 in M iff r ∈ span ∩ RELS = P.
- By consistency, the x_i are pairwise distinct.

Now map Z[1/2]^f → Z_p^f for an odd prime p, sending 1/2 to the inverse of 2 mod p. This gives a group H = Z_p^f ⊕ T of odd order.
- Elements of P still map to 0, since we have a homomorphism. So the realised pattern is ⊇ P.
- There are finitely many "non-relations": each r ∈ RELS \ P and each e_i − e_j. Each has a nonzero image in M. Either its T-part is nonzero, which is unaffected by the map, or some free coordinate equals a/2^k with a ≠ 0. Choosing p not dividing any of these finitely many numerators a keeps all of them nonzero.

So the image set has n distinct elements and its pattern is exactly P, not anything larger. Lemma (R) holds. It is not needed for the conjecture direction; it only matters for the "exact extremal counts" claims.

## 3. Independent enumeration (n = 4..9), my own code

**Closure** (`clos.c`):
- Integer echelon form by Euclid row reduction, with overflow-checked int64.
- Z[1/2]-membership by dyadic back-substitution. At a pivot g = 2^s·g' (g' odd), the requirement is g' | x_pivot; the vector is scaled by powers of 2, which are units.
- Consistency check: no e_i − e_j lies in the span.

**Orbits** (`enum_mine.py`): BFS over closures of P + r.
- The canonical key is the pattern relabelled by a nauty canonical labelling (via pynauty) of a *different* graph encoding from the author's: points, plus two "half" vertices per relation joined to each other.
- Each key is an actual isomorphic copy of the pattern. A buggy canonical labeller could therefore only *split* orbits (overcount), never merge non-isomorphic ones. Completeness of my list does not depend on nauty.
- |Aut| is computed with nauty autgrp on the same encoding. In this encoding, graph automorphisms correspond exactly to the pattern stabiliser in S_n.

Results:

| n | orbits | labelled | maximal orbits | labelled maximal | time |
|---|---|---|---|---|---|
| 4 | 2 | 4 | 1 | 3 | |
| 5 | 6 | 162 | 2 | 26 | |
| 6 | 28 | 8,901 | 7 | 1,340 | |
| 7 | 250 | 942,909 | 41 | 147,414 | |
| 8 | 5,096 | 191,158,283 | 882 | 33,940,872 | 10 s |
| 9 | **212,775** | **75,828,487,475** | **46,215** | **16,673,622,804** | 732 s |

These are identical to the report and to `run_n9.log`.

**Orbit-by-orbit comparison** (`compare.py`) against `out_n{4..9}.orbits.txt(.xz)`. For every n ≤ 9:
- I canonicalised all 212,775 of the author's n = 9 representatives. There are 212,775 distinct keys, and the key set equals mine.
- Every author representative is closed and consistent under my closure: closure(rep) = rep.
- The author's |Aut| column equals my |Aut| for **all** orbits, not a spot-check.
- The maximal flags agree for all orbits.

## 4. Good cycles for all n = 9 orbits (and n ≤ 8)

`cyc.c` enumerates all (n−1)!/2 Hamilton cycles; there are 20,160 for n = 9. Each cycle gets a mask of the relations it contains, and the cycle is good iff (mask & P) = 0.
- It counts the good cycles exactly for every orbit, both on my representatives and on the author's.
- Results:
  - n = 9: 0 patterns without a good cycle; minimum 180, attained by exactly 1 orbit.
  - n = 8: 0 patterns without a good cycle; minimum 6, attained by 1 orbit.
  - n = 4..7: minima 1, 2, 1, 18.
- The author's ngood column matches my count for **every** orbit, n = 4..9: 0 mismatches out of 212,775 for n = 9.
- Sanity check: the full n = 4 pattern (all 3 relations) gives 0 good cycles, as it should.

## 5. Group brute force (`grp.c` + `lookup.py`)

For each group I took all n-subsets containing 0; translation preserves patterns, so this is WLOG. For each subset I computed the pattern by group arithmetic, searched for a good cycle, checked that the pattern is closed under my closure, and looked up its canonical key in my orbit list.

**Sanity:** the checker finds failures in Z_4 (n = 4), Z_2² (n = 4) and Z_2³ (n = 8).

**n = 9**, 16 groups: Z_9, Z_11, Z_13, Z_15, Z_17, Z_19, Z_21, Z_23, Z_25, Z_27, Z_29, Z_3², Z_3×Z_7, Z_3×Z_9 (all subsets, not subsampled), Z_3³, Z_5².
- About 9.3 million subsets in total, with **0 without a good cycle**.
- **0 patterns not closed, 0 missing from the orbit list.**
- 22,478 orbits hit, 12,479 of them maximal.

**n = 8**, 15 groups (Z_m for odd m ≤ 27, Z_3², Z_3×Z_7, Z_3×Z_9, Z_5², Z_3³): 0 failures, 0 not closed, 0 missing. 3,580 orbits hit, 836 of 882 maximal.

The "0 not closed" result over millions of real sets also checks that my closure code never over-closes. The exact match of counts with the author's code checks that it does not under-close: every author representative was explicitly realised by `realise.py`, and my brute force confirms the closure direction.

## Issues found

1. **report.md, "Limitation" (n = 9 completeness rests only on enum.c plus a partial child check).** This is now resolved. A full independent n = 9 enumeration matches orbit-by-orbit, including every |Aut| value and every maximal flag. Severity: was GAP, now closed.
2. **Shared tooling.** Both the author's `indep_bfs.py` and my enumeration use nauty (pynauty), with different graph encodings. As argued in §3, completeness of my list does not rely on nauty's correctness. Only the *deduplication* does, and an error there would show up as a count mismatch, which did not happen. The primary `enum.c` does not use nauty. Severity: MINOR.
3. **Lemma (R) as written in report.md** is a one-line sketch. It omits the argument that the image pattern is *exactly* P, which requires choosing p to avoid finitely many numerators. The lemma is true (proof in §2), and it is also certified per orbit by `realise.py`. It is not needed for the conjecture direction. Severity: MINOR (presentation).
4. **Computer-assisted, not formally verified.** The certificate is a computation: 212,775 orbits, checked by two independent codes. Severity: inherent; not a gap in the argument.

No errors were found in the logic or in the data.

## Verdicts

- **n = 8: CORRECT** (computer-assisted). What I established independently:
  - the reduction, by hand;
  - the full orbit list (5,096), with |Aut|, maximal flags and good-cycle counts matching for every orbit;
  - group brute force over 15 groups: 0 failures, 0 missing patterns.
- **n = 9: CORRECT** (computer-assisted). What I established independently:
  - a full independent enumeration (212,775 orbits; 75,828,487,475 labelled; 46,215 maximal), equal to the author's list orbit-by-orbit with all |Aut| and maximal flags agreeing;
  - every orbit has a good cycle, minimum 180, and all ngood values agree;
  - brute force over 16 groups, about 9.3M subsets: 0 failures, 0 patterns missing.
- **Lemma (R): TRUE** (own proof).

## Confidence

High. The reduction is short and I checked it line by line. My enumeration shares no code with `enum.c` or `realise.py`, uses a different closure algorithm (dyadic echelon rather than SNF, and rather than enum.c's method), and uses a different canonical encoding. It reproduces every count exactly, plus per-orbit |Aut|, maximality and good-cycle counts. My good-cycle counter is a plain exhaustive enumeration, and the group brute force is consistent with all of the above. The residual risk is a common-mode conceptual error, which I ruled out by the hand derivation in §1, or hardware/compiler error, which is negligible.
