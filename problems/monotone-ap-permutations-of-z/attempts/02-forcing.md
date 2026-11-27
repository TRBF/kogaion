# Attempt: prove k = 4 (every list of Z has a monotone 4-AP) by a combinatorial forcing argument

## Summary (3 lines)
Attempted: a forcing proof that every list of Z has a monotone 4-AP, built from first-entry/record arguments, two-sided record lemmas, window SAT and an infinite "obligation" analysis. NOT achieved. The obstacle is precise. Every forced relation the omega-type gives ("c is a record, so 2c-b comes after c") rules out only finitely many values at each step, and no finite set of integers is ever forced (Prop. 2.2).
Proved: (i) the 3-AP lemma, checked carefully; it holds for every well-order of Z. (ii) No finite-window certificate can exist, and some non-well-founded linear order of Z (the 2-adic order) has no monotone 3-AP, so any proof must use the well-order/omega structure. (iii) Two-sided record lemmas, plus a rederivation of the Roma-Shem "mutual rescue" condition. (iv) NEW: a cross-sign lag theorem. For every K, no 4AP-free list of Z (indeed no 4AP-free linear order of Z) satisfies |f(i)| <= (7/4)|f(j)| + K for all i<j with f(i), f(j) of opposite sign. For ratio 3/2 there is a 3-case hand proof. Ratios 5/3 and 7/4 are checked by solver-free case trees (15 and 75 leaves) on minimal cores, also confirmed by 3 SAT solvers. 15/8 has a single SAT verdict (UNSAT); 2 is open. The certificates never use two-negative APs, so this method cannot by itself reach the Roma-Shem shape.
Verdict: PARTIAL. No full proof is claimed. Problem status unchanged: open, k in {3,4}.

## Statement as attacked (verbatim)
"What is the largest k such that in any permutation of Z there must exist a monotone k-term arithmetic progression x_1<...<x_k?" (Erdős #195). A permutation (list) of Z is a bijection f : N -> Z. A monotone k-AP means positions i_1<...<i_k with f(i_1),...,f(i_k) an increasing or decreasing AP with nonzero difference. It is known that 3 <= k <= 4 (Adenwalla). Target: show that every list contains a monotone 4-AP, i.e. k = 4.

Notation: x ≺ y means x is listed before y. A list is *4AP-free* if it has no monotone 4-AP. Sign classes: Z_{>=0} ("nonnegative") and Z_{<0}.

## Argument

### 1. The 3-AP lemma, checked carefully

**Lemma 1.1.** Let ≺ be any well-order of Z (in particular any list). Let a be the ≺-least element, and let b be the ≺-least element with b > a. (b exists because {x : x > a} is nonempty.) Then c = 2b - a satisfies b ≺ c, so (a, b, c) is a monotone increasing 3-AP.

*Proof.* Every x ≺ b with x ≠ a satisfies x < a. It is ≠ a by injectivity, and if x > a it would contradict the minimality of b. So every element listed before b is <= a. Now c = 2b - a = b + (b - a) > b > a, so c is not listed before b, and c ≠ b. Hence b ≺ c. Also a ≺ b because a is the least element. ∎

The suggested parenthetical "why must 2b-a appear after b?" is answered exactly by this proof: everything before b is <= a < 2b-a. Only well-foundedness is used. In a list, a = f(0) and b is either f(1) or later.

**Remark 1.2.** In a list, f(1) is either the first entry greater than f(0) or the first entry smaller than f(0). By the symmetry x -> -x (APs map to APs, and monotonicity is preserved) we may assume f(1) > f(0), and then b = f(1).

### 2. No finite certificate exists; the omega/well-order structure must be used

**Lemma 2.1 (2-adic order).** Let ◁ be the 2-adic order on Z: x ◁ y iff at the least bit position where the 2-adic (two's-complement) expansions of x and y differ, x has a 0. Then ◁ is a linear order on Z with no monotone 3-AP. That is, there are no a, b, c with a + c = 2b, a ≠ c, and b strictly ◁-between a and c.

*Proof.* Induct on v = v_2(b - a), the 2-adic valuation of the common difference d = b - a = c - b ≠ 0. If v = 0, d is odd. Then a and c = a + 2d agree in bit 0, while b = a + d differs from both in bit 0. Since ◁ compares bit 0 first, b is either ◁-below both a and c or ◁-above both, so b is not between them. If v >= 1, all three terms agree in bit 0, say bit r. The map x -> (x - r)/2 preserves ◁ restricted to x ≡ r (mod 2), sends the AP to an AP of difference d/2, and lowers v by 1. ∎ (Checked numerically on [-m, m] for m < 300: `compute/forcing/basics.py`.)

**Proposition 2.2 (no finite certificate).** For every finite S ⊂ Z there is a 4AP-free list of Z whose restriction to S has no monotone 3-AP inside S. In particular there is no finite S such that every list restricted to S contains a monotone 4-AP.

*Proof.* The restriction to S does not depend on how the rest of the list behaves. List S first, in ◁ order, and then the rest of Z in any order. The restriction to S is ◁|S, which has no monotone 3-AP by Lemma 2.1. (Roma-Shem Theorem A″ gives the stronger statement that the whole list can be made to have all of its 4-APs avoid [-K, K]. Proposition 2.2 needs only the trivial version.) ∎

This settles the window question in the task precisely. "Some window [-m, m] has no 4AP-free ordering" would imply k = 4, but every window, and every finite set, has even a 3AP-free ordering. So SAT on bare windows is pointless. The computation confirms it, e.g. [-30, 30] is SAT with no constraints at all (`window_sat.py 30 1 0 none`).

**Corollary 2.3.** "Every linear order of Z has a monotone 4-AP" is false: the 2-adic order is a counterexample, with no monotone 3-AP even. "Every well-order of Z has a monotone 3-AP" is true (Lemma 1.1). So a proof of k = 4 must use the well-order/omega structure (least elements, records, finitely many predecessors). A purely "local" or finitary argument cannot work. [Open side-question, not resolved here: does some well-order of Z of type omega·2 avoid monotone 4-APs? If so, a proof must use "finitely many predecessors" itself, not just well-foundedness.]

**Compactness remark.** The set of 4AP-free injective sequences is closed. The set of bijections N -> Z is G_delta but not closed, so König/compactness does not reduce "k = 4" to a finite statement. Finite certificates exist only after a *closed* side condition is imposed (lag bounds, §5). Then every infinite branch of the prefix tree is automatically a bijection.

### 3. Forcing lemmas (two-sided)

**Lemma 3.1 (extension).** In a 4AP-free list, if a ≺ b ≺ c is a monotone 3-AP, then d = 2c - b is listed before c. Likewise the "zeroth" term 2a - b is listed after a. *Proof:* otherwise (a, b, c, d) or (2a-b, a, b, c) is a monotone 4-AP. ∎

**Game form.** In a 4AP-free list, at every time n each monotone 3-AP (a, b, c) inside the prefix f(0..n) must already have its 4th term 2c-b inside the prefix, placed before c. Placing filler elements earlier cannot help. So the "Builder" can place z at time n iff (i) z ≠ 2c - b for every monotone 3-AP of the prefix, and (ii) for every pair a ≺ b in the prefix with 2b - a = z, the element 2z - b is already in the prefix. A list of Z is 4AP-free iff every step satisfies (i) and (ii).

**Lemma 3.2 (records).** Call u an *upper record* if every element listed before u is smaller than u. If u is an upper record, then:
 (a) no monotone increasing 3-AP ends at u. That is, for every x ≺ u with x ≡ u (mod 2), the midpoint (x+u)/2 is not listed strictly between x and u;
 (b) for every v ≺ u: 3u - 2v ≺ 2u - v, and both come after u.
*Proof.* (a) If x ≺ m ≺ u with m = (x+u)/2, then 2u - m > u is listed after u because u is a record. That gives a monotone 4-AP. (b) 2u - v > u is listed after u, so (v, u, 2u-v) is a monotone 3-AP. Apply Lemma 3.1. ∎
The same holds for lower records with the inequalities reversed. It also holds for records inside a residue class x ≡ r (mod m) whenever m divides the common difference, because restricting a list to an AP and rescaling gives a list.

**Lemma 3.3 (two-sided record lemma).** In a 4AP-free list:
 (F1) If u >= 0 is an upper record and y >= 1 satisfies -y ≺ u, then -(2y+u) is not listed before -y.
 (F2) If -w < 0 is a lower record and s >= 0 satisfies s ≺ -w, then 2s+w is not listed before s.
*Proof of F1.* Suppose -(2y+u) ≺ -y ≺ u. The four values -(2y+u), -y, u, 2u+y form an AP with difference u+y > 0. Since 2u + y > u and u is a record, 2u+y is listed after u, which gives a monotone 4-AP. F2 is the image of F1 under x -> -x. ∎
These are the forcing consequences of the "C is a record" idea for the Roma-Shem shape (-(2s+t), -s, t, 2t+s). The list can always dodge them locally, as explained in §4.

**Lemma 3.4 (mutual rescue; an independent rederivation of the Roma-Shem condition).** For y >= 1 and u >= 0 put A = -(2y+u), B = -y, C = u, D = 2u+y. Write N(y,u) for "A ≺ B" (a reversal of excess u among the negatives) and P(u,y) for "D ≺ C" (a reversal of excess y among the nonnegatives). The AP (A, B, C, D) is not monotone iff
  N(y,u) ∧ ¬P(u,y) ⇒ u ≺ -y,   and   P(u,y) ∧ ¬N(y,u) ⇒ -y ≺ u.
In particular, if both reversals occur (N ∧ P), the AP is never monotone, whatever the cross order.
*Proof.* The AP is monotone iff A≺B≺C≺D or D≺C≺B≺A. The first needs N(y,u), ¬P(u,y) and B≺C. The second needs ¬N(y,u), P(u,y) and C≺B. ∎
Observation: for a fixed y, only finitely many u can satisfy N(y,u) (they are predecessors of -y). For a fixed u, only finitely many y satisfy P(u,y). So every instance of the condition involves a finite set fixed by the list. The omega-type is already "spent" in this condition and gives no infinite leverage by itself.

### 4. The infinite forcing attempt and where it stops

The plan was to chain Lemmas 1.1, 3.1, 3.2 and 3.3, starting from f(0), f(1), until a two-negative AP is forced.

1. WLOG b = f(1) > a = f(0) (Remark 1.2). Lemma 3.2(b) with u = b, v = a gives b ≺ 3b-2a ≺ 2b-a. Each newly placed element w then creates obligations with every earlier element: pairs x ≺ w spawn 2w - x, whose 4th term 2(2w-x) - w must come first. In N these obligations stay inside [0, 2·max]: this is the "c <= 2b" bound that Ho and Kohlmeyer-Kruer use. In Z an early large negative -X makes the obligations reach about 2X above the current maximum. This is exactly where two-sidedness enters.
2. However, each forced relation has the form "the 4th term of a placed 3-AP precedes its 3rd term". At any finite time, the set of values that would be forbidden (2c-b over the monotone 3-APs of the prefix) is finite. So is the set of values whose placement now would need an unplaced partner (condition (ii) of the game form). The Builder can therefore always place *some* value, for example a huge new record chosen outside these finite sets. Lemma 3.3 makes this concrete: record u must avoid {x - 2y : -x ≺ -y in the prefix, x >= 2y}, a finite set.
3. So the forcing argument would have to show that the Builder cannot both dodge forever *and* eventually place every integer. That is the full Π-type content of the problem, and I found no mechanism for it. **[GAP — this is the whole problem.]** The Roma-Shem list (all 4-APs of two-negative shape, which can even be pushed outside any [-K, K]) shows that every constraint not of two-negative shape can be met simultaneously. The record lemmas F1/F2 are among the constraints that their list meets, so F1/F2 cannot finish the job on their own.

Precise obstacle: every forcing statement extractable from records or first elements (in any residue class) excludes finitely many values per step, while the bijectivity requirement is not closed. A proof needs a quantitative invariant that grows without bound under the Builder's forced moves and contradicts the requirement that every |z| <= n is eventually placed. No candidate invariant survived: the lag-type invariants are exactly the ones the existing literature shows must be unbounded, and they are not forced to be bounded.

### 5. New partial result: cross-sign lag must exceed 7/4

Because of §4 I looked for closed side conditions under which forcing does succeed. The key point is that only the interaction between the two signs is constrained here. Same-sign pairs are completely free.

**Definition.** A list f has *cross-lag (R, K)* if for all i < j such that f(i) and f(j) lie in different sign classes, |f(i)| <= R|f(j)| + K.

**Theorem 5.1.** Let R = 7/4 (so in particular R = 3/2 and R = 5/3 also hold). For every integer K >= 0, no 4AP-free list of Z has cross-lag (R, K). More strongly, there is no linear order ≺ of Z, of any order type, with no monotone 4-AP such that x ≺ y with x, y of opposite sign implies |x| <= R|y| + K.

*Proof.*
Step 1 (reduction to K = 1, scaling). Let ≺ be such an order with parameter K, and let q = K+1. Restrict ≺ to qZ and define x' ≺' y' iff qx' ≺ qy'. Then ≺' is a linear order of Z with no monotone 4-AP, because an AP of x' values scales to an AP of qx' values in the same order. Multiplication by q > 0 preserves sign classes. If x' ≺' y' with opposite signs, then q|x'| <= Rq|y'| + K, so |x'| <= R|y'| + K/q < R|y'| + 1. Hence ≺' satisfies the hypothesis with K = 1.
Step 2 (window). With K = 1 the hypothesis says: if x, y have opposite signs and |x| > R|y| + 1, then y ≺ x (else x ≺ y would violate the bound). Restricted to a finite window, these facts together with the absence of monotone 4-APs give a finite constraint set. It suffices to show this set is inconsistent.
Step 3 (R = 3/2, by hand). Every fact below satisfies |x| > (3/2)|y| + 1 with opposite signs, and so gives y ≺ x. (Each was checked one by one.)
 -24≺38, -15≺24, -13≺30, -12≺24, -11≺18, -8≺14, -6≺15, -5≺9, -4≺10, -3≺6, 1≺-6, 2≺-5, 4≺-8, 5≺-12, 6≺-13, 6≺-11, 8≺-20, 9≺-15, 10≺-25, 10≺-19, 14≺-24, 15≺-24, 18≺-32, 24≺-40.
The forbidden APs used (each in either monotone direction) are
 P1(-40,-24,-8,8), P2(-32,-20,-8,4), P3(-25,-15,-5,5), P4(-20,-13,-6,1), P5(-19,-12,-5,2), P6(-6,6,18,30), P7(-4,10,24,38), P8(-3,6,15,24).
Note -8 ≺ 14 ≺ -24, so -8 ≺ -24, and -5 ≺ 9 ≺ -15, so -5 ≺ -15.
 *Case A: 8 ≺ -8.* P1 decreasing would be 8≺-8≺-24≺-40. Since 8≺-8 and -8≺-24 hold, we need -40 ≺ -24. Then 24 ≺ -40 ≺ -24 ≺ 38 gives 24 ≺ 38. P7 increasing would be -4≺10≺24≺38, so 24 ≺ 10. Then -15 ≺ 24 ≺ 10 ≺ -25 gives -15 ≺ -25. P3 decreasing would be 5≺-5≺-15≺-25, so -5 ≺ 5. Now 2 ≺ -5, -5 ≺ 5 ≺ -12, and -12 ≺ 24 ≺ 10 ≺ -19, so 2 ≺ -5 ≺ -12 ≺ -19. That is P5 decreasing. Contradiction.
 *Case B: -8 ≺ 8.* We have 4 ≺ -8 ≺ 8 ≺ -20, so P2 decreasing forces -32 ≺ -20.
  *B1: 5 ≺ -5.* P3 decreasing forces -25 ≺ -15. Then 10 ≺ -25 ≺ -15 ≺ 24, and P7 forces 38 ≺ 24. Then 15 ≺ -24 ≺ 38 ≺ 24, and P8 increasing (-3≺6≺15≺24 with -3≺6) forces 15 ≺ 6. Then -6 ≺ 15 ≺ 6 ≺ -13, so -6 ≺ -13, and P4 decreasing (1≺-6≺-13≺-20 with 1≺-6) forces -20 ≺ -13. Finally -6 ≺ 15 ≺ 6, 6 ≺ -11 ≺ 18, and 18 ≺ -32 ≺ -20 ≺ -13 ≺ 30 give -6 ≺ 6 ≺ 18 ≺ 30. That is P6 increasing. Contradiction.
  *B2: -5 ≺ 5.* Then 2 ≺ -5 ≺ 5 ≺ -12, so P5 forces -19 ≺ -12. Then 10 ≺ -19 ≺ -12 ≺ 24, and P7 forces 38 ≺ 24. From here the argument is word for word the B1 chain from "15 ≺ -24 ≺ 38 ≺ 24" on, ending again in P6 increasing. Contradiction. ∎(R = 3/2)
Step 4 (R = 5/3 and R = 7/4, machine-checked). For R = 5/3 there is a minimal unsatisfiable core with 24 APs and 60 lag facts inside [-46, 40] (`compute/forcing/core_5_3_K1.log`). For R = 7/4 the core has 37 APs and 95 lag facts inside [-69, 56] (`core_7_4_K1.log`). Each core is refuted by a solver-free case tree, with 15 and 75 leaves respectively (`handproof_5_3_K1.txt`, `handproof_7_4_K1.txt`). The trees are produced by `handproof.py`, a mini-DPLL with explicit transitive closure that does not use any SAT solver. `verify_core_facts.py` independently checks that every lag fact in the cores follows from cross-lag (R, 1) and that every listed AP is a genuine 4-AP. Three independent SAT solvers (CaDiCaL, Glucose4, Minisat22) also report UNSAT on the full windows ([-50, 50] for 5/3 and [-70, 70] for 7/4). Since cross-lag (7/4, K) implies cross-lag (R, K) for R <= 7/4, the R = 7/4 case covers all smaller R. ∎

**Status of larger R.** R = 15/8, K = 1: the window [-90, 90] is UNSAT (CaDiCaL only; no core or independent check yet) [machine-only, single solver]. R = 2: K = 0 is SAT on [-70, 70] and K = 1 is SAT on [-90, 90], so this is undecided. One-sided cross-lag (only "nonneg ≺ neg ⇒ x <= R|y| + K"), R = 3/2: SAT up to [-70, 70], so no obstruction was found.

**Comparison with known results.** Roma-Shem Theorem C (Lean) rules out |f(i)| <= 2|f(j)| + K for *all* pairs i < j. Lopez et al. (SAT) rule out lag ratio <= 9/2 for all pairs. Theorem 5.1 has a weaker hypothesis: same-sign pairs are unrestricted, so each half may be as wild as Ho's list. It concludes that the two halves cannot be synchronized within ratio 7/4. It is genuinely a Z-statement, and it holds for arbitrary linear orders, not just lists. No AP in any of the three certificate cores has exactly two negative terms: the counts are in {1, 3} for 3/2 and {0, 1, 3, 4} for 5/3 and 7/4. Scaling by q preserves sign patterns, so the theorem holds even if only the non-two-negative 4-APs are forbidden. Consequences: (a) the Roma-Shem Theorem A′ list violates cross-lag (7/4, K) for every K. (b) Cross-lag forcing as used here can never by itself produce the two-negative shape. It shows a rigidity of 4AP-free orders but does not approach k = 4.

## What was actually proved (precise)
1. Lemma 1.1: every well-order of Z (in particular every list) has a monotone 3-AP, with a careful proof of why 2b-a comes after b.
2. Lemma 2.1 and Proposition 2.2: the 2-adic order of Z has no monotone 3-AP; no finite set S ⊂ Z is a 4-AP certificate; every window [-m, m] has a 3AP-free ordering. So a proof of k = 4 must use the well-order structure and cannot be finitary without a closed side condition.
3. Lemmas 3.1–3.4: extension, record (also inside residue classes), two-sided record (F1/F2), and the mutual-rescue characterization of the two-negative shape.
4. Theorem 5.1: for every K, no linear order (in particular no list) of Z without monotone 4-APs with 0, 1, 3 or 4 negative terms has cross-sign lag (R, K) with R = 7/4. R = 3/2 has a hand proof; R = 5/3 and 7/4 have solver-free machine case trees plus three SAT solvers. R = 15/8 depends on a single SAT verdict; R = 2 is open.
Not proved: k = 4.

## What blocks the rest
- Every forcing relation available from omega-structure (least element, records, records in residue classes, obligations from monotone 3-APs) excludes a *finite* set of values at each step. A Builder who only has to dodge finite sets always can, and the bijectivity requirement is not closed, so no compactness argument converts the local constraints into a contradiction.
- A proof needs an unbounded "obligation debt" that grows under forced moves and eventually prevents some fixed small integer from ever being placed. Theorem 5.1 shows the debt is real when cross-lag is bounded. Unbounded cross-lag, i.e. listing huge numbers of one sign much earlier than small numbers of the other sign, seems to let the Builder pay it off. This matches the literature's report that lag must be unbounded.
- The Roma-Shem list shows that all non-two-negative constraints are jointly satisfiable. A successful forcing proof must therefore derive a two-negative AP from the mutual-rescue condition (Lemma 3.4) together with those other constraints. I could not find any finite or infinite combination that does this.

## Useful lemmas (independently checkable, with proofs)
- Lemma 1.1 (3-AP in any well-order of Z).
- Lemma 2.1 (2-adic order has no monotone 3-AP), induction on v_2 of the difference.
- Lemma 3.2 (no monotone increasing 3-AP ends at an upper record; in a residue class mod m when m divides the difference).
- Lemma 3.3 (F1/F2), Lemma 3.4 (mutual rescue).
- Scaling reduction (Step 1 of Thm 5.1): a K-bounded cross-lag condition reduces to K = 1 by restricting to (K+1)Z.
- Theorem 5.1 with R = 3/2: 24 lag facts, 8 APs, 3-case hand proof (above).

## Computational evidence (if any), with file paths
All files are under `/data/code/conjecturesgobrr/problems/monotone-ap-permutations-of-z/compute/forcing/`.
- `basics.py`: checks the 2-adic order on [-m, m] for m < 300 (no monotone 3-AP) and the 3-AP lemma on 20000 random windows.
- `window_sat.py N R K mode`: SAT (CaDiCaL via pysat) for linear orders of [-N, N] with no monotone 4-AP plus lag facts. Modes: `none`, `all`, `cross`, `half`. Results:
  - none, N=30: SAT. This is the bare window and illustrates Prop. 2.2.
  - all, R=2, K=0: UNSAT at N=10, 20 and 60, consistent with Roma-Shem Theorem C. all, R=3, 4, 9/2, 5 at N=30: SAT. The window is too small, and the window encoding drops the omega-structure.
  - cross, K=0: R=1 UNSAT (N=15); R=3/2 UNSAT (N=40, 60); R=2 SAT (N=15, 30, 50, 70); R=3, 4 SAT (N=15, 30).
  - cross, K=1: R=3/2 UNSAT (N=40); R=8/5 UNSAT (N=50, 70); R=5/3 UNSAT (N=50, 70); R=7/4 SAT at N=50 and UNSAT at N=70; R=15/8 UNSAT (N=90); R=2 SAT (N=90).
  - half, R=3/2, K=1: SAT for N=30, 50, 70.
  Logs: `runs_cross.log`.
- `core.py N R K mode`: re-checks UNSAT with CaDiCaL, Glucose4 and Minisat22, then extracts a minimal unsatisfiable set (MUS) of APs and lag facts. Results: `core_3_2_K0.log` (10 APs, 24 facts), `core_3_2_K1.log` (8 APs, 24 facts), `core_5_3_K1.log` (24 APs, 60 facts), `core_7_4_K1.log` (37 APs, 95 facts). `verify_core_facts.py` validates every fact and AP in these cores.
- `handproof.py <core.log>`: a solver-free DPLL with transitive closure that prints a human-readable case tree. `handproof_3_2_K1.txt` has 3 leaves and is transcribed in Thm 5.1 Step 3. `handproof_5_3_K1.txt` has 15 leaves and `handproof_7_4_K1.txt` has 75 leaves.
- `lagtree.c`: DFS over list prefixes under lag constraints. It is abandoned because the two-sided tree blows up; window SAT is used instead.
