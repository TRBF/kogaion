# Verification report V1 (fidelity under §6.1; independent computation under §6.3)

Verifier: V1, adversarial. I did not read attempts/ or the compute/ code. I read compute/data_hog graph lists as input. I read compute/results/snarks_{20,22}.jsonl only after my own runs had finished, to compare final numbers.
Scratch, with all of my code and outputs: `problems/ulyanov-bicritical-snarks-almost-group-connected/verification/V1/`.

## Statement fidelity: MATCHES (two minor wording issues)

I compared claims.md §0 word by word with the verbatim source text in lit_check.md §1 (arXiv:2511.02892v1, Problem 7.1).

- **Snark.** The source says "cubic non-3-edge-colourable cyclically 4-edge-connected graphs with girth at least 5". claims.md §0 says the same.
- **Bicritical.** The source says "the removal of any two distinct vertices produces a 3-edge-colourable graph". claims.md §0 says the same. "Critical" also matches (adjacent pairs).
- **Boundary.** The source defines ∂f(x) as the sum over edges leaving x minus the sum over edges entering x. claims.md §0 matches. The orientation-independence remark is correct: negate f on reversed edges.
- **Admissible.** The source: a zero-sum b with b = ∂f for some f: E → A − {0}. claims.md matches.
- **Almost-A-connected.**
  - The source: "all boundaries are admissible except for ∂f = 0".
  - claims.md §0, line 39: "every zero-sum b ≠ 0 is admissible". This drops the clause that b = 0 is *not* admissible.
  - **MINOR.** For class-2 graphs, b = 0 is never admissible (L0.5), so nothing changes for snarks. Corollary 1.5 also proves the b = 0 part. Still, the definition should say "b = 0 is the only non-admissible zero-sum boundary", to match lit_check's reading that the exception is exact.
- **Z4 and Z2^2 encodings.** These are standard. I re-derived the claim "1 + 2 = 3 in both groups".
- **Status labelling.**
  - Problem 7.1 is stated verbatim and labelled **OPEN**. Nothing claims to solve it.
  - Theorem 1 is conditional, and the condition is stated: "provided the external lists are complete" for n = 24–32.
  - Item 7 correctly lists what is open.
  - Corollary 2.2 (the converse) is correctly separated from 7.1. It is also correctly marked KNOWN-in-substance (Máčajová–Škoviera, Thm 4).
- **Theorem 1 headline wording (MINOR).**
  - Theorem 1 says "Problem 7.1 holds for every bicritical snark on at most 32 vertices, provided the external lists are complete".
  - For n = 30 and 32, the data are HoG's `4_vertex_critical_snarks` lists. For n ≤ 28, the analogous data (the complete snark lists) were re-filtered.
  - claims §1.4 says this. The headline sentence should repeat "for n = 30, 32 only the HoG bicritical lists were used" so that a reader of the headline sees the extra trust assumption.
- **No statement drift found.**

## Item-by-item verdicts

### Fidelity (§6.1): CORRECT, with the two minor wording issues above. Confidence: high.

### Snark and bicritical counts, n ≤ 28 (Theorem 1 property layer and §1.4): CORRECT. Confidence: high.

My own code is `V1/v1props.py`. Its methods:
- girth: by BFS;
- cyclic 4-edge-connectivity: every edge set of size ≤ 3 that disconnects G is enumerated (each pair of edges plus each bridge of the remainder), with a cycle test on each side;
- colourability: SAT (glucose4) with vertex-presence selectors;
- bicriticality: all C(n,2) pairs, via assumptions.

I ran it on every graph of `data_hog/Generated_graphs.{10..28}.05.sn.cyc4.g6`:

| n | graphs | snarks (my check) | bicritical (mine) | equal to HoG `4_vertex_critical_snarks.n` (byte-identical g6 set) |
|---|---|---|---|---|
| 10 | 1 | 1 | 1 | yes |
| 18 | 2 | 2 | 2 | yes |
| 20 | 6 | 6 | 1 | yes |
| 22 | 20 | 20 | 2 | yes |
| 24 | 38 | 38 | 0 | yes (empty) |
| 26 | 280 | 280 | 111 | yes |
| 28 | 2900 | 2900 | 33 | yes |

- This matches 1/2/6/20/38/280/2900 and 1/2/1/2/0/111/33.
- The non-bicritical counts 5 + 18 + 38 + 169 + 2867 in Theorem 1(b) match as well.
- For n = 30 and 32, I did not re-check the HoG lists or their completeness (NOT CHECKED).

### Item 1, almost-Z2^2 and almost-Z4 connectivity: CORRECT for everything I could compute. Confidence: high.

I used two independent methods of my own.

**(M1) Direct exact automaton over boundary words** (`V1/v1dfa.py`, `v1dfa2.py`, `v1dfa3.py`). It does not use (★), Bad(G), or any lemma from claims.md.
- The automaton is a subset construction in a fixed vertex order. The state after a prefix b(v1..vk) is the set of nowhere-zero assignments on the frontier edges that extend to a realisation of the prefix.
- States are taken modulo Aut(A), and dead words are counted exactly. The output is the exact number of non-admissible zero-sum b.
- Validation against brute force over all 3^|E| maps f:
  - K4, K33, the prism, the cube, the Petersen graph, 3 random 10-vertex cubic graphs, and one random 12-vertex cubic graph;
  - all 20 isomorphism classes of connected cubic graphs on 10 vertices that random sampling produced, including two graphs with a bridge, where 65,536 boundaries are non-admissible.
  - All of these agree exactly.
- Results:
  - Petersen: 1 (Z2^2), 1 (Z4). Both Blanuša snarks: 1 and 1. So only b = 0 fails, and all three graphs are almost-connected in both groups.
  - n = 20, the 5 non-bicritical snarks: 16, 16, 16, 28, 28 in both groups. All of them fail, as Corollary 2.2 predicts.
  - n = 22, 17 of the 18 non-bicritical snarks (all except list index 6, which has frontier width 7): the counts are 256, 448, 640, 784, or 1360/976. All fail.
  - `U?`W@e?GKCGA?_?@G???O??g?@W?E??@cg??CG?G` gives **1360 (Z2^2) vs 976 (Z4)**. This independently confirms the Remark in Item 4.
  - All 22 of these per-graph counts equal the lab's `n_nonadmissible`, in both groups.
- **Limitation.** M1 blows up on the bicritical snarks with n = 20 and 22. Their best vertex order has frontier width 8, and the state count grew ×4 per step (700k states at step 10), so I stopped it. So **M1 does not cover the bicritical n = 20, 22, 26 graphs**.

**(M2) Bad(G) by explicit witnesses, plus criterion (★) (L0.8/Cor 1.5)** (`V1/v1cover.py`, `v1cegar.py`). This is my own implementation.
- Every connected spanning H equals a spanning tree Tr plus some subset X of the cotree. For random Kruskal and random-DFS spanning trees, I mark odd(Tr) xor odd(X) for all X in a 2^n bitmap.
- Each nonempty even T still unmarked is decided exactly by an incremental SAT/CEGAR model:
  - write M = E∖H, with deg_M = 1 off T and deg_M ∈ {0,2} on T;
  - connectivity of H is enforced by lazily added cut clauses;
  - every returned H is re-checked with networkx.
- Results:
  - Every nonempty even T is witnessed good, so **Bad(G) = {∅}**, for Petersen, both Blanuša snarks, the bicritical n = 20 snark, both bicritical n = 22 snarks, and **all 111 bicritical n = 26 snarks**.
  - For the non-bicritical n = 20 and n = 22 snarks, the size of Bad(G) agrees with the lab on 6/6 and 20/20 graphs.
  - n = 28: Bad(G) = {∅} witnessed for **all 33** bicritical snarks of `4_vertex_critical_snarks.28`, with no failing T.
    - 2026-12-01: indices 0–2 (`V1/cover_28.jsonl`).
    - 2026-12-02, at the orchestrator's request: indices 3–32 (`V1/cover_28a.jsonl`, `V1/cover_28b.jsonl`). Each run used 400k trees plus the SAT/CEGAR search per leftover T. Every graph has `complete_witnessed = true` and `bad_nonempty = 0`.
    - Comparison (`V1/cmp28.py`): my 33 graphs are exactly the lab's bicritical set in `compute/results/snarks_28.jsonl`, which also equals the HoG list. The lab records |Bad| = 1 (only ∅), n_nonadmissible = 1 and almost_connected = true in both groups for 33/33, so it agrees with V1 on every graph.
- I checked the proof of L0.8 (★) line by line and found no error. Key points:
  - the Z4 block-sum computation Σ_K ∂f_H ≡ 2|K| (mod 4);
  - the T = ∅ step of Cor 1.5, where σ swaps (1,0) and (0,1) and L0.10 is used.
- I also validated (★) and the Bad-reduction empirically with my own code (`V1/v1star.py`: Bad(G) from M2; all H in H0 + cycle space; per-partition affine conditions):
  - The counts it predicts equal the M1 automaton counts on the n = 20 snarks with 16 and 28 non-admissible boundaries.
  - For the bicritical n = 20 snark and both bicritical n = 22 snarks it gives 1 and 1, i.e. only b = 0 (Z2^2 / Z4).
  - The (★) count for the 1360/976 graph did not finish (stopped after about 50 CPU-min). That count was confirmed by M1 instead.
- Hence, for the bicritical snarks with n = 10, 18, 20, 22, 26, and all 33 with n = 28, Theorem 1(a) is reproduced: almost-Z2^2- and almost-Z4-connected. This rests on (★), which is proved and which I verified.

### Item 6 certificates: CORRECT. Confidence: high.

My own enumeration (`V1/v1certs.py`) uses a one-hot CNF with per-vertex forbidden tuples, CaDiCaL, and blocking clauses.

- **Certificate A.**
  - Properties: cubic, girth 5, edge-connectivity 3, not cyclically 4-edge-connected, class 2.
  - The vertices 2 and 15 are adjacent; G−2−15 is colourable, while G−2−6 and G−15−6 are not.
  - There are exactly 648 realisations of c(1_2+1_15). The union of comp_x(H_d) misses exactly {6, 18}.
  - The distances from 6 and from 18 to {2,15} are 4.
  - All 6 Z2^2 boundaries on {2,15,6} are UNSAT, and so are all 6 Z4 arrangements of {1,1,2} and {3,3,2}. G+w has no nowhere-zero Z2^2-flow.
- **Certificate B.**
  - Properties: a snark (cyclically 4-edge-connected, girth 5).
  - G−0−1 is not colourable and G−0−2 is colourable.
  - There are 1728 realisations, and the missing z are exactly {1, 11}.
  - Both 3-supports, {0,2,1} and {0,2,11}, are non-admissible in Z2^2 and in Z4.
- **Certificate C.**
  - Properties: a snark, bicritical (all 325 pairs checked).
  - There are 96 realisations of 1·(1_3+1_9). All 96 separate 10 from 18 in H_1.
  - 1·1_{3,9,10,18} is admissible (172 realisations), and none of those has 10 and 18 in the same component of H_1 (the E2 equivalence holds).
- I did not re-verify the "computed extent" counts in 6.1 and 6.3 (145/133 pairs; 4 graphs and 91 four-sets): NOT CHECKED.

### Item 2, Theorem 2.1 and Corollary 2.2 (read as part of the fidelity check): no error found.
- I checked the orientation and sign bookkeeping in (iii)⇒(i) and (i)⇒(ii) for Z4, and the use of L0.7.
- This is also consistent with M1: every non-bicritical snark I tested has more than one non-admissible b.

## Issues found
1. **claims.md §0, line 39 (MINOR).** The definition of almost-A-connected omits "and b = 0 is not admissible", while the source's "except ∂f = 0" reads as exact. This is harmless for class-2 graphs.
2. **Theorem 1, headline sentence (MINOR).** "Problem 7.1 holds for every bicritical snark on at most 32 vertices". For n = 30 and 32 this rests on HoG's *bicritical* lists, not on a re-filtered complete snark list. §1.4 discloses this; the headline should too.
3. **Scope of my independent check (not an error in the claims).** My lemma-free method (M1) covers only Petersen, the Blanuša snarks and the non-bicritical graphs. For the bicritical n ≥ 20 graphs, my confirmation goes through (★)/Cor 1.5, which I checked by hand and validated computationally on non-trivial cases. I did not check n = 30, 32 or the n = 34 sample. (The n = 28 bicritical graphs were completed on 2026-12-02.)

## Verdict: CORRECT (for the scope I checked). Problem 7.1 remains OPEN, as claims.md says.
## Confidence: high
- Two independent methods agree with each other and with the lab on every number I compared: 22 per-graph non-admissible counts in both groups (n = 20, 22), all Bad(G) sizes, and all certificates.
- The residual risk is in the parts I did not check: completeness of the HoG lists for n = 24–32, n = 30/32/34, and the 6.1/6.3 extent tallies.
