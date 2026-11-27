# Literature check: Behague's r(d) for 1-factorizations of Q_d

Date: 2026-11-27. Checker: lit-checker agent.

```
VERDICT: PARTIALLY SOLVED. The general question (exact value / growth of r(d)) is OPEN, confidence medium-high.
The small cases are NOT a real open target: r(3)=r(4)=3 are immediate, r(6)=3 follows at once from
Lambard 2026, and r(5)=r(7)=r(8)=r(9)=r(10)=3 come from computer witnesses found in seconds during this
check. As far as I found, none of the new cases (d=5,7,8,9,10) has been published.
```

## Exact definition (original source)

N. C. Behague, *Semi-perfect 1-factorizations of the hypercube*, Discrete Math. 342(6) (2019) 1696-1702, arXiv:1811.06389, **Question 5** (Section 4):

> For each d, let r = r(d) be minimal subject to there existing a 1-factorization M of Q_d where the union of any r distinct 1-factors is connected. What is the value of r(d)?

The Leader-60 collection (arXiv:2310.18163, Question 2.1, contributed by Behague) restates it word for word, adding only "d >= 3". Hollom and Randall Shaw (arXiv:2508.15698, Question 1.1) also copy it word for word. **None of the variants mentioned in the brief appear.** The quantity is:

- min over 1-factorizations M of Q_d of [min r such that every r-subset of M has a connected union (a connected spanning r-regular subgraph)].

It is NOT "over all 1-factorizations", and it does NOT require any pair to be a Hamilton cycle. The property is monotone in r, and r(d) <= d holds trivially. Hollom and Randall Shaw also define r(M) for a single factorization (their Conjecture 3.1 on the uniform random M). That is a separate quantity.

The cycles & colourings collections **arXiv:2411.10046 (32nd C&C) and arXiv:2511.02892 (33rd C&C) do not contain this problem**. I grepped both full texts for "Behague", "hypercube" and "r(d)" and got no hits. The brief's mention of them is a misattribution. The correct sources are the Leader-60 collection and Behague's 2019 paper.

## Known values / bounds

| d | r(d) | Source |
|---|------|--------|
| all d>=3 | r(d) >= 3 | Laufer 1980 (Ars Combin. 9) via Behague Thm 1: the Hamiltonian-pair graph G[M] is bipartite, so it is not K_d, so r != 2 |
| all d != 6 | r(d) <= ceil(d/2)+1 | Behague 2019 Thm 2 (G[M] = K_{floor(d/2),ceil(d/2)}; any ceil(d/2)+1 factors contain a cross pair, which is a Hamilton cycle) |
| d >= 3000 | r(d) <= 45 log2 d | Hollom and Randall Shaw, arXiv:2508.15698 (Aug 2025), Thm 1.2. Random perturbation of the directional matchings. They state "3 <= r(d) <= 45 log2 d" and "any improvement of the lower bound, even to a larger constant, would be of great interest" |
| 3 | 3 | trivial (lower bound 3 = d) |
| 4 | 3 | Behague K_{2,2} (any 3 of 4 factors include a cross pair). Immediate corollary, not stated explicitly in the papers |
| 6 | 3 | Lambard, arXiv:2607.15609 (Jul 2026): Q_6 has a 1-factorization with G[F] = K_{3,3}, so any 3 factors include a cross (Hamiltonian) pair. **Lambard never mentions r(d) or Question 5.** r(6)=3 is an immediate corollary that nobody has stated (my inference, checked below) |
| 5 | 3 | **Not in the literature.** The published bound is only r(5) <= 4 (K_{2,3}). Found here by computer in under a second (see below) |
| 7, 8, 9, 10 | 3 | **Not in the literature** (published: r(7) <= 5, r(8) <= 5, r(9) <= 6, r(10) <= 6). Found here by computer (see below) |
| 11 <= d < 3000 | 3 <= r(d) <= ceil(d/2)+1 | published. Not computed here |

### What Lambard (arXiv:2607.15609) proves, exactly
- Theorem 1: Q_6 has a 1-factorization F with G[F] isomorphic to K_{3,3} (a "3-semi-perfect" 1-factorization, with exactly the 9 cross pairs Hamiltonian). Corollary 2: for all positive k and l, Q_{k+l} has F with G[F] = K_{k,l}. This answers **Behague's Question 1** (the missing K_{3,3} case of her Theorem 2).
- The proof is an explicit finite certificate (Appendix A tables, Zenodo, and GitHub GLambard/q6-semi-perfect-factorization). It was found by SAT search plus Kempe-swap beam search, with AI assistance declared.
- What it leaves open: everything else. It does not discuss r(d), Questions 2-5 of Behague, or other d.
- **Independent verification (this check):** I cloned the repo. The SHA-256 of candidate.json is 3d3a476a...bf8db, which matches the paper. With my own script I confirmed: a valid 1-factorization of Q_6; Hamiltonian pairs = exactly {0,1,2} x {3,4,5}; non-cross pairs have 4, 4, 4, 2, 4, 4 components; **all 20 triples have connected unions**. So r(6)=3 is confirmed.

### Computation done during this check (new, unpublished as far as I found)
I started from the directional 1-factorization and ran simulated annealing with random Kempe swaps (each swap preserves the 1-factorization). The objective was the total number of extra components over all triples. A witness turned up after 11 iterations (d=5), 43 (d=7), 78 (d=8), 155 (d=9) and 280 (d=10). Each witness was checked with a separate script (BFS over each triple, plus a check that it is a valid 1-factorization): **every triple union is connected for d = 5, 6, 7, 8, 9, 10.** The d=5 witness has no Hamiltonian pair at all (each pair union has 3 or 4 cycles). So r(d)=3 does not need large G[M].
Files: `compute/litcheck_r3_witnesses/` (q5.txt ... q10.txt as edge->colour dicts, search script qd.py, verifier verify.py). Hence **r(d)=3 for 3 <= d <= 10.**

WHAT REMAINS OPEN:
- Whether r(d)=3 for all d. Equivalently, whether r(d) is bounded. Behague (2019) and the Leader-60 collection guess "it could be even as small as 3"; Hollom and Randall Shaw say "entirely plausible that there is in fact a constant upper bound."
- Any upper bound below O(log d), and any lower bound above 3 for some d.
- Hollom and Randall Shaw's Conjecture 3.1: r(M) = (1+o(1)) log2 d for a uniformly random M.
- Behague's Questions 2-4 (pairwise unions with long cycles / at most 2 cycles / maximin longest cycle) are separate open questions.

BEST KNOWN BOUNDS/PARTIAL RESULTS (published): 3 <= r(d) <= min(ceil(d/2)+1, 45 log2 d [d>=3000]). Exact values: r(3)=3 and r(4)=3 (implicit), r(6)=3 (implicit corollary of Lambard 2026). Plus, from this check (unpublished): r(5)=r(7)=...=r(10)=3.

## QUERIES RUN (all 2026-11-27)
WebSearch budget was exhausted at the start of this check (the session cap of 200 had been used), so no Google/web search engine was available. I used direct APIs instead:
1. arXiv API id_list: 2607.15609, 2508.15698, 2310.18163, with full PDFs downloaded and read (pdftotext).
2. arXiv PDFs: 2411.10046, 2511.02892, grepped for Behague / hypercube / r(d). No hits.
3. arXiv PDF 1811.06389 (Behague, original). I read the Intro, Thm 1 and Section 4 Open Questions.
4. Semantic Scholar API: citations of arXiv:2310.18163 returned 4 citing papers (2026 hypercube geodesics with few colour changes; 2026 extensible no-three-in-line; 2025 Connecting hypercube 1-factors; 2024 partially shattering permutations). Citations of 2508.15698 returned an empty list. Other Semantic Scholar queries (2607.15609 citations, title search, Behague-paper citations) returned **HTTP 429 and could not be accessed**.
5. OpenAlex search "Semi-perfect 1-factorizations of the hypercube": Behague W2900556060 (doi 10.1016/j.disc.2019.01.035).
6. OpenAlex cites:W2900556060 (forward citations of Behague 2019): Leader-60 collection; arXiv:2601.11418 (quantum walk matching decomposition, irrelevant, cites Behague only for hypercube factorization); Hollom and Randall Shaw 2025; Lambard 2026. That is the complete list.
7. OpenAlex cites:W4416051410 (forward citations of Hollom and Randall Shaw): none.
8. OpenAlex cites:W7169776766 (forward citations of Lambard): none.
9. OpenAlex search "hypercube 1-factorization", from 2024: only Lambard, the Lambard Zenodo record, and Hollom and Randall Shaw are relevant.
10. arXiv API keyword searches (abs:semi-perfect, abs:hypercube AND factorization, etc.) returned **HTTP 429 and could not be accessed**.
11. arXiv web search (via WebFetch) for "hypercube 1-factorization" (124 results, top 50 newest scanned), "semi-perfect" (top 40 newest), and "hypercube 1-factorisation". The only relevant results were 2607.15609 and 2508.15698.
12. arXiv author page for Behague (arxiv.org/a/behague_n_1, 25 papers): no follow-up on r(d).
13. Crossref bibliographic query "hypercube 1-factorization connected" from 2023: nothing relevant.
14. zbMATH Open API structured search returned an error/empty response and **could not be accessed**.
15. MathOverflow search: **fetch blocked**.
16. Google Scholar: **not accessed** (no search engine available).
17. GitHub GLambard/q6-semi-perfect-factorization: cloned, certificate re-verified.

## SOURCES CHECKED
- arXiv:1811.06389 / Discrete Math 342 (2019) 1696-1702 (Behague): original definition (Question 5); r>2; r <= ceil(d/2)+1 for d != 6; Question 1 (K_{3,3} in Q_6); Questions 2-4 on pairwise unions. Section 4 notes that computer search in d=4,5 shows many factorizations.
- arXiv:2310.18163 (Leader-60, Question 2.1): word-for-word restatement, with Laufer's lemma proof. Also guesses r could be 3.
- arXiv:2508.15698 (Hollom and Randall Shaw 2025): r(d) <= 45 log2 d for d >= 3000; Conjecture 3.1 on random M; explicitly calls the lower-bound question open. Minor slip: they say Behague proved k-semi-perfect factorizations exist "for each k<d", which omits the (3,3) exception.
- arXiv:2607.15609 (Lambard, Jul 2026): K_{3,3} in Q_6 by certificate. Does not mention r(d). Verified independently here.
- arXiv:2411.10046, arXiv:2511.02892 (C&C open problem collections): do not contain this problem.
- arXiv:2601.11418: cites Behague. Irrelevant (quantum circuits).
- OpenAlex record 10.5281/zenodo.19854803 "Q6 K33 factorization certificate and verification files" (2026): a Lambard artefact. The DOI differs from the one in the paper (21392425/21404470); this is not material.

## NOTES
- The scout's "r(5) in {3,4}; r(7), r(8) in {3,...,5}" was correct for the published state. **But these small cases are trivial by computer.** Random Kempe-swap annealing finds r=3 witnesses for d <= 10 within a few hundred steps. So "determine r(5)" is not a meaningful research target. It is a 1-second computation, and publishing it alone would add little. Novelty value N for small cases is near zero.
- The real open content is asymptotic: **is r(d)=3 (or O(1)) for all d?** The ease of finding witnesses for d <= 10 (even with no Hamiltonian pairs) is evidence that r(d)=3 for all d, and that some explicit or inductive construction may exist. An example would be a product/doubling construction Q_d to Q_{d+1} or Q_{2d} that preserves "every triple connected", seeded by the d <= 10 witnesses. This is where effort should go. A lower bound > 3 for any d looks very unlikely given these experiments.
- A natural inductive idea to test: Q_{d+1} = Q_d x K_2. Lift a 3-connected factorization of Q_d and absorb the new direction via Kempe swaps; look for a uniform rule. Hollom and Randall Shaw's method needs d >= 3000 and inherently gives about log d, so a constant bound needs a new idea (they say so explicitly).
- A search for d=11,12 was started but stopped before it finished (not attempted to completion). The search code is unoptimised (it recomputes all triples each step); d=11 and 12 are likely also easy with incremental scoring.
