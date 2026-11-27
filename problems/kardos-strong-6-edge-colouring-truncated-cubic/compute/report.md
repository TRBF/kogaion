# Computation report — Kardoš Problem 4.1: is χ'_s(T(G)) = 6 for every simple cubic G?

Date: 2026-11-27. Agent: computer. All code/outputs in this directory.

## What was computed (precise ranges, definitions used)

* **T(G)** (truncation): one vertex (v,e) per incidence of v with edge e; the 3 vertices at v form a triangle; each edge uv
  of G becomes the edge (u,e)(v,e). |V(T)| = 3n, |E(T)| = 9n/2.
* **Strong 6-edge-colouring**: map E(T) → {0..5} such that two edges get different colours whenever they share a vertex
  or some edge of T joins an endpoint of one to an endpoint of the other (= proper colouring of L(T)^2).
  Since the triangle at a vertex plus its 3 pendant edges form a 6-clique in L(T)^2, χ'_s(T(G)) ≥ 6 always, and we fix
  those 6 edges (at vertex 0) to colours 0..5 (colour-symmetry breaking; sound).
* **Graphs**: all connected simple cubic graphs from `geng -c -d3 -D3 n` (nauty 2.8.9).
  * n = 4, 6, …, 20: **exhaustive** (all 556,471 graphs).
  * n = 22: see table (exhaustive if 240/240 chunks complete; 7,319,447 graphs in total).
  * **Bridged graphs**: via an exact reduction (below) we additionally covered **every simple cubic graph with a bridge on n ≤ 24
    vertices** and, more strongly, every bridged G having some bridge with a side of ≤ 19 vertices.
* Tracked versions: **(B)** all simple connected cubic G; **(C)** simple bridgeless cubic G (Kardoš's intended version).

## Method + files

* `tcol.c` (main engine; build: `gcc -O2 -march=native -c tcol.c -Icadical_local && g++ -o tcol tcol.o cadical_local/libcadical.a -lstdc++`):
  reads graph6, builds T(G) and the conflict graph L(T)^2 (conflict = endpoints equal or adjacent in T, via a T-adjacency matrix),
  runs DSATUR backtracking with a node limit (50,000); if the limit is hit, falls back to **CaDiCaL** (git HEAD in
  `tools/cadical`, linked as a library; same CNF as `tsat.py`). Every colouring found is re-checked by `verify()`, which
  recomputes conflicts **from G's adjacency** (same triangle / pendant-edge test), not from the conflict matrix.
  Also computes bridges, bipartiteness, claw-freeness. Flags: `-p` piece mode (see below), `-c` count colourings, `-k#` colours.
* `tsat.py`: independent Python pipeline (networkx parse, own T construction, pysat CaDiCaL 1.9.5). Used for n ≤ 16 (results
  in `runs/`, `summarize.py`) — identical counts to `tcol`.
* `indep_check.py`: third, independent path: T built on `nx.MultiGraph` keys, L(T)^2 via `nx.line_graph`+`nx.power`,
  colourability via **OR-tools CP-SAT** and a separate Python DSATUR backtracker. `indep_batch.py` ran CP-SAT on 944 graphs
  (all of n ≤ 14, every 20th of n=16, every 400th of n=18, and 20 of the hardest SAT-fallback cases from n = 18, 20):
  944/944 colourable (`control/indep_sample.out`).
* Runners: `run_c.sh n mod` (n ≤ 20, outputs `cruns/`), `run_c22.sh` (n = 22, 240 geng chunks, `cruns22/`),
  `run_p.sh k mod par` (1-pole pieces, `pruns/`); aggregation `csummary.py`.
* `tpole.c` + `poles_analyze.py`: boundary-state sets of 2-poles (for 2-edge-cuts), `poles/m*.txt`.
  (`poles.py` in this directory is a near-duplicate helper of `poles_analyze.py` of unclear origin — not used for any result below.)

### Controls (pipeline validation)

| instance | expected | tsat.py | indep_check (CP-SAT / backtrack) |
|---|---|---|---|
| T(K4) (12 v) | 6 | 6 | 6 / 6 |
| T(K_{3,3}) (18 v) | 6 (L–R Thm 1.1) | 6 | — |
| prism = T(3-bond) | 9 | 9 | not 8-col, 9-col |
| Tanwar's T(M), 18 v (M: 6-vertex multigraph, digons B_iC_i, bridge A_1A_2) | 7 | 6: UNSAT, 7: SAT | 6: UNSAT/UNSAT, 7: SAT/SAT |
| all G on 10 v with k = 5 colours | UNSAT (6-clique) | — | tcol: 19/19 FAIL |

For the Tanwar control the 6-colour CNF and a CaDiCaL DRAT proof are in `control/tanwar_TM_k6.{cnf,drat}`;
`drat-trim` reports **s VERIFIED**. Sanity vs theorems: every bipartite G and every bridgeless claw-free G was found
6-colourable (as Labbate–Romaniello Thms 1.1/1.2 require).

### Exact reductions used

**Bridge lemma (1-poles).** Let e = xy be a bridge of G, splitting G into 1-poles P ∋ x and P' ∋ y (P = side with x of
degree 2). In T(G) the edge e* = x₀y₀ (x₀, y₀ the corners on e) conflicts exactly with the 5 edges of the "5-clique" at x
(triangle at x and the two other pendant edges at x) and the 5 at y; the only other cross-conflicts are between the two
port-triangle edges at x₀ and the two at y₀. Hence a 6-colouring of T(G) restricts to colourings of T(P), T(P') (with the
half-edge removed), and conversely, given colourings of T(P), T(P') (each leaves ≥1 colour a missing on its 5-clique; port
pair A ∌ a), permute colours of T(P') so that a' = a and A' ∩ A = ∅ (possible: 4 colours outside {a} ∪ A, need a 2-set)
and colour e* with a. **So T(G) is strongly 6-colourable iff both T(P) and T(P') are.** (Tanwar's M is exactly two copies
of a bad multigraph 1-pole Q glued by a bridge; confirmed: Q glued by a bridge to the good piece Z below is also not
6-colourable, by tsat and by CP-SAT/backtracking.)
Consequently: (B) has a bridged counterexample iff some simple **1-pole** P (connected, one vertex of degree 2, others
degree 3) has T(P) not strongly 6-colourable. We tested 1-poles P with k = 5, 7, …, 19 vertices (geng `-c -d2 -D3 k
(3k-1)/2:(3k-1)/2`, all such graphs have exactly one degree-2 vertex) by closing them with the fixed good 1-pole Z
(= K4 with one edge subdivided, the 5-vertex piece) via a bridge (`tcol -p`).

**2-edge-cut states (2-poles).** For a 2-pole D (two degree-2 vertices u, v) the boundary state of a colouring of T(D) is
(a, A, b, B): a = the unique colour missing on u's 5-clique (forced colour of the cut edge at u), A = colours of the two
port-triangle edges at u; same for v. Gluing D1, D2 by edges u1u2, v1v2 is colourable iff there are states with a=a', b=b',
A∩A'=∅, B∩B'=∅. `tpole` computes the full state set (60 incremental CaDiCaL calls per 2-pole, normalised a=0, A={1,2},
then closed under S6).

## Results (tables where useful)

**Main enumeration** (`csummary.py`; every graph decided — no unresolved/timeout instance; "OK" = strongly 6-edge-colourable,
with a verified colouring; "FAIL" = proved not 6-colourable). Counts of graphs agree with the known numbers of connected
cubic graphs (1, 2, 5, 19, 85, 509, 4060, 41301, 510489, 7319447) and of connected cubic bipartite graphs.

| n | #G | geng chunks done | bridgeless: 6 / ≥7 | bridged: 6 / ≥7 | bipartite 6/≥7 | bridgeless claw-free 6/≥7 | bridgeless non-bip. with claw 6/≥7 | SAT fallbacks |
|---|---|---|---|---|---|---|---|---|
| 4 | 1 | 1/1 | 1 / 0 | 0 / 0 | 0 / 0 | 1 / 0 | 0 / 0 | 0 |
| 6 | 2 | 1/1 | 2 / 0 | 0 / 0 | 1 / 0 | 1 / 0 | 0 / 0 | 0 |
| 8 | 5 | 1/1 | 5 / 0 | 0 / 0 | 1 / 0 | 1 / 0 | 3 / 0 | 0 |
| 10 | 19 | 1/1 | 18 / 0 | 1 / 0 | 2 / 0 | 1 / 0 | 15 / 0 | 0 |
| 12 | 85 | 1/1 | 81 / 0 | 4 / 0 | 5 / 0 | 3 / 0 | 73 / 0 | 0 |
| 14 | 509 | 1/1 | 480 / 0 | 29 / 0 | 13 / 0 | 2 / 0 | 465 / 0 | 0 |
| 16 | 4060 | 1/1 | 3874 / 0 | 186 / 0 | 38 / 0 | 4 / 0 | 3832 / 0 | 13 |
| 18 | 41301 | 12/12 | 39866 / 0 | 1435 / 0 | 149 / 0 | 8 / 0 | 39709 / 0 | 119 |
| 20 | 510489 | 12/12 | 497818 / 0 | 12671 / 0 | 703 / 0 | 10 / 0 | 497105 / 0 | 1654 |
| 22 | 7319447 | 240/240 | 7187627 / 0 | 131820 / 0 | 4132 / 0 | 16 / 0 | 7183479 / 0 | 23013 |

(Columns 6–8 are sub-classes; bipartite graphs are all bridgeless.) CPU: n=20 ≈ 70 core-min, n=22 ≈ 18 core-h
(machine shared, load 80–130). n ≤ 16 was also done with the independent `tsat.py` pipeline: identical results.

**Bridged graphs beyond n=22 (1-pole pieces, `pruns/`)**: all 1-poles P on k vertices are good (T(P) strongly 6-colourable):

| k | 5 | 7 | 9 | 11 | 13 | 15 | 17 | 19 |
|---|---|---|---|---|---|---|---|---|
| #1-poles | 1 | 4 | 19 | 114 | 839 | 7618 | 83134 | 1059165 |
| bad | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

By the bridge lemma, if a simple bridged G has χ'_s(T(G)) ≥ 7 then for **every** bridge of G one side is a bad 1-pole, so
has ≥ 21 vertices; the other side has ≥ 5 (odd). Hence: **every simple cubic graph with a bridge on ≤ 24 vertices has
χ'_s(T(G)) = 6**, and any bridged counterexample to (B) has ≥ 26 vertices and every bridge has a side with ≥ 21 vertices.

**2-poles (2-edge-cuts, `poles/`)**: state sets of all connected 2-poles on m = 4, 6, …, 14 vertices
(1 + 4 + 19 + 113 + 835 + 7589 = 8561 2-poles; masks in `poles/m*.txt`, analysis `poles/analysis.txt`, `poles/types.txt`).
Only **6 distinct state sets** occur (out of 3600 possible states (a,A,b,B)), and they are completely explained by local structure:

| state-set size | which 2-poles |
|---|---|
| 3600 (all states) | every 2-pole with m ≥ 8 whose poles are **non-adjacent** (7442 of them) |
| 3420 | m ≥ 8, poles **adjacent**, no common neighbour; missing exactly the "partition" states {a}∪A ⊔ {b}∪B = all 6 colours |
| 3240 | m ≥ 8, poles adjacent with a common neighbour (pole edge in a triangle); missing the partition states and the states with b = a, B ∩ A = ∅ |
| 2460 / 3240 / 3480 | the small exceptions m=4 (diamond, poles = its degree-2 vertices) and m=6 |

All 6 sets are pairwise compatible in both orientations. Consequence: every bridgeless cubic G with a 2-edge-cut whose two
sides each have ≤ 14 vertices satisfies χ'_s(T(G)) = 6 (includes graphs up to n = 28 with balanced 2-cuts).

**Number of colourings** (`counts_n*.txt`, 6-clique at vertex 0 fixed, so ×720 for all): minimum over G of the number of
strong 6-colourings of T(G) is 83 (n=4, K4), 396 (n=6), 16,284 (n=8), 1,799,172 (n=10). Counting was stopped at n=12
(too slow). No near-unique colouring exists at small n.

## Surprises / conjectures suggested by data

1. **No counterexample at all** for simple G: neither version (B) nor (C) fails up to n = 22 (exhaustive; T(G) up to 66
   vertices/99 edges), and (B) fails for no bridged G with n ≤ 24. The multigraph failure (Tanwar) is caused by the digon
   1-pole Q; simple 1-poles up to 19 vertices are all good.
2. **Bridges are not a source of difficulty for simple G**: the bridge lemma shows (B) restricted to bridged graphs ⇔ "every
   simple 1-pole P has T(P) strongly 6-colourable", and in fact the 1-pole state is irrelevant (any colouring of T(P) can be
   permuted to match across the bridge). DSATUR search effort on bridged graphs is not larger than on bridgeless ones
   (median ≈ 170–200 nodes at n=18, 20, independent of #bridges; mild increase with #triangles — at n=20 the fraction of
   bridged graphs needing the SAT fallback rises from 0% (0–1 triangles) to 3.5% (8 triangles); this is a search-order
   artefact, not a colourability obstruction).
3. **Suggested lemma (2-pole universality)**: *every 2-pole D with non-adjacent poles and |D| ≥ 8 realises all 3600 boundary
   states; with adjacent poles it realises all states except the 180 "partition" states (and, when the pole edge lies in a
   triangle, also except the 180 states with b = a and B ∩ A = ∅)* — verified for all 2-poles with ≤ 14 vertices. If proved, it would make every 2-edge-cut
   reducible and reduce (C) to 3-edge-connected cubic graphs (with the small exceptions handled directly). Similarly the
   bridge lemma reduces (B) to (B restricted to 1-poles), i.e. essentially to the bridgeless case plus a degree-2 vertex.
4. Of the bridgeless graphs, the hardest DSATUR instances (SAT fallback; ≈0.3% at n=20, 22) are not concentrated in any of
   the tracked classes; all were colourable by CaDiCaL quickly.

## Candidate counterexamples (with independent verification)

**None found.** No simple cubic G with χ'_s(T(G)) ≥ 7 exists on ≤ 22 vertices, and none with a bridge on ≤ 24 vertices.
(The positive control, Tanwar's multigraph T(M), is correctly reported as 7 by all three independent code paths, with a
drat-trim-verified DRAT certificate in `control/`.)

## Limitations

* Positive results (colourable) are certified by explicit colourings checked in `verify()` (derived from G's adjacency,
  independent of the conflict matrix used in search); colourings were not saved to disk (they can be regenerated with
  `tcol -a`). No UNSAT instance arose among simple G, so no DRAT proofs were needed beyond the control.
* n = 24 bridgeless (≈ 1.1×10^8 graphs) not attempted (would need ≈ 300 core-hours at the observed rate).
* Per-graph output lines (bridged graphs / SAT fallbacks, with DSATUR node counts) are gzipped: `cruns*/*.out.gz`, `pruns/*.out.gz`.
* The 2-pole lemma is empirical (m ≤ 14), not proved. The bridge lemma is proved above (short argument) and was
  sanity-checked on Tanwar's gadget.
* The 1-pole closure uses Z (K4 with a subdivided edge) as the far side; this is valid by the bridge lemma since T(Z-side)
  is colourable (n=10 bridged graph = Z+Z is colourable).

## Reproduce

```
gcc -O2 -march=native -c tcol.c -Icadical_local -o tcol.o && g++ -o tcol tcol.o cadical_local/libcadical.a -lstdc++
./run_c.sh 20 12            # n ≤ 20 (cruns/)
./run_c22.sh                # n = 22, 240 chunks (cruns22/)
./run_p.sh 19 40 3          # 1-poles on 19 vertices (pruns/); k ≤ 17: geng -cq -d2 -D3 k e:e | ./tcol -p
geng -cq -d2 -D3 m e:e | ./tpole > poles/m$m.txt   # e = (3m-2)/2;  python poles_analyze.py poles/m*.txt
python csummary.py          # table
python indep_batch.py control/indep_sample.g6       # CP-SAT cross-check
```
