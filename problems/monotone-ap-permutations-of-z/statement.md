# monotone-ap-permutations-of-Z

**Slug:** `monotone-ap-permutations-of-z`  
**Source:** T. F. Bloom, Erdős Problem #195, https://www.erdosproblems.com/195 (accessed 2026-11-27). Original sources: [ErGr79] Erdős, P. and Graham, R., Old and new problems and results in combinatorial number theory: van der Waerden's theorem and related topics . Enseign. Math. (1979), 325-344.; [ErGr80] Erdős, P. and Graham, R., Old and new problems and results in combinatorial number theory . Monographies de L'Enseignement Mathematique (1980).  
**Source type:** erdosproblems.com #195

## Exact statement (verbatim from source, as recorded by scout)

What is the largest $k$ such that in any permutation of $\mathbb{Z}$ there must exist a monotone $k$-term arithmetic progression $x_1<\cdots<x_k$?

## Notability evidence
Erdős–Graham problem [ErGr79]; part of a family (#194,#196) with recent activity; #196 resolved in 2026.

## Known partial results (per scout)
Geneson [Ge19]: k<=5; Adenwalla [Ad22]: k<=4. (The page states no lower bound; k>=3 for Z is believed known from Davis–Entringer–Graham–Simmons [DEGS77] — #196's page states their monotone-3-AP result for N; VERIFY for Z.) Related #196 (permutations of N, monotone 4-AP) was resolved negatively in 2026 with a formalised construction (page #196 edited 20 Oct 2026).

## Last known status (per scout, 2026-11-27T15:00:47+00:00)
Site status 'open'; DB last_update 2025-08-31. 0 comments, 0 proof claims. Answer believed to be 3 or 4 (pending the lower-bound check).

## Tractability notes (per scout)
Answer is binary (3 or 4). The recent #196 construction (permutation of N with no monotone 4-AP) is a natural template: adapting it to Z would show k=3. Constructions can be explored by computer (greedy/backtracking building finite approximations that extend). Looks among the most tractable here. Caveat: check whether #196's construction already implies #195 (if so, it may be effectively solved).

## Scores (orchestrator, initial)
N = 3, T = 0.2
