# Verification report: hahn-rainbow-connection-dirac-rc2 (computational PARTIAL)
Verifier date: 2026-11-27. Verifier code is in `verification_compute/`: `rcv.c`, `run.sh`, `checkfail.py`, `out/`, `sub_n*.out`, `checkfail_*.out`. None of the original code was reused.

## Statement fidelity: MATCHES
- **Source wording.** I re-read the arXiv:2411.10046 PDF. Problem 4.1 (Hahn) asks: "Does there exist c >= 0 such that if G is non-complete of order n with delta(G) >= n/2 + c then rc(G)=2? In particular, does delta(G) >= n/2 imply rc(G)=2?" This is the same question as CLRTY 2008 Problem 4.3, and statement.md matches it.
- **Odd n.** delta is an integer, so delta >= n/2 means delta >= ceil(n/2). For odd n that is delta >= (n+1)/2. This is the reading the run used (`geng -d ceil(n/2)`).
- **Reduction to a colouring condition.**
  - Take non-adjacent u, v. Then N(u) and N(v) are both subsets of V \ {u,v}, so |N(u) ∩ N(v)| >= 2·delta - (n-2) >= 2. Hence diam(G) <= 2.
  - A rainbow path using 2 colours has at most 2 edges.
  - rc(G) = 1 if and only if G is complete.
  - So for non-complete G with delta >= n/2: rc(G) = 2 if and only if some red/blue colouring gives every non-adjacent pair a common neighbour w with c(uw) != c(wv). This is exactly the condition that was computed.

## Independent recomputation
**Method (`rcv.c`).** My own graph6 parser, then an exact DPLL search over edge colours.
- Each non-adjacent pair gives the constraint "some w has x_uw != x_wv".
- A unit-witness forcing rule propagates values, and conflicts are detected.
- One colour-symmetry break: edge 0 is red.
- Every colouring found is re-checked from scratch against the adjacency matrix. There were 0 BUG lines in all runs.
- RC3 is reported only after the complete search is exhausted, so both answers are exact. No local search is involved.

**(a) Exhaustive, n <= 11, using `geng -cq -d ceil(n/2)`:**

| n | non-complete graphs | rc2 | rc>=3 | diam>=3 |
|---|---|---|---|---|
| 4 | 2 | 2 | 0 | 0 |
| 5 | 2 | 2 | 0 | 0 |
| 6 | 18 | 18 | 0 | 0 |
| 7 | 28 | 28 | 0 | 0 |
| 8 | 423 | 423 | 0 | 0 |
| 9 | 1,164 | 1,164 | 0 | 0 |
| 10 | 108,375 | 108,375 | 0 | 0 |
| 11 | 868,310 | 868,310 | 0 | 0 |

`geng -cu -d6 11` gives 868,311, which is the 868,310 above plus K_11. This agrees with the report exactly.

**(b) n = 12, not fully exhaustive.** I did two things:
- All 7,849 connected 6-regular graphs on 12 vertices (`geng -d6 -D6 12`, count checked with `-u`): all are rc2.
- Residue classes 7, 31, 58, 77, 99 and 113 of `geng -c -d6 12 r/120`. That is 23,220,824 graphs, about 4.7% of 495,369,040: all are rc2, and K_12 is not among them.
  - The per-class counts are identical to the original `n12/err_r` counts.
  - The residue classes are geng's own split, so this is not a uniform random sample.

A run of the remaining 114 classes (about 1 hour on 6 cores at the measured speed) was blocked by the session's permission policy, so I did not run it.

From the original logs:
- The `n12/err_*` parts sum to 495,369,040, which matches `geng -cu`.
- The total is failed=0 and the maximum LS flips is 20.
- `out_0` (the rerun) is empty. Only `out_0.buggy_seed0` holds the seed-0 false FAILs, as disclosed.

**(c) Below threshold, connected graphs with delta >= ceil(n/2) - 1.** Counts from my exhaustive run:

| n | graphs (incl. K_n) | diam3 | diam 2, rc>=3 |
|---|---|---|---|
| 5 | 11 | 0 | 1 |
| 6 | 61 | 12 | 3 |
| 7 | 150 | 0 | 1 |
| 8 | 2,589 | 280 | 22 |
| 9 | 15,471 | 0 | 4 |
| 10 | 1,249,972 | 56,982 | 195 |
| 11 | 22,849,510 | 0 | 5 |

- These reproduce the claim exactly. Their definition is "delta >= ceil(n/2) - 1, diameter 2, rc >= 3". Every one of the 231 graphs in fact has delta = ceil(n/2) - 1 exactly.
- Comparing canonical forms (labelg) with `compute/sub/fail_n{5..10}.g6` shows identical sets. The n = 11 g6 strings are identical character for character.
- Each listed graph was checked separately (`checkfail.py`, networkx) for delta, for diameter = 2, and for rc >= 3:
  - n <= 9: exhaustive enumeration of all 2^|E| colourings with no symmetry breaking. Every graph had 0 valid colourings.
  - n = 9, 10, 11: a separate CNF encoding without symmetry breaking, solved by CaDiCaL (UNSAT) and checked with drat-trim. Each of the 4 + 195 + 5 proofs was VERIFIED.
- Sanity check of the brute-force checker: K_{3,3} gives 264 valid colourings and C_8(1,2) gives 2504. The 2504 agrees with the report's figure for its hardest n = 8 graph (2504/65536).

**(d) Extremal examples.**
- C_5 = C_5^1 is canonically equal to `DUW`.
- C_9(1,2) = C_9^2 is canonically equal to `HEherik`.
- Both are in the lists, and both have 0 valid colourings by brute force.
- The n ≡ 3 (mod 4) examples are genuine. FQjRo (n = 7) has 0 of 2^11 colourings valid. The five n = 11 graphs are DRAT-verified UNSAT. All have delta = (n-1)/2 and diameter 2.

## Issues found
1. (MINOR) The report refers to `sub/fail_n*.g6`, but the n = 11 file is `fail_n11_partial.g6`. The name suggests an incomplete scan, yet the n = 11 sub-threshold scan was complete: the 20 parts sum to 22,849,510, which matches `geng -cu`, and my own exhaustive run finds the same 5 graphs.
2. (MINOR / scope) The report's n = 12 claim rests on LS plus an in-program certificate re-check. Nothing was written to disk. I independently confirmed only 4.7% of the class plus all 6-regular graphs. The remainder rests on their logs, which are internally consistent.
3. (MINOR) The table rows "SAT + brute force" are accurate. The report's "rc >= 3" is a lower bound only, and rc is not determined exactly. That is fine for the claim as stated.

No mathematical or computational error was found.

## Verdict
- (a) n <= 11 exhaustive: CORRECT. Independently reproduced with an exact method.
- (b) n = 12: CORRECT as far as I checked. I independently confirmed 23.2M graphs (6 of 120 geng classes) and all 7,849 6-regular graphs. The remaining ~95% rests on the original LS logs, which are consistent; there is no gap in logic, only in independent replication.
- (c) Below-threshold examples: CORRECT. The counts 1, 3, 1, 22, 4, 195, 5 were reproduced exactly, and every graph has a brute-force or DRAT certificate.

## Confidence
High for (a) and (c): there are two independent exact methods and certificates. Moderate to high for the unreplicated part of (b).
