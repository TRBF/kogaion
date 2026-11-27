# Computation report: rc(G)=2 for non-complete G with delta(G) >= n/2 (Hahn Problem 4.1 / CLRTY Problem 4.3)

## What was computed (precise ranges, definitions used)
"rc2(G)" means there is a red/blue edge colouring in which every non-adjacent pair u,v has a common neighbour w with c(uw) != c(wv).
For delta >= n/2 this is equivalent to rc(G) <= 2, because diameter <= 2 and a 2-coloured rainbow path has length <= 2.
For odd n the hypothesis delta >= n/2 means delta >= (n+1)/2. In every case below the bound used is delta >= ceil(n/2).

**Exhaustive part.** All connected graphs up to isomorphism with delta >= ceil(n/2), excluding K_n:

| n | geng call | graphs tested (non-complete) | rc2 | rc>=3 | decided by |
|---|---|---|---|---|---|
| 4 | -c -d2 4 | 2 | 2 | 0 | SAT + exhaustive brute force (exact counts) |
| 5 | -c -d3 5 | 2 | 2 | 0 | SAT + exhaustive brute force (exact counts) |
| 6 | -c -d3 6 | 18 | 18 | 0 | SAT + exhaustive brute force (exact counts) |
| 7 | -c -d4 7 | 28 | 28 | 0 | SAT + exhaustive brute force (exact counts) |
| 8 | -c -d4 8 | 423 | 423 | 0 | SAT + brute force (94 exact counts, 329 first-found) + LS |
| 9 | -c -d5 9 | 1,164 | 1,164 | 0 | SAT + LS |
| 10 | -c -d5 10 | 108,375 | 108,375 | 0 | SAT + LS |
| 11 | -c -d6 11 | 868,310 | 868,310 | 0 | SAT + LS |
| 12 | -c -d6 12 (120 parts) | 495,369,039 | 495,369,039 | 0 | LS with certificate re-check |
| 13 (restricted) | -c -d7 -D8 13 (200 parts) | 120,527,472 | 120,527,472 | 0 | LS with certificate re-check |

- For n = 13 only graphs with every degree in {7, 8} were tested. The full delta >= 7 class has about 1.5e10 graphs (estimated from a 1/10000 split) and was not attempted.
- n = 12 total: the parts sum to 491,445,443 + 3,923,597 = 495,369,040 including K_12, which matches an independent `geng -cu -d6 12` count of 495,369,040.
- n = 13 total of 120,527,472 matches an independent `geng -cu -d7 -D8 13` count (`geng_count_n13.log`).

**Sanity / near-threshold part.** I ran all connected graphs with delta >= ceil(n/2) - 1 for n = 5..11 through the same local-search pipeline. Every LS failure was then decided by SAT. This shows that the pipeline does detect rc >= 3, and it lists the extremal examples one below the threshold.

**Structured and random families beyond the exhaustive range.** All have delta >= ceil(n/2) and are non-complete:

| family | file | #graphs | n range | rc>=3 found |
|---|---|---|---|---|
| all circulants C_n(S) with degree in {D, D+1, D+2}, D = ceil(n/2), up to multiplier equivalence | fam/circulants.g6 | 5,379 | 5..30 | 0 |
| C_{4k+1}^k (the extremal rc=3 circulant) plus a random minimal edge cover of its complement | fam/circ4k1_plus_cover.g6 | 12,000 | 9,13,17,21,25 | 0 |
| random regular graphs of degree D or D+1 | fam/random_regular.g6 | 18,000 | 13..24 | 0 |
| G(n,p), p in [0.35, 0.55], repaired to delta >= D by adding edges | fam/random_repaired.g6 | 18,000 | 13..24 | 0 |
| near K_{m,m}: K_{m,m} minus up to 3 cross edges per vertex plus inside edges, repaired to delta >= m | fam/near_Kmm.g6 | 10,500 | 12..24 | 0 |
| near 2K_m: 2K_m minus inside edges plus a perfect cross matching plus extra cross edges, repaired | fam/near_2Km.g6 | 10,500 | 12..24 | 0 |
| complements of random (n-1-D)-regular graphs | fam/complement_regular.g6 | 5,400 | 13..30 | 0 |
| random Cayley graphs Cay(G,S), every non-cyclic group of order 8..32 (110 groups, GAP SmallGroups), S inverse-closed with \|S\| in {D, D+1}, up to 1500 distinct S per group | fam/cayley.g6 (+ .tags) | 126,067 | 8..32 | 0 |
| K_m x K_2 (prism over K_m, the hardest graph found at n = 12) | fam/KmxK2.g6 | 13 | 6..30 | 0 |

## Method + files
All files are in `/data/code/conjecturesgobrr/problems/hahn-rainbow-connection-dirac-rc2/compute/`.
- `rc2ls.c` (`gcc -O2 -march=native -o rc2ls rc2ls.c`) is a C WalkSAT-style local search over edge colourings. The objective is the set of non-adjacent pairs with no rainbow 2-path. It uses 30% noise and restarts every 100|E|+1000 flips, up to 2e6 flips.
  - Every colouring it finds is re-verified by a separate routine (`indep_check`) that recomputes everything from the adjacency matrix and a colour matrix. No `BUG` lines ever occurred.
  - It prints `FAIL` when no colouring is found and `DIAM3` when some pair has no common neighbour.
  - LS can only certify rc2. Every FAIL was sent to SAT.
- `rc2sat.py` is an exact SAT decision using pysat CaDiCaL 1.5.3. Encoding: one aux y_{uvw} -> (x_uw XOR x_wv) per path, one clause OR_w y_{uvw} per non-adjacent pair, and x_{e0} = True for colour symmetry. Each model is verified by an independent Python checker using networkx and frozenset edge keys.
- `brute.py` is a third, independent method. It uses its own graph6 parser and numpy enumeration of all 2^(|E|-1) colourings. It counts valid colourings exactly when |E| <= 22 (n <= 7) or |E| <= 18 (n = 8); otherwise it stops at the first valid colouring.
- `frac.c` is a heuristic, floating-point Monte Carlo estimate of the fraction of uniformly random colourings that are valid. I used it only as a hardness measure.
- `families.py`, `cayley.py`, `groups.g` (GAP export of multiplication tables to `groups_tables.txt`) and `g6util.py` generate the families. `analyse_sub.py` gives structure of the sub-threshold rc >= 3 graphs.
- Runners:
  - `run_n12.sh` (MOD=120, P=3): about 86 min wall on a heavily shared machine (load ~70), 53 CPU-min, plus part 0 rerun separately.
  - `run_n13.sh` (MOD=200, P=3, plus one extra worker): about 40 min wall.
  - SAT n=10 and n=11 (`sat_n10.out`, `sat_n11.out`): about 25 min wall total on 3 processes.
- Outputs:
  - `n12/err_*`, `n13/err_*`: per-part stats lines `graphs= complete= failed= ...`.
  - `n12/out_*`, `n13/out_*`: empty unless FAIL, HARD (>50 flips) or DIAM3.
  - `sub/` near-threshold scans; `fam/*.out` family results; `brute_results.txt`; `frac_*.txt`; `geng_counts.log`.
- Commands:
  - Exhaustive SAT: `.venv/bin/python rc2sat.py graphs/nN.g6 3`.
  - LS: `geng -cq -dD n | ./rc2ls 2000000 50 SEED`.
  - Families: `.venv/bin/python families.py 1` (sections 1-4), then `.venv/bin/python families.py 1 5,6`, then `./rc2ls 5000000 200 < fam/X.g6`.

**Bug found and fixed during the run (affects nothing in the final results).** The original `rc2ls` used the command-line seed directly as the xorshift state. Part 0 was launched with seed 0, which makes a constant RNG, so the solver never moves. This produced 25k false FAILs in n12 part 0 (the first was K_{6,6}, which SAT immediately showed is rc2).
- Fix: the seed is now hashed and forced to be nonzero.
- n12 part 0 and sub-n11 part 0 were rerun with the fixed binary and gave 0 failures.
- The buggy outputs are kept as `*.buggy_seed0` for transparency.
- Parts 1..119 had nonzero seeds and are valid.
- No other part used seed 0. n13 used seeds 1000+i.

## Results
**Main result: no counterexample.** Every non-complete graph with delta >= ceil(n/2) has rc = 2 in each of these cases:
- n <= 12, exhaustively: 495,369,039 graphs at n = 12.
- n = 13, all graphs with degrees in {7, 8}.

The n <= 11 cases are decided by an exact SAT solver as well as LS; n <= 8 also by exhaustive brute force.
None of roughly 205,000 structured or random graphs with n up to 32 had rc >= 3.
The smallest n for which exhaustive verification was completed: n = 12, the full class.

**Near threshold, delta >= ceil(n/2) - 1.** Every FAIL was confirmed UNSAT by SAT. Diameter-2 graphs with rc >= 3:

| n | delta >= | graphs | DIAM3 | diam-2, rc>=3 |
|---|---|---|---|---|
| 5 | 2 | 10 | 0 | 1 (C_5) |
| 6 | 2 | 60 | 12 | 3 |
| 7 | 3 | 149 | 0 | 1 (FQjRo: degrees 3^6 4) |
| 8 | 3 | 2,588 | 280 | 22 |
| 9 | 4 | 15,470 | 0 | 4 (HEherik = C_9(1,2), HQhVTh[ (4-regular, \|Aut\|=16), HQhTUh}, HQhVTh]) |
| 10 | 4 | 1,249,971 | 56,982 | 195 |
| 11 | 5 | 22,849,509 | 0 | 5 (JQhTQiitR~?, JQhTQjitP}?, JQhTQjilQ}?, JQhTQjinQn?, JCXmd`msty?) |

- For odd n, the sharpness of delta >= (n+1)/2 is witnessed at n ≡ 3 (mod 4) too: n = 7 and n = 11, not only by C_{4k+1}^k. All of these examples have several vertices of degree exactly (n-1)/2.
- For n = 9 there is a second (n-1)/2-regular rc >= 3 graph besides C_9(1,2): HQhVTh[.

**Hardest graphs at the threshold.** The fraction of uniformly random colourings that are valid is exact for n <= 8 and a 20,000-sample estimate (heuristic) for n >= 9:

| n | hardest graph | fraction valid | note |
|---|---|---|---|
| 6 | EUZw | 0.2344 (exact: 240/1024) | |
| 7 | FUzro | 0.4436 (exact) | |
| 8 | GQyurg | 0.0382 (exact: 2504/65536) | 4-regular, complement is a cubic graph with \|Aut\|=16 |
| 9 | HQyurj~ | ~0.21 | |
| 10 | IQjUjqm]O | ~0.004 | 5-regular, \|Aut\|=320 |
| 12 (6-regular only) | KQhVUiy\T\Ji = K_6 x K_2 | ~0.0008 | |

K_m x K_2 (2K_m plus a perfect matching, the BBF "close to 2K_{n/2}" regime) gives random-valid fractions 0.245, 0.062, 0.0103, 0.0012, 8e-5, 5e-6 for m = 3..8.
- So random colourings fail badly for even n near the extremal 2K_{n/2} structure.
- Local search still solves it instantly: at most 91 flips for m <= 15. An explicit colouring works: matching red, both cliques blue.

Solve effort:
- Maximum LS flips over the whole n = 12 class was 20, and 14 for n = 13 restricted.
- SAT times are all < 2.1 s at n <= 11, and the slowest are dominated by Python overhead. The slowest at n = 10 were IFzf~z{~_ and IFz~~~~~w; I did not treat these as structurally hard.
- The hardest family seen was near_2Km, with at most 96 flips.

## Surprises / conjectures suggested by data
1. There is no hint of a counterexample. Even exactly at the threshold, rc2 colourings are found in a handful of local-search flips. The data support an affirmative answer to the c = 0 question for small n.
2. Even n is the critical case. The random-colouring success rate decays roughly 10x per +2 in n at the threshold, so the log2 n term in the CLRTY/Gimbel bound is genuinely needed for random colourings. The hardest graphs for random colourings are K_{n/2} x K_2, which is near 2K_{n/2}, and those have a trivial structured colouring. This is consistent with the BBF stability approach.
3. For odd n, below-threshold rc >= 3 graphs with diameter 2 exist for n = 5, 7, 9, 11. That includes n ≡ 3 (mod 4), where there is no C_{4k+1}^k. They are always nearly (n-1)/2-regular. None of them survives adding edges to reach delta >= (n+1)/2, since the exhaustive n <= 12 runs cover all such supergraphs.

## Candidate counterexamples (with independent verification)
None. The only rc >= 3 graphs found are below the threshold (the delta = ceil(n/2) - 1 lists above, files `sub/fail_n*.g6`). Each was confirmed UNSAT by the CaDiCaL SAT encoding. C_5 and C_9(1,2) were also confirmed by exhaustive brute force with 0 valid colourings.

## Limitations
- n = 12 and n = 13 rely on LS plus an independent C certificate re-check rather than SAT or a Python check. Each positive answer has a verified explicit colouring inside the C program, but these were not written to disk because there are 6e8 of them. LS never failed in-range, so no SAT fallback was needed.
- n = 13 covers only max degree <= 8. n >= 14 was not covered exhaustively.
- Family tests are random samples, not exhaustive. Circulants are exhaustive up to multiplier equivalence for n <= 30 and degree <= D+2.
- Hardness fractions for n >= 9 are Monte Carlo floating-point estimates (heuristic).
- No DRAT proofs were produced, because no UNSAT in-range instance arose.
