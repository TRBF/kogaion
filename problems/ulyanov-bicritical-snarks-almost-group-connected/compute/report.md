# Computation report — Ulyanov Problem 7.1 (bicritical snarks, almost-Z2^2/Z4-connected)

Written by the orchestrator from the `computer` subagent's final report (its own write of this file was blocked by the harness). 2026-12-01, MacBook Air M2 (8 GB).

## What was computed

Definitions exactly as in `../lit_check.md`: snark = cubic, not 3-edge-colourable, cyclically 4-edge-connected, girth ≥ 5; ∂f = Σ_out − Σ_in; almost-A-connected = every zero-sum b ≠ 0 admissible.

For each graph, the exact set of non-admissible zero-sum boundaries for A = Z2^2 and A = Z4:

| n | graphs | bicritical | bicritical almost-connected (both groups) | non-bicritical that fail (both groups) |
|---|---|---|---|---|
| 10 | 1 | 1 | 1 | – |
| 18 | 2 | 2 | 2 | – |
| 20 | 6 | 1 | 1 | 5 |
| 22 | 20 | 2 | 2 | 18 |
| 24 | 38 | 0 | – | 38 |
| 26 | 280 | 111 | 111 | 169 |
| 28 | 2900 | 33 | 33 | 2867 |
| 30 | 115 (HoG bicritical list) | 115 | 115 | – |
| 32 | 13 (HoG bicritical list) | 13 | 13 | – |
| 34 | 7 (random sample of 40,328) | 7 | 7 | – |

- n ≤ 28: all snarks, from House of Graphs; snark properties and bicriticality recomputed by our code. Our own generation (geng + filter) matches HoG for n ≤ 22 (canonical forms). Our bicritical sets match HoG's 4-vertex-critical lists for n ≤ 28.
- n = 30, 32: completeness of the bicritical lists is HoG's claim, not re-derived. n = 34 is a sample only; n ≥ 36 not done.
- Tietze's graph fails, with exactly 16 non-admissible b per group (matches the source's remark).

Non-admissible counts for non-bicritical snarks (Z2^2 count, Z4 count) : number of graphs:
- n = 20: (16,16):3, (28,28):2
- n = 22: (256,256):12, (448,448):3, (640,640):1, (784,784):1, (1360,976):1
- n = 24: (4,4):2, (4096,4096):23, (4099,4099):1, (7168,7168):6, (4384,4192):4, (7360,7232):1, (7744,7232):1
  - CORRECTION (orchestrator, 2026-12-01, recounted from `results/snarks_24.jsonl`): this line originally read "(4096,4096):26, (4099,4099):1, (7168,7168):6, (4384,4192):3, (7360,7232):1, (7744,7232):1", which sums to 38 but misassigns 3 graphs. The two (4,4) graphs each have exactly one non-colourable pair {u,v}; their 4 non-admissible b are 0 and the three nonzero two-vertex boundaries on {u,v} (as Lemma 5 predicts). Consequently Z2^2 and Z4 counts differ in 7 graphs with n ≤ 24 (1 at n = 22, 6 at n = 24), not 5 as stated below. Discrepancy first flagged by solver F.
- n = 26, 28: only one SAT-checked non-admissible two-vertex b recorded per graph.

## Method

Encode A on {0,1,2,3}; K = {0,2} is a subgroup in both groups. b = t + 2β, T1(b) = {v : t(v) = 1}.

- **Lemma 1.** b admissible ⇔ ∃ H ⊆ E with odd(H) = T1(b) such that β + c_H is even on every component of (V,H) (c_H = bit 1 of ∂f_H, f_H = 1 on H, 2 elsewhere).
- **Lemma 2.** If such an H is connected and spanning, b is admissible. Bad(G) := even sets T not the odd set of any connected spanning subgraph.
- **Lemma 3.** Aut(Z2^2) ≅ S3 permutes the three order-2 subgroups, so all three projections of a non-admissible Z2^2 boundary lie in Bad(G).
- **Lemma 4 (JLPT counting).** N(b) depends only on |A| and the zero-sum pattern of b on vertex sets.
- **Corollary.** G class 2 and Bad(G) = {∅} ⇒ almost-connected for both groups.
- **Lemma 5.** Nonzero b supported on {u,v} admissible ⇔ G−u−v 3-edge-colourable. Hence almost-A-connected ⇒ bicritical for every class-2 cubic graph.

Lemmas 1–5 are hand proofs by the computer agent (not yet independently verified); the reduction is cross-checked against reduction-free methods below.

Code (this directory): `level1_mitm.py` (Bad(G) by meet-in-the-middle transfer automaton), `level2.py` (GF(2) elimination + SAT per leftover b, `satcheck.py`), `pipeline.py`, `props.py`. Every "admissible" verdict has an explicit witness; every "non-admissible" verdict is SAT-UNSAT.

## Cross-checks

- Full transfer automaton vs brute force over all 3^15 f on Petersen.
- Exact automaton for all snarks n ≤ 22; two different Bad(G) methods on n = 24, 26 (`compare_v1_v2.py`, 67/67 agree).
- Pure SAT on all 278 almost-connected graphs: 707,498 nonzero b tested, all admissible; b = 0 non-admissible each time (`crosscheck_sat.py`, `crosscheck/`).
- Non-bicritical failures n = 20–24: 122/122 DRAT certificates verified by drat-trim (`make_certs.py`, `certificates/index.jsonl`).

## Results

Every bicritical snark checked: the only non-admissible zero-sum b is b = 0, for both groups, and Bad(G) = {∅}. No counterexample.

**Conjecture B (data-supported, stronger than 7.1):** for every bicritical snark, Bad(G) = {∅}, i.e. every nonempty even vertex set is the odd-degree set of a connected spanning subgraph. Among snarks checked: Bad(G) = {∅} ⇔ bicritical ⇔ almost-Z2^2 ⇔ almost-Z4. (This is solver B's condition (C1).)

Other patterns: Z2^2 and Z4 counts equal except in 7 graphs with n ≤ 24 (corrected from "5", see the n = 24 correction above); in 3 graphs on 24 vertices Bad(G) contains a 2-set that is not a non-colourable pair; in 31 of 61 non-bicritical graphs the non-admissible set is exactly {b : supp b ⊆ V(R), zero-sum on each component of R}, R = non-colourable-pair graph.

## Runtimes and resources

4 workers on the M2. n ≤ 24: 1–60 s/graph; n = 26: ~5 min total; n = 28: ~25 min total; n = 30: 15–65 s/graph; n = 32: 25–140 s/graph; n = 34: 20–980 s/graph. One n = 32 graph and the n = 34 sample reached ~6 GB/process with the first version and caused heavy swap; they were killed, memory use fixed (peak ~2.4 GB single process), n = 32 rerun.

nauty binaries in `tools/` are Linux ELF; geng/labelg were rebuilt from `tools/nauty.tar.gz` in the session scratchpad.

## Regenerating large artifacts

- `results/snarks_24.jsonl` (20 MB), `results_v1/snarks_24.jsonl` (25 MB): gitignored; regenerate with `pipeline.py` on the n = 24 HoG list (truncated copy in `results_compact/`).
- `gen/cubic_g5_*.g6`: `geng -cq -d3 -D3 -tf n`.
- `.cnf` / `.drat` certificates: gitignored by the repo rule; regenerate with `make_certs.py`.
- `data_hog/`: House of Graphs snark lists (external data).

## C2 test (and C1), requested by orchestrator for solver B's Thm 7

Definitions follow `attempts/solver_B_algebraic.md` Thm 7. (C1): every nonempty even T is odd(H) for a connected spanning H. (C2): for every nonempty even S there are vertex-disjoint cycles covering V∖S (cycles may pass through vertices of S; vertices of S may also be uncovered), each cycle containing an even number of vertices of V∖S. The orchestrator's paraphrase, "2-factor of G−S", is narrower; I used the Thm 7 wording.

**Exhaustive result (from the exact pipeline, `c2_exhaustive_from_pipeline.py`, `logs/c2_exhaustive.txt`).**
- By Thm 1 with T = ∅, (C2)(S) holds iff b = 2·1_S is admissible.
- The pipeline computes *all* non-admissible b with T1(b) = ∅ exactly, and (C1) is exactly "Bad(G) = {∅}".
- For every bicritical snark processed, both hold **for all 2^(n−1)−1 nonempty even sets**:
  - n=10: 1, 18: 2, 20: 1, 22: 2, 26: 111, 28: 33 (all bicritical snarks of these orders);
  - n=30: 115 and n=32: 13 (HoG bicritical lists);
  - plus the 7 sampled 34-vertex graphs (`results_large/`).
- **No counterexample to (C1) or (C2).**

**Independent sampled check (`c1c2.py`, `run_c1c2.sh`, results in `c1c2/`, summary in `logs/c1c2_summary.txt`).** This check does not use the meet-in-the-middle or level-2 code.
- Sets tested per graph:
  - all |S| = 2;
  - all |S| = 4 when C(n,4) ≤ 3000, otherwise 3000 random 4-sets;
  - 300 random 6-sets;
  - 300 random even sets.
- C1 is decided per set by the exact NFA in `stage1.is_good`.
- C2 is decided per set by SAT (b = 2·1_S, Z2^2). Each SAT model is decoded to H = {e : f(e) odd} and checked directly against the C2 wording: degrees 0/2, V∖S covered, even parity per cycle.
- Results:

| set of graphs | graphs | sets tested | graphs failing C1 | graphs failing C2 | witness-check errors |
|---|---|---|---|---|---|
| bicritical n=10..28 (all), HoG bicritical lists n=30, 32 | 278 | 1,041,189 | 0 | 0 | 0 |
| non-bicritical n=20, 22, 24 (all), 40 each at n=26, 28 | 141 | 503,622 | 141 | 141 | 0 |

**Contrast with non-bicritical snarks.**
- Every non-bicritical snark tested fails both (C1) and (C2) already at |S| = 2. The failing 2-sets are the pairs {u,v} with G−u−v not 3-edge-colourable, as Thm 6 / Thm 7(iii) require.
  - Example: graph6 `Y?GI?cAGG??A_G??o@?_Bc??C@I?G@A?CC???B?A??@?@?@A??@???K_` (n=26) fails C1 and C2 at S = {1,2} and S = {1,6}.
- From the full lists for n ≤ 24 (`logs/c2_exhaustive.txt`), the failing S of non-bicritical snarks have sizes 2, 4, 6 and in two graphs 8. All non-colourable pairs always fail.
- So among all snarks examined: (C1) ⇔ (C2) ⇔ bicritical ⇔ almost-Z2^2-connected ⇔ almost-Z4-connected.

RAM: at most 2 workers, under 100 MB per process. Runtime: about 35 min in total.

## Round 2: KC / GKC search

Computer subagent, 2026-12-01. All code and outputs are in `round2/`. Statements follow `../attempts/critic_round1.md` §3 and §5 verbatim. Z2^2 = {0,1,2,3} under XOR, and a realization of b is a nowhere-zero f with ∂f = b.
- **KC(x,y;z).** Let G be class-2 cubic and G−x−y 3-edge-colourable. Then some realization f0 of c(1_x+1_y) and some d ∉ {0,c} have z in the component of x in {e : f0(e) ≠ d}. Equivalently, the union of these components over all realizations, all c and both d is V.
- **GKC(b',x,d).** For admissible b', x ∈ supp b' and d ∉ {0,b'(x)}: every w ∉ supp b' lies in comp_x(H_d(f')) for some realization f'.
- **GKC0 (as I implemented it, the all-pairs version).** For admissible b' = c·1_{S'} and every x ∉ S': every w ∉ S' lies in comp_x(H_c(f')) for some realization f'.

Machine: M2 / 8 GB, at most 2 workers, every process < 450 MB (bdp at n=16 peaks at ~400 MB; everything else < 5 MB). Total wall time about 1.5 h.

### Method and files
- `round2/g6.h`, `class2.c`: graph6 parser and a 3-edge-colourability filter (backtracking). Graphs come from `geng -c -d3 -D3 n` (all connected simple cubic graphs) and `geng -ct -d3 -D3 22` (triangle-free), using the Mac build of nauty in the session scratchpad.
  - Graph counts reproduce the known values: 19, 85, 509, 4060, 41301 and 510489 connected cubic graphs for n = 10..20, and 97546 and 1,435,720 triangle-free connected cubic graphs for n = 20, 22.
  - Class-2 counts: n=10: 2, 12: 5, 14: 34, 16: 212, 18: 1614, 20: 14059; triangle-free n=22: 3835.
- `kc.c`: KC tester. For each pair it enumerates all 3-edge-colourings of G−x−y (first edge's colour fixed; the cover is S3-invariant). It extends each colouring in every possible way: both orders at a common neighbour of x and y, and all 3 colours on xy if x ~ y. The union of the {c,t}-Kempe components of x is accumulated, with early exit once the cover is full.
- `gkc.c`: GKC/GKC0 tester. It enumerates all realizations of b' directly (backtracking, closing-vertex checks, no cap, early exit once all covers are full). b' is taken up to S3, which is legitimate because the covers are S3-equivariant. Modes: exhaustive over supports of size k1..k2, or random.
- `bdp.c`: exact sets of admissible boundaries for Z2^2 and Z4 on cubic graphs with n ≤ 16, by DP over edges. Values are encoded as t + 2β and the last vertex is dropped. It compares the two groups per odd-set T.
- Independent checks (different code paths, Python, no colouring-extension lemma):
  - `verify_kc_cex.py`: generic enumeration of realizations of c(1_x+1_y) for every c, plus 3-support admissibility.
  - `verify_gkc0.py`, `verify_gkc_fail.py`: the same approach for GKC0 and GKC failures.
  - `bdp_check.py`: numpy set-DP on full base-4 vectors. It agrees with `bdp` on all 19 cubic graphs with n=10 and all 5 class-2 graphs with n=12.
  - The critic's `kc_test.py` gives identical missing sets on the n=18 and n=20 counterexamples.
- Commands (from `round2/`):
  - `geng -cq -d3 -D3 n | ./class2 > data/class2_n.g6`
  - `./kc < file.g6`
  - `./gkc exh K1 K2 < file.g6`
  - `./gkc rand NS SEED K1 K2 < file.g6`
  - `./bdp < data/class2_n.g6`
  - `python classify.py`, `python cyc4count.py`, `python collect_cex.py kc_18.out kc_20.out kc_tf22.out`
  - `python verify_kc_cex.py kc_counterexamples*.json`
- Runtimes:
  - geng: n=20 2.5 min; triangle-free n=22 13.5 + 16.5 min, run as 2 parts.
  - kc: < 10 s per class except n=34 (4.4 min) and n=36 (1.8 min).
  - gkc exhaustive: n=18 with k ≤ 9 took 7 min.
  - bdp: n=16 took 5 min.

### Task 1: KC

**KC is false for class-2 cubic graphs in general, including 3-edge-connected girth-5 graphs and non-bicritical snarks. It holds in every bicritical snark tested (n ≤ 36).**

| graph class (exhaustive unless noted) | graphs | colourable pairs | KC-failing pairs (triples) | failing graphs |
|---|---|---|---|---|
| class-2 connected cubic, n=10/12/14/16 | 2/5/34/212 | 70/203/1734/13186 | 0 | 0 |
| class-2 connected cubic, n=18 | 1614 | 120989 | 5 (20) | 1 (has a bridge) |
| class-2 connected cubic, n=20 | 14059 | 1229389 | 129 (554) | 16: 15 with a bridge, 1 3-edge-connected of girth 5 |
| class-2 triangle-free connected cubic, n=22 | 3835 | 486731 | 11 (54) | 5: 1 with a bridge, 4 3-edge-connected (girth 4,4,4,5) |
| all snarks (HoG, girth ≥5, cyc. 4-e.c.), n=20/22/24/26 | 6/20/38/280 | 1121/4466/9881/85543 | 0 | 0 |
| all snarks, n=28 | 2900 | 1016828 | **133 (266)** | **31 (all non-bicritical)** |
| bicritical snarks (HoG lists), n=10,18,20,22,26,28,30,32 | 1+2+1+2+111+33+115+13 | all pairs | 0 | 0 |
| bicritical snarks, HoG list n=34 / n=36 | 40328 / 13720 | 22624008 / 8643600 | 0 | 0 |

- Structure of every KC-failing graph with n ≤ 22 (`kc_counterexamples.json`, 145 (graph,pair) records, 22 graphs): every one has cyclic edge-connectivity ≤ 3. Bridges occur in 17 graphs; the other 5 are 3-edge-connected with a nontrivial 3-edge-cut.
- Cyclically 4-edge-connected class-2 graphs tested: n=18: 2, n=20: 6, triangle-free n=22: 31 (20 of girth 5 and 11 of girth 4). None fails KC.
- Smallest 3-connected counterexample, `S????A?O@_D?BAD@BOF??OW?Ao?M?CA_?` (n=20, girth 5): x=2, y=15, z ∈ {6,18}.
  - Structure: two copies of Petersen−v, P1 = {2,3,4,5,10,11,12,13,14} and P2 = {0,1,7,8,9,15,16,17,19}. One pair of dangling edges is joined directly (edge 2–15 = xy). The other two pairs are joined through the edge 6–18. The missing z are exactly the two middle vertices 6, 18.
  - Here {x,y} is an edge of a 3-edge-cut. G−2−15 has 72 colourings (first colour fixed) and 648 realizations over all c.
  - The 3-support {2,15,6} is non-admissible (independent check) even though G−2−15 is colourable. So the corollary "a non-admissible 3-support has all three pairs non-colourable" (solver C, §3) is also false in general.
- Snark counterexamples at n=28 (`kc_counterexamples_snarks28.json`): 31 non-bicritical snarks of girth ≥5 and cyclically 4-edge-connected. In every failing pair exactly 2 vertices z are missing. Example: `[?_W@e?GG?G?_A??g?GCP?_O?KGG???G???A???Y??@???W?C?C???Bd????`??@`, x=0, y=2, z ∈ {1,11} (z=1 and z=11 are adjacent). In all 133 failing pairs the 3-supports {x,y,z} are non-admissible.
  - **So KC is not a general fact about class-2 cubic graphs, nor about snarks. It must use bicriticality, beyond the colourability of G−x−y for the given pair.**
- Independent verification: `verify_kc_counterexamples.txt` (145/145 agree) and `verify_kc_counterexamples_snarks28.txt` (133/133 agree). Both use generic enumeration of all realizations of c(1_x+1_y), and the missing sets match exactly.

### Task 2: GKC and GKC0

Bicritical snarks; "b'" counts b' up to S3. All b' tested were admissible.

| n (graphs) | supports tested | b' | GKC tests / fails | GKC0 tests / fails |
|---|---|---|---|---|
| 10 (1) | **all** (k=2..10) | 43946 | 657920 / 0 | 2550 / 0 |
| 18 (2) | all k ≤ 9 | 110.9M | 1.92e9 / 0 | 1.41M / 0 |
| 20 (1) | all k ≤ 7 | 8.43M | 1.15e8 / 0 | 0.62M / 0 |
| 22 (2) | all k ≤ 6 | 5.21M | 6.13e7 / 0 | 2.66M / 0 |
| 26 (111) | all k ≤ 4 | 6.96M | 5.50e7 / 0 | 3.74e7 / **44** |
| 28 (33) | all k ≤ 4 | 2.82M | 2.23e7 / 0 | 1.65e7 / 0 |
| 30 (115), 32 (13) | all k ≤ 4 | 13.1M, 1.94M | 1.04e8 / 0, 1.54e7 / 0 | 8.33e7 / 0, 1.33e7 / 0 |
| 26, 28 random | 33,000 / 33,000 per graph, k uniform in 5..n | 3.66M, 1.09M | 1.14e8 / 0, 3.59e7 / 0 | 6.1e4 / 0, 1.8e4 / 0 |

- **GKC: 0 failures on bicritical snarks.**
- **GKC0 (all-pairs version) fails in 4 bicritical 26-vertex snarks** (HoG indices 13, 22, 42, 106): 5 constant 2-supports b' = c(1_u+1_v), giving 91 distinct 4-sets S = S'∪{x,w}. File: `gkc0_counterexamples_bicritical26.json`. Example: `Y?HI@eOGG??B_??@g???T?a??@k?????CO?????gO?????L@??O???E_`, S'={3,9}, x=10, w=18. All 96 realizations of c(1_3+1_9) separate x from w in H_c.
  - All 91 failures were re-confirmed by `verify_gkc0.py`. For **every** one of these 4-sets, a different split (P,Q) of S into two pairs works.
  - So the existential (weak) GKC0 survives. The induction must choose the pair to peel and cannot use an arbitrary one.
- Contrast with all snarks n=20/22/24, k ≤ 4 (`gkc_exh2-4_allsnarks_*.out`): GKC fails on 2 / 1028 / 5915 admissible b' and GKC0 on 4 / 407 / 2093. All failures are in non-bicritical graphs. 4 sampled failures were re-verified by `verify_gkc_fail.py`, including realization counts.

### Task 3: Z4 vs Z2^2 (exact, all class-2 connected cubic graphs n ≤ 16, any connectivity)

`bdp_{10,12,14,16}.txt`, 253 graphs. In both groups the odd-set is T(b) = {v : b(v) ∉ {0,2}}, where 2 = (0,1) in Z2^2.
- The hypothesis "every 2-support admissible" (equivalently, every G−u−v colourable) holds in exactly one of the 253 graphs: Petersen. Petersen is almost-connected for both groups, so the requested claim is true but nearly vacuous at n ≤ 16. Among snarks up to n=32 it was already known from round 1: bicritical ⇔ almost-Z2^2 ⇔ almost-Z4.
- **(S1) Twin rule, |T| ≤ 2.** Z4 b = t + 2β is admissible ⇔ the Z2^2 boundary t + 2(β + 1_{min T}) is admissible (for T = ∅, ⇔ (0,1)β). This is exactly Prop 4 (equal zero patterns). There are 0 violations in 253 graphs × all b with |T| ≤ 2. For |T| ≥ 4, generically no Z2^2 boundary has the same zero pattern.
- **(S2) Per-T implication Z2^2 ⇒ Z4.** For every even T: if every zero-sum Z2^2 b with T(b) = T is admissible, then so is every Z4 b with T(b) = T. This held in **all 253 graphs, with 0 exceptions**. With the converse included, the two conditions coincide (same set of T carrying a non-admissible b) in 252 of 253 graphs.
- **The converse fails:** `O???E?oBEAWOKGI_Ao?W_` (n=16, one bridge) has 2048 T where Z4 is fully admissible but Z2^2 is not. Total non-admissible counts: Z2^2 287,309,824 and Z4 274,726,912. Per-T counts differ on 4096 T. In the other 252 graphs the per-T counts are identical.
- **Suggested S_Z4 for solver F:** (S2) gives "almost-Z2^2 ⇒ almost-Z4" for any cubic graph, since almost-Z2^2 makes every Z2^2 T-class fully admissible. It is supported on all class-2 cubic graphs n ≤ 16, and it is consistent with the n ≤ 24 snark data, where Z4 never has more non-admissible b than Z2^2. It is unproved. A proof would need, per T, an injection from Z4-bad to Z2^2-bad β-classes. The count inequality N4(T) ≤ N2(T) was not tabulated and should be checked before being claimed.

### Surprises / conjectures
1. KC fails in 31 non-bicritical 28-vertex snarks even though G−x−y is colourable. Any proof of KC must use bicriticality globally, not just colourability of the one pair. The critic's §3 suggestion ("KC needs no bicriticality") is refuted.
2. Every KC failure with n ≤ 22 has a ≤3-edge-cut, with a common pattern: x, y on the cut and z on a 2-vertex "bridge piece".
3. Conjecture (data: all bicritical snarks with n ≤ 32, plus the HoG n=34 and n=36 lists): KC holds in every bicritical snark.
4. GKC0 must be existential in the choice of pair. The all-pairs version fails at n=26 bicritical.

### Limitations
- The n=22 class-2 search covers triangle-free graphs only. Graphs with triangles at n=22 were not enumerated (about 7.3M connected cubic graphs; the geng time was judged too long).
- For n=30–36 bicritical snarks, completeness of the HoG lists is taken on trust.
- GKC is exhaustive only for the support sizes listed; larger supports were sampled at n=26, 28.
- GKC0 is an implementation of the critic's one-line description, in the all-pairs form plus the existential check on failures.
- bdp works only for n ≤ 16 (memory 2^(2n−2) bits per set).
- Task 3 was run on the class-2 graphs only, not on all cubic graphs.
