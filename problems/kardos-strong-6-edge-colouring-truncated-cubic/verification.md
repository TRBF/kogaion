# Verification report — attempts/01-reduction-and-class1.md (claims 1–4: bridge lemma, 2-edge-cut reduction, min-counterexample structure, fidelity)

Independent code: `verification_compute/` (`tcore.py`: truncation + strong-conflict graph computed from
graph distances, NOT from the attempt's Lemma 0.1, + DSATUR backtracking; `states.py`: brute-force boundary-state
sets St(D) and an independent implementation of the rung operator Φ; `run1.py`, `run2.py`, `poles1.py`).
None of the attempt's code (`rung.py`, `polestates.py`, `ladder_facts.py`, `witnesses.py`) was imported.

## Statement fidelity: PARTIAL (as the attempt itself says)
Original (Kardoš, arXiv:2511.02892 Pb 4.1): χ'_s(T(G)) = 6 for every cubic G. First formulation is false for
multigraph bases (Tanwar). The attempt states and works on (B) simple connected cubic and (C) simple connected bridgeless
cubic; it proves only reduction lemmas, not the conjecture, and labels itself PARTIAL. All auxiliary graphs used in the
induction are simple: closures cl(D_i) (poles distinct and non-adjacent), D+w (w is a NEW vertex joined to two distinct
poles: no parallel edges), Z5 (K4 with a subdivided edge), P+bridge+Z5. No multigraph leaves the class.
Lemma 1 is stated for loopless multigraphs although "k-pole" was defined as simple — harmless (only used for simple G).

## Claim-by-claim

### (1) Bridge lemma — CORRECT
* Conflict structure. Lemma 0.1 checked by hand (all cases) and computationally: my conflict graph is built from
  distances in T(G) directly and all derived state sets agree with the attempt's numbers. Bridge e = xy in T(G) is the
  external edge (x,e)(y,e); it lies in Q_x and Q_y and conflicts with exactly the 5 other edges of Q_x and the 5 of Q_y
  (10 edges); external edges have no type-(ii) conflicts. The report's phrase "the only other cross-conflicts are between the
  two port-triangle edges at x0 and the two at y0" refers to triangle–triangle conflicts (type (ii)), not to the bridge;
  consistent with Lemma 0.2.
* Lemma 1 statement is precise: aug-T(P) = T(P) plus a pendant edge at a new third port of Δ_x. (⇒) by subgraph
  restriction (∗) (leaf ↦ port (y,e)). (⇐) σ with σ(a') = a, σ(A') ⊆ Ω∖({a}∪A) (3 colours available, need 2; a'∉A'
  so consistent) exists; Lemma 0.2 across e. Correct.
* Remark (a): "T(P) with x's port of degree 2" means Δ_x with an unused port; pendant edge sees ≤5 colours → addable.
  Correct but notation loose (MINOR). Report.md says "4 colours outside {a}∪A" — it is 3 (typo in report, attempt is right).
* Remark (b): Z5 unique 5-vertex 1-pole (complement degree sequence (2,1,1,1,1) ⇒ P3∪K2), 1-poles have odd order ≥5;
  T(Z5+bridge+Z5) strongly 6-colourable — re-checked independently (`poles1.py` on k=5).

### (2) 2-edge-cut reduction — CORRECT (abstract facts re-derived independently)
Independent recomputation (`run1.py`, `run2.py`):
* S6-orbits on the 3600 states: exactly 12, each = one kind. |C| = 180, one orbit.
* My own Φ: |Φ(C)| = 900, no a=b state; Φ²(C) = Φ³(C) = Φ⁴(C) = 3420 states (= all except the partition kind) ⊇ C.
  Hence Φ^k(C) ⊇ C for all k ≥ 2 (monotonicity). F1 confirmed.
* Single rung (F2): the D1-kinds that can be completed through one rung against some c ∈ C are exactly Gw ∪ {equal}
  (8 kinds). The attempt's 8 explicit witnesses + k=2,3 chains also pass their own checker (`check_witnesses.py`: all True).
* w-gadget: the kinds compatible with a vertex w on both poles are exactly the 7 Gw kinds (exhaustive over 720 local
  states × 3600). The hand proof of Lemma 2.3 is also correct (h_3 ∉ {a,b}∪A∪B kills partition; A=B forces A ⊆ {c_3}).
* Φ validated against brute force on concrete graphs: St(diamond)=2460, St(diamond+1/2/3 rungs)=3240/3420/3420, each equal
  to Φ of the previous; all four 6-vertex 2-poles: |St| = 3240 (adjacent poles) or 3480, C ⊆ St, a Gw-state exists,
  Φ(St(D)) = St(D+rung). This is independent of the attempt's polestates.py.
* Ladder decomposition (§2.4): checked by hand — shores connected; poles distinct; shift step valid (p' ≠ q' else a bridge);
  terminates (a shore with adjacent poles has ≥4 vertices, shores shrink by 2); shifting S and S̄ separately yields
  D1 – L_k – D2 with k = #shifts. Closure bridgelessness proof correct (both cases b ≠ pq / b = pq).
* Gluing / closure ⇒ C ⊆ St(D): correct (pendants at non-adjacent poles do not conflict; necessity of Lemma 0.2 on pq gives
  A∩B=∅).
* Induction well-founded: closures have |D_i| < n; for k=1, H1 = (D1+w)+bridge+Z5 has |D1|+6 < |D1|+|D2|+2 = n iff
  |D2| ≥ 6, and the case |D2| = 4 (diamond; unique 4-vertex 2-pole, D2+w = Z5 good) is handled separately. All
  auxiliary graphs simple, connected, cubic. Theorem A, B, C proofs correct.

### (3) Minimum counterexample structure / "≥ 42 vertices" — CORRECT, conditional on computation
* Theorem B (min counterexample to (B) is 3-edge-connected or P+bridge+Z5) and Theorem C: correct.
* ≥ 42: D_i + w bad 1-pole ⇒ |D_i|+1 ≥ 21 using "all 1-poles on ≤ 19 vertices good" ⇒ n ≥ 42. Conditional on
  compute/report.md. My checks: geng counts of 1-poles k=5..17 = 1,4,19,114,839,7618,83134 match the report; the 40
  k=19 chunk logs sum to TOTAL 1059165, OK 1059165, FAIL 0, HARD 0 (matches report count; my independent geng count for k=19 is also 1059165, so the
  run covered every 19-vertex 1-pole). Independently re-decided with my own solver: ALL 1-poles with k ≤ 13 (977 graphs) good. k=15 attempted with
  my Python solver but timed out (too slow); k = 15..19 rest on the project's tcol/CaDiCaL run only.

### (4) Statement fidelity — see top. Lemmas are for simple G; the w-gadget creates no multi-edges.

## Issues found
1. "What was actually proved", item 5: "In particular: if (B) holds for all bridged graphs below order n, every bridgeless
   G of order n with a 2-edge cut is good." NOT implied as stated: Theorem A needs the closures cl(D_i) (bridgeless,
   possibly 3-edge-connected, smaller) to be good, which the hypothesis "(B) for bridged graphs below n" does not
   provide. Correct version needs also (C) below n (i.e. the minimum-counterexample setting of Theorem C). Severity:
   MINOR (misstated corollary; Theorems B, C themselves are right).
2. The ≥ 42 bound depends on the unverified-by-me 1-pole runs for k = 15, 17, 19 (independently confirmed only k ≤ 13).
   Severity: GAP only in the sense of being conditional; the attempt flags this itself.
3. Lemma 1 stated for multigraphs while poles are defined as simple graphs; Remark (a) notation "T(P) with x's port of
   degree 2" informal. MINOR.
4. Report.md (not the attempt) says "4 colours outside {a}∪A"; it is 3. MINOR, no effect.
§3 (class-1 paired scheme) was outside the requested scope; read Lemma 3.1–3.3 proofs, found no error (3.3 uses
simplicity to avoid Λ-loops), computations not re-run.

## Verdict: CORRECT (claims 1, 2, 4); claim 3 CORRECT conditional on the 1-pole computation (k ≤ 19)
Bridge lemma: CORRECT. 2-edge-cut reduction (Theorem A/B/C, Lemma 2.3, F1/F2): CORRECT. ≥42: CORRECT conditional.
Fidelity: PARTIAL by design (reductions only), simple class preserved.

## Confidence
High (~90%) for the reductions: every finite fact was re-derived with independent code (abstract Φ and brute-force
state sets of real graphs agree), and the hand arguments were checked line by line. The only real defect found is the
over-stated "in particular" sentence.
