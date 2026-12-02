# Verification report: kamatchi-arumugam-distance-antimagic (computational claim)

Verifier: independent `verifier` subagent, 2026-12-02. It did not see the solving process, and it used its own code.
The checker source is `verify_indep/kv.c`, written from scratch in C. It shares no code with `compute/dal.c`, `verify.py`, `np_count.py` or `tree_leafcheck.py`.
- It has its own graph6 decoder and its own sparse6 decoder. The sparse6 decoder lets trees be read straight from gentreeg without copyg.
- It tests twins by comparing open-neighbourhood bitmasks.
- It finds labellings by random search, then swap local search, then exact DFS.
- It checks every labelling it finds: the labelling must be a bijection onto {1..n} and the open-neighbourhood sums must be pairwise distinct.
- It also has an exact n! counter and a certificate checker.

## Claim checked
1. Every twin-free graph of order <= 10 is distance antimagic. There are 10,014,882 of them at n=10, and connected and disconnected graphs are both included.
2. Every twin-free tree of order <= 26 is distance antimagic. This is the tree case, KA Conj. 3.2.

## Statement fidelity: MATCHES (as a finite partial result)
- **AimPL source.** I fetched aimpl.org/graphstructureapp/1/ (with curl -k, because the cert has expired). Conjecture 1.45 there reads: "label the vertices with integers {1,...,|V(G)|} ... the sum of the labels on the neighbors of u differs from the sum of labels on the neighbors of v ... A graph is distance antimagic if and only if all the vertices have a distinct neighborhood." The computation uses the same notions:
  - open neighbourhood;
  - a bijection onto {1..n};
  - twin means N(u) = N(v) for distinct u and v.
- **Original paper.** This also matches Kamatchi–Arumugam 2013, Conj. 3.1, as quoted in lit_check.md.
- **Isolated vertices.** Two isolated vertices are twins, since both have empty N. One isolated vertex is allowed and gets weight 0. That is consistent with the definition.
- **Disconnected graphs.** geng was run without -c, so disconnected graphs are covered. The result therefore holds whether or not the conjecture is meant only for connected graphs.
- **Trees.** "Every support vertex has exactly one leaf" (KA Conj. 3.2) is the same as twin-free for trees. Two vertices of degree >= 2 that share their whole neighbourhood would form a cycle, so tree twins can only be leaves with a common neighbour. For n <= 2 there is nothing to check.
- **Scope.** This is a finite verification. It must stay labelled PARTIAL and must not be called SOLVED.

## Independent recomputation (all re-run from scratch in this session)
**General graphs.** I ran `geng -q n` (all graphs) and `kv solve`.

| n | graphs (= A000088) | twin graphs | twin-free (= A004110) | labelling found and checked | not found |
|---|---|---|---|---|---|
| 1–7 | 1, 2, 4, 11, 34, 156, 1044 | 0, 1, 2, 6, 18, 78, 456 | 1, 1, 2, 5, 16, 78, 588 | all | 0 |
| 8 | 12346 | 4299 | 8047 | 8047 | 0 |
| 9 | 274668 | 68754 | 205914 | 205914 | 0 |
| 10 | 12005168 | 1990286 | 10014882 | 10014882 | 0 |

**Full exhaustive check for n <= 8.** For every graph on 1–8 vertices (13,598 graphs), I counted the valid labellings over all n! permutations.
- Every graph with twins has count 0. This confirms the easy direction and gives a sanity check of the checker.
- Every twin-free graph has count > 0.
- The minimum at n=8 is 1856, for GQyurg.
- My per-graph counts at n=8 are identical to `compute/n8/c8_counts.txt` on all 8047 graphs (diff is empty).

**Their certificates.**
- **n=10.** I rebuilt `dal` from `dal.c` and regenerated the n=10 certificates in /tmp with `run_n10.sh`'s exact commands, which took 13 s. I then checked ALL 12,005,168 lines with `kv cert`:
  - 10,014,882 certificates are valid (bijection, distinct sums, graph twin-free);
  - 1,990,286 "T" lines really do have twins;
  - 0 lines are bad.
  - The graph6 sequence in each part is identical to `geng -q 10 i/16`.
- **n=9.** The committed n9 parts (274,668 lines) all check out: 205,914 certificates OK, 68,754 T OK, 0 bad.
- **n=9 exact counts.** I sampled 300 of the n=9 exact COUNT values and recounted them with my n! counter. There were 0 mismatches.
- **Total.** More than 10.2M certificates were checked, far more than the requested 100k spot-checks.

**Trees.** I built `gentreeg` (`make gentreeg` in tools/nauty2_8_9; the tracked .o files were restored afterwards). I decoded the sparse6 output with my own decoder, and every decoded graph was checked to be connected with n-1 edges.
- **Generator cross-check, n <= 14.** I also ran an independent generator path, `geng -c n n-1:n-1`. Its tree counts and twin-free counts are identical to gentreeg's for every n = 1..14.
- **Results, n = 1..26.**
  - **Tree totals:** 1, 1, 1, 2, 3, 6, 11, 23, 47, 106, 235, 551, 1301, 3159, 7741, 19320, 48629, 123867, 317955, 823065, 2144505, 5623756, 14828074, 39299897, 104636890, 279793450. These equal A000055 for ALL n <= 26, which closes the gap the report left for 23..26.
  - **Twin-free trees:** 1, 1, 0, 1, 1, 2, 3, 6, 10, 21, 39, 82, 167, 360, 766, 1692, 3726, 8370, 18866, 43029, 98581, 227678, 528196, 1232541, 2888142, 6798293. These are identical to the report's list.
  - **Labellings:** every twin-free tree got a labelling, which was checked. At n=26, 6,710,354 were found by random search, 87,939 by local search, and 0 were not found.

## Issues found
1. **Trust in nauty (MINOR, standard).** Completeness rests on geng and gentreeg generating each isomorphism class exactly once. The same binaries were used by the claim and by me. Mitigations:
   - the totals match A000088 and A000055;
   - the twin-free totals match A004110 at n <= 10;
   - gentreeg was cross-checked against geng for n <= 14.
   I could not reach OEIS from this session (HTTP 403), so I checked the OEIS values from memory and from lit_check.md. I did not fetch them live.
2. **A002988 identification (MINOR, cosmetic).** I did not confirm that A002988 ("trimmed trees") is defined as twin-free trees. That does not matter for correctness, because the twin-free tree counts were computed independently by two codes and by two generators for n <= 14.
3. **Wording in report.md (MINOR).** The report says "Orders 1-7 follow from the literature; we did not rerun them". That gap is now closed: orders 1–8 were rerun exhaustively here. The A000055 comparison for n = 23..26, which the report did not make, is now done and agrees.
4. **Open item (MINOR, unchanged).** The n=10 hardness statistic (at least 98,100 valid labellings for the 382 hardest graphs) is still only from dal. I did not recount it. It plays no part in the claim, which needs only the certificates.

No error was found in the computational claim.

## Exact verified scope
- For every graph G with |V(G)| <= 10, connected or not: G is distance antimagic iff G is twin-free (no u != v with N(u) = N(v)).
  - For n <= 8 this is verified by exhaustive enumeration of all labellings.
  - For n = 9 and 10 it is verified by explicit labellings, checked by two independent codes.
- For every tree T with |V(T)| <= 26: T is distance antimagic iff no two leaves share a neighbour.
- Both are finite partial results toward KA Conj. 3.1 and Conj. 3.2. Neither is a proof of the conjecture.
- **Novelty.** Per lit_check.md, the refereed frontier is n <= 8 and the unrefereed frontier is n <= 9. A web search on 2026-12-02 found no order-10 verification.

## Verdict: CORRECT (as a PARTIAL computational result for the stated finite scope)
Confidence: high. The claim was recomputed end to end by independent code: every certificate for n <= 10 was checked, and the trees for n <= 26 were re-solved. The only residual trust is in nauty's generators, which is standard and backed by the count cross-checks.

Regeneration (about 2 min for graphs, about 10 min for trees, 16 cores):
```
gcc -O3 -march=native -o kv verify_indep/kv.c
for n in 1..10: geng -q n [i/16] | ./kv solve SEED          # stderr summary
geng -q 8 | ./kv count                                       # exhaustive n<=8
gentreeg -q n [i/16] | ./kv solve SEED                       # trees, sparse6 read directly
awk '{print $1,$2}' certs | ./kv cert                         # certificate check
```
