# Maintainer reproduction: binary-determinant-spectrum (PR #2, c-delort), 2026-12-01/02

VERDICT: REPRODUCED. Every number, hash and verdict in `compute/report.md` and `verification.md` was reproduced on the
lab's Azure VM (16 cores, 62 GB; Ubuntu, gcc, Python 3.12) from a fresh clone of the PR branch at 3fcd958, with the
PR's code, with the PR's second enumerator (V2), and with a third enumerator written by the maintainer in an earlier
session without reading the PR's code. The exact commands are in `job.sh` below; the VM log is `job.log`.

## 1. Gram enumeration, T = 739 (PR code, `src/gram.c`)
- 7 patterns in parallel, 65 s wall.
- 392,206 candidates, all distinct. SHA-256 of the candidate list (comment lines stripped, glob order)
  `1a71277029ad3fd76640031235ab51b1ba520969c8c0b7aaac56792b77d98e48`, equal to the value in `compute/report.md`.
- `analyze.py`: 97 distinct values >= 739; every conjectured value >= 739 present; the 24 non-conjectured values are
  739, 766, 770, 782, 790, 804, 808, 812, 817, 828, 836, 846, 852, 880, 900, 918, 936, 960, 990, 1008, 1080, 1134, 1152, 1296.
- `out/t12_739.nonconj.txt`: 7,455 lines, SHA-256 `cf611f8e843496195accdf84373276e91f851236b03bd85ae3ee0ec2422df496`
  (equal to the report and to the committed file). Per-value counts identical to the report's table
  (442, 819, 27, 407, 262, 494, 561, 146, 976, 1127, 54, 521, 9, 54, 114, 113, 375, 90, 135, 465, 28, 121, 70, 45).

## 2. Non-decomposition of the 7,455 candidates (PR code)
- Frame search `src/decomp.c`, 15 processes: 22 s wall, **7,455 NONE**.
- SAT `sat_decomp.py` (python-sat, CaDiCaL 1.5.3), 15 processes: 802 s wall, **7,455 UNSAT**.

## 3. Independent enumerator V2 (`verification_compute/V2`, genum2.c)
- `sh run12.sh 739`: 100 s wall, all seven `a` exit 0.
- Invariant classes (v, a, tr G^2..tr G^8) of V2's full candidate output (`out/p_T739_a*.inv`, 1,155 classes) against
  the PR's 392,206 candidates: **1,155 = 1,155 classes, 97 = 97 values, no class or value on either side only**.
- V2's non-conjectured output (`.nc`, 24 values, 41 classes) is contained in the PR's classes.

## 4. DRAT certificates (`verification_compute/V3`, CaDiCaL 3.1.0 + drat-trim built from source on the VM)
- 49 class representatives (`reps.jsonl`): 49 UNSAT (rc 20), **49/49 `s VERIFIED`**, 22 s wall on 15 threads.
- All 7,455 instances, one CNF each with V3's encoding, CaDiCaL with DRAT output, drat-trim on every proof: **7,455 UNSAT, 7,455/7,455 `s VERIFIED`**, 1,729 s wall on 15 threads.
- `partA.py`: 811 positive values plus 0 = 812; 647 gap values in [739, 1457]; signed spectrum 2*811+1 = 1623.
- `controls.py`: negative control (+-1 order 10, v = 132, the known gap): 25/25 candidates UNSAT with DRAT verified; positive control: a SAT witness R with R R^T = G and |det R| = v*2^11 found for 73/73 conjectured values >= 739.

## 5. Third enumerator (maintainer's own `myenum.c`, written 2026-12-01 in an earlier review session)
- Different design: signed-value lex-max canonical form with switching only plus (S)/(L), float Cholesky pruning with a
  1e-7 margin, exact int128 Bareiss at the leaves. Validated at orders 8 and 10 in that session.
- `./myenum 12 739 a out` for a = 0..6: 433 s wall, 1,452,944 candidate lines (weaker symmetry breaking, hence more).
- Invariant classes against the PR's candidates: **1,155 = 1,155 classes, 97 = 97 values, nothing on either side only.**
  Three independently written enumerators (PR, V2, maintainer) agree on the complete set of candidate classes at T = 739.

## 6. Witnesses
- `check_witnesses.py witnesses_fill.json`: 812 entries, 0 bad, equal to the conjectured set (missing [], extra []).
- `witnesses_ge739.json`: 67 entries, 0 bad (covers the values >= 739 only, as intended).

## 7. Controls at small orders (PR code)
- +-1 order 10, T = 103: candidate values exactly {104, 105, 108, 110, 112, 116, 117, 120, 125, 128, 132, 144};
  all 25 candidates with v = 132 NONE (the known gap of 0-1 order 9); every other value has a decomposable candidate.
- +-1 order 8, T = 19: candidate values exactly {20, 24, 32}.

## Discrepancies
- None in any number, hash or verdict. Timings differ only by hardware.
- Note for readers: the committed V2 `.nc` files hold only the non-conjectured candidates; the full class list is in
  the `.inv` files, which is what the "1,155 classes" statement refers to.

## Trust base after this reproduction
- Completeness of the Gram enumeration: the written argument (reviewed in `maintainer-proof.md`) plus three
  independent implementations agreeing on 1,155 classes. No machine-checked proof of completeness.
- Non-decomposition: frame search, SAT, and DRAT proofs checked by drat-trim, all on the same 7,455 candidates.
- Lower bound: 812 explicit witnesses recomputed exactly.
