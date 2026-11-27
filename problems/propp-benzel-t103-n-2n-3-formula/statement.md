# propp-benzel-T103-n-2n-3-formula

**Slug:** `propp-benzel-t103-n-2n-3-formula`  
**Source:** J. Propp, Trimer covers in the triangular grid: twenty mostly open problems (OPAC 2022), arXiv:2206.06472. https://arxiv.org/abs/2206.06472 ; status page https://faculty.uml.edu/jpropp/benzels.html (Problem 6).  
**Source type:** arXiv open-problems paper (OPAC 2022 talk), Problem 6

## Exact statement (verbatim from source, as recorded by scout)

{\bf Problem 6:} Is is true that $T_{103}(n,2n-3) = (3n+3)(3n-7)!/(n-5)!(2n-1)!$ for $n \geq 5$? (The formula also works for $n=3$ and $n=4$ if one treats $1/(-1)!$ and $1/(-2)!$ as 0.) Equality has been verified for $5 \leq n \leq 16$. [Definitions from the paper: for $0 \leq i,j \leq 1$ and $0 \leq k \leq 3$ we define $T_{ijk}(a,b)$ as the number of ways to tile the $(a,b)$-benzel if the set of allowed prototiles contains the right stone iff $i=1$, contains the left stone iff $j=1$, and contains $k$ of the bones. The $(a,b)$-benzel consists of those cells whose centers $(i,j,k)$ (barycentric, $i+j+k=1$) satisfy $-(a\!-\!1) \leq j\!-\!i,k\!-\!j,i\!-\!k \leq b\!-\!1$.]

## Notability evidence
Propp's problem list; 9 of the 20 problems solved in papers by Defant-Li-Propp-Young (2023), Defant-Foster-Li-Propp-Young (arXiv:2403.07663), Byun-Ciucu-Lee (2024); Propp maintains a status page.

## Known partial results (per scout)
Verified for 5<=n<=16 (Propp). Sibling problems 2,3,5,8-13 solved by abacus bijection, generalized compression, and Kuo-condensation/hexagon-with-holes methods. A 2026 Zenodo preprint ('Advances on Propp's benzel problems', zenodo 20367030) gives only a lower bound T_103(n,2n-3) >= 2*3^(n-5) via a 'shell recursion'.

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Listed OPEN on Propp's benzel status page (as of June 2025); no proof found as of Nov 2026.

## Tractability notes (per scout)
Concrete closed-form enumeration conjecture with data to n=16; transfer-matrix computation can extend data, and the generalized-compression technique (which proved Problems 5,12,13 for nearby prototile sets/diagonals) is a natural route. Kuo condensation / guessing a holonomic recurrence and proving it are also plausible. Good fit for computation + proof.

## Scores (orchestrator, initial)
N = 2, T = 0.35
