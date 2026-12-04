# Verification — ulyanov-bicritical-snarks-almost-group-connected (2026-12-01/02)

Object verified: `claims.md` (partial results; Problem 7.1 itself remains OPEN). Verifiers read only statement.md, lit_check.md and claims.md.

## 6.1 Statement fidelity (V1) — MATCHES
Definitions (snark = cubic, class 2, cyclically 4-edge-connected, girth ≥ 5; bicritical; ∂f = Σ_out − Σ_in; admissible; almost-A-connected) match the verbatim source (lit_check.md). Nothing claims to solve 7.1. Two wording fixes applied (almost-A-connected / b = 0 remark; Theorem 1 headline now separates complete n ≤ 28 from HoG-list n = 30, 32).

## 6.2 Novelty re-check — see lit_check.md, section "6.2 novelty re-check"
Problem still OPEN. Computations (first beyond n = 18), small-support theorems, shift lemma / Thm 4.6, reduction to (ND), KC counterexamples: NEW. Two-point lemma and converse: KNOWN in substance (Máčajová–Škoviera). (C1) ⇒ 7.1: easy corollary of Catlin/Lai. L0.4: Kochol 2022. HoG bicritical counts confirmed against arXiv:2112.04335 table.

## 6.3 Adversarial review — no substantive error found by any verifier
- **V1** (`verification/V1_report.md`, high confidence): own code from scratch. Snark and bicritical counts for all n ≤ 28 recomputed (1/2/6/20/38/280/2900; 1/2/1/2/0/111/33), bicritical sets byte-identical to HoG. Method M1 (direct boundary automaton, no lemmas from claims.md, checked vs brute force on 30 graphs): Petersen, both Blanuša snarks almost-connected in both groups; 22 non-bicritical snarks (n = 20, 22) give exactly the lab's non-admissible counts in both groups (incl. 1360 vs 976). Method M2 (own Bad(G) with explicit witnesses, relies on (★)): Bad = {∅} for all bicritical snarks n ≤ 26 and, after the 2026-12-02 follow-up run requested by the user, for all 33 bicritical snarks at n = 28 (`verification/V1/cover_28*.jsonl`, `V1/cmp28.py`: V1's set = lab's set = HoG list; lab and V1 agree on 33/33). Item 6 certificates reproduced. NOT independently rechecked: n = 30, 32, 34.
- **V2** (`verification/V2_report.md`, high confidence): §0, Items 1–3 CORRECT by hand; (★) matches brute force over all f on all cubic n ≤ 8 and Petersen; two-point lemma and Item 3 tested by SAT on all 253 class-2 cubic n ≤ 16 + three n = 18: 0 failures. Minor: undefined "W" in E4 (fixed); M–Š "snark" allows loops (irrelevant here); Thm 3.5 hypothesis stronger than needed.
- **V3** (`verification/V3_report.md`, ~90%): Items 4–7 CORRECT; exhaustive checks on all class-2 cubic n ≤ 12; KC 0 failures n ≤ 16; certificates A, B, C reproduced by own backtracking enumerator. Fixes: Thm 4.3 T = ∅ case (fixed), E4 "W" (fixed).

## 6.4 Formal verification — NOT POSSIBLE on this machine
`tools/manifest.json`: lean = false (public clone on a MacBook Air; Lean tier not installed). Formalizer not dispatched. lean: none (reason: Lean tier absent). Candidates for later formalization: Theorem 2.1, criterion (★), certificates of Item 6 (finite, decide-able).

## Verdict
PARTIAL. Computational extension (complete for n ≤ 28, HoG lists for 30, 32) plus proved partial theorems; independent recomputation covers every bicritical snark with n ≤ 28 (complete lists). Same-model-family reviewers; human expert review recommended.
