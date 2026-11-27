# barat-non-nested-matching-ordered-ramsey

**Slug:** `barat-non-nested-matching-ordered-ramsey`  
**Source:** Onderko (ed.), Open problems of the 33rd Workshop on Cycles and Colourings (Nový Smokovec, Aug-Sep 2025), arXiv:2511.02892 (Nov 2025). https://arxiv.org/abs/2511.02892 (Problem 1.1, János Barát); Barát, Gyárfás, Tóth, J. Graph Theory 105 (2024) 523-541.  
**Source type:** arXiv workshop open problem session (Cycles and Colourings 2025), Problem 1.1

## Exact statement (verbatim from source, as recorded by scout)

Let us {\bf order} the vertices of a complete graph $K_m$ and identify the vertices with the set $\{1,2,\dots,m\}$. Two independent edges $ij$ and $st$ are {\bf nested}, if $i<s<t<j$ or $s<i<j<t$. [...] Determine the smallest $m$ such that in every $2$-coloring of the edges of the ordered complete graph $K_m$, there is a monochromatic non-nested matching of size $n$. [The answer is trivially between $3n-1$ and $4n-2$. We conjectured that the lower bound is optimal.]

## Notability evidence
Ordered Ramsey problem by Barát-Gyárfás-Tóth (JGT 2024); follow-up Barát-Freschi-Tóth arXiv:2512.15461.

## Known partial results (per scout)
3n-1 <= m(n) <= 4n-2 trivially; Kovács, Zólomy et al. improved upper bound by a small constant (unpublished 4n-6) and checked n up to 5 or 6. Conditional on a Turán-type conjecture: m > (2+sqrt3)n suffices. Barát-Freschi-Tóth (Dec 2025): Turán number for non-nested k-matching between (k-1)n and (k-1)n + C(k-1,2).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open (conjecture m(n)=3n-1), as of Dec 2025.

## Tractability notes (per scout)
SAT for n=7,8 (m=3n-1=20,23 vertices, 2-colouring of ~200-250 edges with non-nested matching constraints) is feasible and would extend evidence; a proof of 3n-1 likely needs induction exploiting ordered structure; closing the Turán error term in Barát-Freschi-Tóth gives (2+sqrt3)n.

## Scores (orchestrator, initial)
N = 2, T = 0.25
