# Verification report, round 1 (critic): Kourovka 21.130, attempts 02 and 03

Critic run on 2026-11-27. The scratch code is in `/tmp/sunv/` (brute.c, cnt.c, indep_patterns.py, bfs_patterns.py, apcheck.py). At most 4 cores were used.

## Statement fidelity: MATCHES (for the partial claims)
Both attempts state 21.130 verbatim. Each partial theorem is a correctly quantified special case:
- all finite abelian G of odd order;
- all A with |A| = n ≥ 3 in the stated family;
- cyclic sums, wrap-around included.

Neither attempt claims the full conjecture.

## What I re-checked independently
1. **Hand proofs for n = 3, 4, 5 (attempt 03, §1–3).** I redid every step.
   - n = 4: there are three pairs of perfect matchings. Each pair forces 2(x−y) = 0, so x = y.
   - n = 5, step (c): two bad matchings M_v, M_w cannot share an edge. The two other same-coloured edges would lie inside a 3-vertex set and share a vertex, which contradicts properness. A union of two matchings has no odd cycle, and vw is not in the union. So M_v ∪ M_w is a v–w Hamilton path, and exactly one cycle contains both.
   - n = 5, steps (b) and (d): (b) gives 4 cycles per 2-matching. For (d), three matchings would need 6 edges.
   - n = 5, count: inclusion–exclusion gives 4k − C(k,2) ≤ 10 < 12.
   - Brute force confirms the minimum number of good cycles is 2 (e.g. Z_5, Z_15, Z_5²). Sharpness is realised.
2. **Relation-pattern certificate for n = 6, 7 (attempt 03, §4).**
   - *Logic.* For a real A, the set S_A = P_A ∩ {edge-pair relations} is closed, because P_A is Z[1/2]-saturated: 2^k r ∈ P_A forces r ∈ P_A, since |G| is odd and so ×2^k is injective. S_A is also consistent, because the elements are distinct. Badness is witnessed only by two disjoint edges with equal sums, since adjacent edges cannot collide by cancellation.
   - *Extra relations.* P_A can contain relations that are not edge-pair relations, e.g. 2e_a − e_c − e_d. These do not matter: S_A is closed under its own span, so it lies in the enumerated family. The enumerated family is a superset of the realisable patterns. Unrealisable patterns only make the check harder, and one set realising several patterns is impossible (S_A is a function of A).
   - *Where odd order enters.* Only through the Z[1/2]-saturation. The Z-closure sanity run reproduces the Z_2² failure.
   - *DFS completeness.* The include/exclude DFS keeps the invariant S ∩ X = ∅. Any closed consistent T is reached by including exactly its elements, and the leaf equals T. The prune in the C version (a cycle all of whose relations are excluded) is sound because leaves never contain excluded relations.
   - *Z[1/2]-span test.* Euclid column reduction gives a Z-basis of the lattice. The coefficients are unique, so "dyadic denominators" is the correct test.
   - *Re-run.* `patterns.c` gives n = 4: 4, n = 5: 162, n = 6: 8,901, n = 7: 942,909 patterns, with 0 failures (n = 7 took 5m44s on my run).
   - *Independent enumeration.* I wrote my own HNF and a brute force over all 2^15 subsets for n = 5, which gives 162. A BFS over closures, a different algorithm, gives **8,901 for n = 6, minimum #good = 1, 0 failures**. The counts match exactly.
   - *Brute force over actual groups* (my own C, all subsets containing 0): every 6- and 7-subset of Z_m for odd m ≤ 25, and of Z_3×Z_9, Z_3³, Z_5². **0 failures.** The checker was sanity-tested on Z_2², Z_4 and Z_2×Z_4, where it does find failures. The n = 6 minimum of 1 good cycle is realised in Z_7 and Z_21.
3. **AP orderings.**
   - I independently re-implemented both write-ups' orderings from the prose, not from their code:
     - 02's Cases 1–4;
     - 03's natural order for odd n and its recursive C_n.
   - I checked them for every odd m ≤ 201 and every 3 ≤ L ≤ m: 20,000 checks, 0 failures. I also checked C_n for n ≤ 120 against every odd m ∈ (n, 3n+1]: 0 failures. My C_10 matches the write-up.
   - The two scripts `ap_construction.py` (m ≤ 401) and `ap_verify.py` re-run with 0 failures.
   - The parity rule is correct: the sums lie in [0, 2m−3] and m is odd, so a congruence means a difference of exactly m, hence opposite parity. In 03, the criterion "|o − e| ≤ n−1 ⇔ good for all odd m ≥ n" is exact, because o − e is automatically odd.
   - Wrap-around: L = m−1 is handled by the special Cases 3 and 4, and L = m is the identity ordering.
4. **Albert–Frieze–Reed citation.** It exists: EJC 2 (1995) R10. Its statement is: no colour more than ⌈cn⌉ times, c < 1/32, n large ⇒ rainbow Hamilton cycle. A correction is noted by Rue. Theorem C uses only "some c_0 > 0", so it is sound modulo the citation.

## Per-result verdicts

| # | Result | Verdict | Weakest step / issue | Severity | Novelty |
|---|---|---|---|---|---|
| 02-A | Zigzag in ordered groups + injective Freiman-2 transfer (A.1, A.2, A.3) | CORRECT | None. The chain y1+y2 < y1+y3 < y2+y4 < … is right, and the half-arc lift lemma is right. | – | FOLKLORE / KNOWN. Sun's Remark 1.2 / 3.3 states the torsion-free case (with a swap fix). Transfer by Freiman isomorphism is standard rectification. |
| 02-A.4 | Every A whose nonzero differences all have order > 4^{n−1}; Z_p with p > 4^{n−1} | CORRECT | Bohr/annihilator step: \|K\| = \|G\|/\|⟨Λ⟩\| ≤ 4^{n−1}, so elements of K have order ≤ 4^{n−1}. Correct. | – | KNOWN in substance: Bilu–Lev–Ruzsa rectification (\|A\| ≤ log_4 p) + Sun's torsion-free remark. The general-group "large order differences" form is a routine extension and probably not written down anywhere. |
| 02-A.5 | Small-doubling sets via Freiman 2.4 | GAP (citation-level, self-flagged) | Hypotheses quoted from memory. | GAP | KNOWN tools |
| 02-B | All APs {x+kd : 0 ≤ k < L}, 3 ≤ L ≤ ord d | CORRECT | Case 2 prose is wrong for L = 4. The ordering is 0,1,3,2 (there is no "h+2"), the sums are {1,4,5,2}, not "evens L, L+2" and "wrap L−1". The conclusion still holds, and the machine check covers it. | MINOR | Probably NEW, but elementary. Not in Sun 1309.1679, not in the Shimizu repo (per its small-sets document; it has "full groups" only), and nothing surfaced in searches. |
| 02-C | Conditional on AFR: max_s r_A(s) ≤ 2c_0 n ⇒ true; random sets of density ≤ c_0/2 | CORRECT (conditional; the AFR theorem exists) | Corollary C.1 is a Chernoff sketch with unspecified constants. It is fine. | MINOR | FOLKLORE: a one-line corollary of AFR. |
| 03-§1–2 | n = 3, 4 | CORRECT | – | – | KNOWN (Shimizu repo, lit_check) |
| 03-§3 | n = 5 by hand (inclusion–exclusion 4k − C(k,2) ≤ 10 < 12) | CORRECT | Step (c), Hamilton-path claim: justified (see above). | – | KNOWN result (Shimizu repo, by a different classification proof). 03's counting proof is cleaner. |
| 03-§4 | n = 6, 7 for **all** odd-order abelian groups (relation-pattern certificate) | CORRECT (computer-assisted) | Residual risk: n = 7 rests only on `patterns.c` (the same code whose n ≤ 6 counts I matched independently) plus my group brute force up to order 27. There was no independent n = 7 enumeration. | GAP-level only in the sense "computer proof, not formally verified" | NEW as far as I can tell. Shimizu stops at 5, and attempt 01 covers n ≤ 12 only for fields (elementary abelian groups). The method (Z[1/2]-saturated relation lattices) is a clean, reusable reduction. |
| 03-§5 | All APs via natural order (odd n) / recursive C_n (even n) | CORRECT | Insertion step (I3): the edges {2, n−2} and {1, n−3} are distinct for n ≥ 6, and removed sums n, n−2 ∈ E+2 needs n ≥ 6. Both OK. | – | Same as 02-B (probably NEW, elementary). Bonus: one ordering works for all odd m ≥ n simultaneously. |
| 03-§6 | Cosets of subgroups (harmonious product lemma) | CORRECT | – | – | KNOWN: A = G is Beals–Gallian–Headley–Jungreis 1991, and a coset is a translate of a subgroup. Also in the Shimizu repo ("full groups"). |
| 03-§7 | Z_p, 4^{n−1} < p, via pigeonhole rectification | CORRECT | – | – | KNOWN (BLR + Sun), same as 02-A.4 |
| 03-§8 | Q(A) < (n−1)(n−2)/4 ⇒ true (union bound) | CORRECT | The count 2(n−3)! cycles per disjoint edge pair is also right for n = 4 (2 cycles). | – | FOLKLORE (first-moment) |
| 03-§9 | Insertion criterion; coset obstruction Prop. 9.3 | CORRECT | Only obstructs the specific single-insertion scheme. | – | Trivial / NEW-but-minor |

No result in either attempt is WRONG. The only defects are presentational (02 Case 2 at L = 4) and the self-flagged citation-level steps (A.5; AFR in C and in 03 §8).

## Novelty summary
- Genuinely new, modest content:
  - (i) **n = 6, 7 in all odd-order abelian groups**, via a computer certificate;
  - (ii) **all arithmetic progressions of every length ≤ ord(d)**, found twice independently, with 03's C_n a single ordering valid for all moduli. This includes the wrap-around range (ord d + 1)/2 < L < ord d − √ord d, which no previous tool covered.
- Everything else is known or folklore: torsion-free zigzag, rectification of small sets in Z_p, cosets via harmonious groups, AFR corollary, union bound, n ≤ 5.

## The one most promising direction for round 2
**Push the Z[1/2]-relation-pattern certificate (03 §4) to n = 8 and beyond, with symmetry reduction, and turn it into a structural lemma.** Concretely:
- quotient the DFS by S_n acting on labels, which should give about n!-fold savings;
- prune with "some cycle has all its relations excluded";
- target n = 8, and possibly 9, for all odd-order groups.

This is the only technique from round 1 that is uniform over all odd-order abelian groups and actually certifies new cases. In parallel, it is worth extracting from the n = 6, 7 data what the near-extremal patterns look like. The 1-good-cycle pattern at n = 6 is realised by Z_7∖{pt}. Such patterns look like near-cosets, and they suggest an induction hypothesis that exempts near-cosets: insertion fails only for cosets and near-cosets (03 §9 data).

A second-best direction is generalising the explicit AP constructions to subsets of APs and 2-dimensional coset progressions (the popular-sum regime).

## Single biggest obstacle (hit by both attempts)
**Structured sets with popular sums:** colour classes of size about n/2 in the sum-colouring, as for APs, near-cosets and dense subsets of coset progressions, that are *not* the full structured object.
- General rainbow Hamilton-cycle theorems need colour classes ≤ cn with c ≪ 1/2 (AFR), and fail outright near n/2 (Maamoun–Meyniel).
- Explicit constructions only handle the *full* AP or coset.
- Insertion induction provably breaks exactly on cosets and near-cosets (03 Prop. 9.3, Z_3²∖{pt}).

There is no mechanism to go from "A is close to a structured set" to a good cycle.

## Verdict
CORRECT as partial results: no errors that invalidate anything, one MINOR presentational flaw, and self-flagged citation GAPs (A.5, AFR). The full conjecture is not proved, and neither attempt claims it.

## Confidence
High for every hand proof and the AP results: redone by hand plus an independent implementation over 20k cases. High for n = 6: independent enumeration matches exactly, and group brute force passes. Medium-high for n = 7: their code was re-run and its logic audited, and group brute force reached order 27, but n = 7 was not enumerated independently. Medium for the novelty calls: only a limited web search, which covered the Shimizu repo document and Sun's 1309.1679.

Sources: https://github.com/yygotm/sun-adjacent-sums-deletion (and proofs/small-sets-and-coset-complements.md), https://arxiv.org/pdf/1309.1679 (Conj. 3.3, Remarks 1.2/3.3), https://www.combinatorics.org/ojs/index.php/eljc/article/view/v2i1r10 (Albert–Frieze–Reed).
