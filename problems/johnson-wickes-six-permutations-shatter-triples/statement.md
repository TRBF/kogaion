# johnson-wickes-six-permutations-shatter-triples

**Slug:** `johnson-wickes-six-permutations-shatter-triples`  
**Source:** Cameron (ed.), Problems from BCC30 (30th British Combinatorial Conference problem session, QMUL, 4 July 2024), arXiv:2409.07216 (Sep 2024). https://arxiv.org/abs/2409.07216 (Problem 30.14, J. Robert Johnson and Belinda Wickes); Johnson-Wickes, Shattering k-sets with permutations, Order (2023), arXiv:2112.01946. Also Leader-60 collection §14.  
**Source type:** BCC30 problem session (arXiv), Problem 30.14

## Exact statement (verbatim from source, as recorded by scout)

A family $\mathcal{P}$ of permutations from $S_n$ {\em shatters} a $k$-set $X \subset [n]$ if the elements of $X$ appear in each of the $k!$ possible orders in permutations from $\mathcal{P}$. [...] What is the largest number of triples from $[n]$ which can be shattered by a family of $6$ permutations? [Writing $f(n)$ for this quantity, $\frac{f(n)}{\binom{n}{3}}$ is decreasing in $n$ and $\frac{17}{42}\leq\lim_{n\to\infty}\frac{f(n)}{\binom{n}{3}}\leq\frac{47}{60}$.]

## Notability evidence
Posed in two problem collections (2023, 2024); extremal problem on permutations (scrambling families, Spencer/Radhakrishnan).

## Known partial results (per scout)
f(5)=8 (case analysis). Bounds 17/42 <= lim <= 47/60 (Johnson-Wickes paper states 11/14 in one version).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open as of Sep 2024; no follow-up found Nov 2026.

## Tractability notes (per scout)
Values f(6), f(7), f(8) computable by SAT/ILP (6 permutations of [n], maximize shattered triples); improving the upper bound on the limit is a flag-algebra-style problem (averaging over n-subsets), which is computationally natural: compute f(n0) exactly for n0 ~ 8-9 to get lim <= f(n0)/C(n0,3). Determining the exact limit is harder; T reflects partial progress likelihood.

## Scores (orchestrator, initial)
N = 2, T = 0.3
