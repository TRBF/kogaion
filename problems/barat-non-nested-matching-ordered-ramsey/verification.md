# Verification report: R(n) = 3n-1 for n = 2..7 (non-nested matchings, BGT Conj. 2.5)
Verifier date: 2026-11-27. Code: `verification_compute/` (written without reading the authors' scripts).

## Statement fidelity: MATCHES
- Fetched arXiv:2210.10135 (BGT). Definition of nested edges (verbatim): "Edges (a,b) and (c,d) are nested if either
  a<c<d<b or c<a<b<d." Non-nested = no nested pair of independent edges, so crossing and separated pairs are allowed.
  Conjecture 2.5: "Every 2-colored ordered complete graph on [3n-1] contains a monochromatic non-nested matching of
  size n." The lower bound 3n-1 comes from Remark 1.2 (the unordered K_{3n-2} colouring has no mono M_n at all).
  Thm 2.9 (R*(2,n)=2n+1) gives R(2)=5; Thm 2.10 (R*(3,n)=2n+2, n>=3) gives R(3)=8. The report uses exactly these
  definitions. The claim "R(n)=3n-1" = (colouring of K_{3n-2} with no mono NN M_n) + (every colouring of K_{3n-1}
  has one); the property is monotone in m (restrict to an initial segment), so this pins R(n).

## Independent checks performed
1. Characterisation (proved by me): with edges sorted by left endpoint l_1<...<l_n, the matching is NN iff
   r_1<...<r_n. (=>) l_a<l_b, r_b<r_a gives l_a<l_b<r_b<r_a, nested. (<=) l_a<l_b, r_a<r_b gives separated or
   crossing. Hence scanning 1..m, each vertex is unused / opens / closes the OLDEST open left (FIFO).
2. `nncheck.py`: forward DP over (position, set of open lefts) with best count, computing the max monochromatic NN
   matching (capped). Cross-checked against a brute-force search over all matchings using the nesting DEFINITION:
   6000 random (colouring, colour) pairs m<=9, plus 1500 colourings x all caps. All agree.
3. Lower bounds (`check_lower.py`): all 7 certificate colourings `colouring_n{2..8}_m{3n-2}.json` have max red NN =
   max blue NN = n-1. Each equals the described family (A=[1,n-1], B=[n,2n-1], C=[2n,3n-2]; red = inside A, A-B,
   and (1,3n-2)). The family regenerates valid colourings for n=2..9 both with (1,m) red and blue.
   (Lower bound is anyway classical: Remark 1.2.)
4. Clause validity (`check_cnf.py`): parsed every certificate CNF; var(i,j) lexicographic from 1 (TRUE=blue), header
   vars = C(m,2), clause count = header. Every non-unit clause has exactly n literals of one sign whose edges are
   n distinct edges, 2n distinct endpoints, pairwise non-nested. Only unit clauses present: -var(1,m) ("(1,m) red",
   WLOG by colour swap, which preserves the property) and, in the n=7 cubes, units on (1,2) and (19,20).
   The 4 cube files carry exactly the 4 sign patterns {BB, BR, RB, RR} of ((1,2),(19,20)) -> exhaustive.
   Full CNFs have exactly 2*C(m,2n)*Cat(n) (+1 unit) clauses: 20/280/4620/84084 for n=2..5 (all distinct).
   All 18 CNFs pass (full_n2..5, out/n2..5, lazy_n2..7, cubes7/cert_cube0..3).
5. drat-trim re-run by me on all 17 (CNF, DRAT) pairs that have proofs: all `s VERIFIED`, no warnings
   (`verification_compute/drat_summary.txt`; cubes 142-283 s wall).
6. Own full CNFs (`gen_full.py`, all 2n-subsets x all perfect matchings filtered by the nesting definition, no Dyck
   shortcut for n<=5; counts equal C(m,2n)Cat(n); Dyck generation identical to brute force for n=5,m=14):
   - n=2..5, m=3n-1, NO symmetry unit: kissat UNSAT, kissat DRAT proofs `s VERIFIED` by drat-trim.
   - n=4, m=10 and n=5, m=13: kissat SAT; models re-checked with nncheck.py (max mono NN = n-1).
   - n=6, m=17 (Dyck generation, each matching re-checked by definition, 816816 matchings, + unit (1,17) red):
     kissat UNSAT (448 s), own kissat DRAT proof VERIFIED; authors' deleted-CNF proof `full_n6_m17.drat.xz` also
     VERIFIED against MY regenerated CNF.
   - n=7: kissat (different solver) on the authors' monolithic `prop/lazy_n7_m20.cnf` (236,750 clauses, all
     validated by my check_cnf.py; only unit = (1,20) red): s UNSATISFIABLE (730 s wall), no proof kept.
     This is a second, solver-independent confirmation of the n=7 upper bound alongside the 4 DRAT-verified cubes.

## Issues found
1. MINOR: The report's n=7 monolithic certificate has no DRAT proof (killed); the n=7 claim rests on the 4-cube
   certificates, which are exhaustive and verified. Stated honestly in the report.
2. MINOR: n=8 is (correctly) reported only as R(8)>=23; 5/16 cubes done, 1 certified. Not part of the claim.
3. MINOR: n=7 upper bound has only one proof route (authors' lazily generated clause subsets, cadical proofs);
   independence comes from my clause re-validation + drat-trim re-run, not from an own complete formula
   (full n=7 formula ~33M clauses was not attempted); partially mitigated by kissat UNSAT on the validated monolithic subset.
No FATAL or GAP issues found.

## Verdict per n
| n | lower (K_{3n-2}) | upper (K_{3n-1}) | verdict |
|---|---|---|---|
| 2 | own checker | clause-check + drat-trim; own full CNF kissat+DRAT | CORRECT (matches published R(2)=5) |
| 3 | own checker | same | CORRECT (matches published R(3)=8) |
| 4 | own checker + own SAT | same | CORRECT |
| 5 | own checker + own SAT | same | CORRECT |
| 6 | own checker | clause-check + drat-trim (lazy); own full CNF kissat+DRAT; authors' full proof vs my CNF | CORRECT |
| 7 | own checker | clause-check of 4 exhaustive cubes + drat-trim re-run; kissat UNSAT on validated monolithic subset | CORRECT |

## Verdict: CORRECT (R(n)=3n-1 for n=2..7)
## Confidence: high. Trust base = drat-trim + my clause validator (simple, definition-based) + Python parsing;
n<=6 additionally confirmed with a different solver on independently generated complete formulas.
