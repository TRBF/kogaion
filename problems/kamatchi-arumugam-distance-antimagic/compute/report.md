# Computation report: Kamatchi–Arumugam distance antimagic conjecture (computation-only round)

## What was computed
Definition: G on n vertices is distance antimagic if some bijection f: V -> {1..n} makes the open-neighbourhood
sums w(u) = sum_{v ~ u} f(v) pairwise distinct. Twin-free = no two vertices with equal open neighbourhood
(isolated vertices count: two isolated vertices are twins). Graphs need not be connected.

Easy direction: if N(u) = N(v) with u != v then w(u) = w(v) for every f, so G is not distance antimagic. The content is the converse.

Results (all orders: every graph from nauty, connected or not):

| n | all graphs (geng) | with twins | twin-free | OEIS A004110(n) | labelling found for all twin-free? |
|---|---|---|---|---|---|
| 8 | 12346 | 4299 | 8047 | 8047 | YES (exact counts too, C and numpy agree on all 8047) |
| 9 | 274668 | 68754 | 205914 | 205914 | YES (plus an exact count of valid labellings for every graph, C) |
| 10 | 12005168 | 1990286 | 10014882 | 10014882 | YES: ALL of them, 100% done |

A004110 is titled "graphs without endpoints", but its comments say it also counts "mating graphs", which have no
two vertices with identical neighbour sets, i.e. twin-free graphs. Our twin-free counts match it at n = 8, 9, 10.

**So Conjecture 3.1 holds for all graphs of order <= 10.** Orders 1-7 follow from the literature; we did not rerun them in this round.
Every twin-free graph at n = 9 and 10 was solved by random sampling: 64 samples, then up to 2000 more random tries.
The local-search and exact-backtracking fallbacks were never needed (counts 0/0), and no NONE lines occurred.
Hardness: at n=10, 382 twin-free graphs got 0 of 64 random samples right. For those 382, dal's exact backtracking count
gives at least 98100 valid labellings out of 10! (min 2.7%, for ICOedPKL?), file hard/n10_zero_dalcount.txt.
Minimum exact count over all twin-free graphs: n=8 1856/40320 (GQyurg); n=9 14184/362880 (HEhbtjK, HEhethk).

Trees (Conj. 3.2), n = 1..26: every tree from gentreeg. A tree is twin-free iff no two leaves share a neighbour (n >= 3).
A labelling was found for every twin-free tree. Tree totals match A000055 for n <= 22; beyond 22 the twin lines were not
stored, so this comparison was not made. The twin-free tree counts match OEIS A002988 (offset 0, "trimmed trees")
for all n = 1..26: 1,1,0,1,1,2,3,6,10,21,39,82,167,360,766,1692,3726,8370,18866,43029,98581,227678,528196,1232541,2888142,6798293.
For trees the random stage alone increasingly fails, so local search was needed. At n=26: 6571714 trees solved by the random stage, 226579 by local search, 0 left unsolved.

## Method + files (all under this directory)
- `dal.c` / `dal`: C search. For each graph6 it checks twin-freeness, then tries K random labellings, then 2000 more random tries, then local search,
  then exact backtracking (n <= 14). A line reading NONE would mean a counterexample. Build: `gcc -O3 -march=native -o dal dal.c`.
- `verify.py`: an INDEPENDENT checker that shares no code with dal.c. It decodes graph6 with networkx and checks every line:
  every T line really has twins, and every certificate line is twin-free and its labelling is a permutation with distinct sums.
  Result on n8 (c8 file), n9 (8 parts) and n10 (16 parts): `TOTAL lines 12287883 twin 2059040 certified 10228843 FAIL 0`
  (output in `verify_out.txt`). Per-order line totals equal the A000088 graph counts at n = 9 and 10.
- `np_count.py` (numpy, all n! permutations) and `brute_count.py` are independent exact counters. n=8: the C counts and numpy counts
  agree on all 8047 twin-free graphs (n8/c8_counts.txt vs n8/np8_counts.txt, 0 mismatches).
- `tree_leafcheck.py NMIN NMAX`: an independent tree checker (networkx). It checks tree-ness, that "twin-free" matches the leaf
  criterion, and every certificate. It compares the totals with A000055 and A002988. Outputs `tree_check_1_22.txt` and `tree_check_23_26.txt`: 0 bad lines.
- Scripts: `run_n9.sh` (8 parts, also exact counts), `run_n10.sh` (16 parts, resumable via partI.done), `run_trees.sh NMAX [NMIN]`
  (gentreeg | copyg -g | dal; twin lines are kept only for n <= 22).
- Runtimes on 16 cores: n10 search took 15 s wall (!). verify.py took about 3 min. Trees 1..22 took under 1 min, 23..26 took 7.6 min,
  and the tree checks took 10 + 15.5 min. n9 with exact counts took 60 min (an earlier session).

Large artifacts are gitignored and must be regenerated:
`compute/n10/*.txt.xz` (103 MB, `./run_n10.sh`) and `compute/trees/*.txt.xz` (324 MB, `./run_trees.sh 26`).
n8/ and n9/ (< 5 MB each) are committed.
Note: nauty `gentreeg` and `copyg` had to be built: `cd tools/nauty2_8_9 && make gentreeg copyg`.

## Surprises / conjectures suggested by data
- For general graphs, a random labelling works with probability at least about 2.7% at every n <= 10.
  The search is trivial, so order 11 (about 1.0e9 graphs, A004110(11) = 912908876 twin-free) looks feasible in hours on 16 cores.
  The bottleneck there is geng plus I/O; do NOT store certificates, keep only summary statistics plus hard cases.
- For trees, the success probability of a random labelling decays with n. This fits the birthday heuristic,
  since the sums of leaves are single labels. Local search still solves every case easily up to n = 26.

## Candidate counterexamples
None. No NONE line appears anywhere.

## Limitations / what remains
- We trust nauty to generate each isomorphism class exactly once. Our checks are: the per-order totals match A000088 and A000055, and all graph6 strings within each file are distinct.
- At n=10, exact labelling counts exist only for the 382 graphs that missed all 64 random samples, and only from dal.
  The independent numpy recount of those 382 (`cut -d' ' -f1 hard/n10_zero_of_64.txt | python np_count.py`) was NOT run,
  because the machine was out of memory and the run was stopped at the orchestrator's request. The certificates themselves ARE independently verified.
- Trees n >= 27 were not attempted.

## Resume on another machine (repo root = directory containing ORCHESTRATOR.md)
```
cd tools/nauty2_8_9 && make geng gentreeg copyg && cd -
cd problems/kamatchi-arumugam-distance-antimagic/compute
gcc -O3 -march=native -o dal dal.c
./run_n10.sh                                   # n=10, ~15 s on 16 cores
../../../.venv/bin/python verify.py n10/part*.txt.xz n9/part*.txt.xz
./run_trees.sh 26 && ../../../.venv/bin/python tree_leafcheck.py 1 26
cut -d' ' -f1 hard/n10_zero_of_64.txt | ../../../.venv/bin/python np_count.py > hard/n10_zero_npcount.txt   # needs about 1 GB RAM
./run_trees.sh 28 27                           # extend trees (n=28: about 2e9 trees, about 40 min)
# order 11: geng -q 11 i/64 | ./dal 16 SEED 0 0 > /dev/null  (stats on stderr; keep only NONE lines)
```
