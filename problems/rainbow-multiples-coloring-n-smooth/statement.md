# rainbow-multiples-coloring-n-smooth

**Slug:** `rainbow-multiples-coloring-n-smooth`  
**Source:** Dömötör Pálvölgyi, MathOverflow Q26358, 2010-05-29, score 47. https://mathoverflow.net/q/26358 ; A. E. Caicedo, T. A. C. Chartier, P. P. Pach, 'Coloring the n-smooth numbers with n colors', Electron. J. Combin. 28(1) (2021) P1.34, arXiv:1902.00446.  
**Source type:** MO question 26358

## Exact statement (verbatim from source, as recorded by scout)

Can we color Z^+ with n colors such that a, 2a, ..., na all have different colors for all a?

For example for n=2 coloring odd numbers red, numbers of the form 4k+2 blue and so on works.

This problem was posed in the KoMaL for n+1 prime, by Peter Pach Pal. I verified it for all n<30, I think with a computerprogram one can easily verify it for much bigger numbers by trying certain periodic colorings.

## Notability evidence
Posed by P. P. Pach (KöMaL 2010); MO score 47 with contributions from Gowers, Ewan Delanoy et al.; dedicated EJC paper (Caicedo–Chartier–Pach 2021) states it remains open; MSc thesis (Chartier).

## Known partial results (per scout)
Positive for n with n+1 prime, or 2n+1 prime, or n=p^2-p, or when there is k with q=nk+1 prime and 1^k,...,n^k distinct mod q (Caicedo–Chartier–Pach). All n-satisfactory colorings identified for n<=5, all multiplicative ones for n<=8. Equivalent to tiling Z^{pi(n)} by translates of a fixed lower-set polyomino (exponent vectors of 1..n). The MO answer 26415 sketching a Chebotarev argument for all n is flawed per later discussion (the needed prime need not exist).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open per EJC 2021 paper (arXiv 1902.00446); no later resolution found (Nov 2026).

## Tractability notes (per scout)
Each n is a finite-ish question when restricted to periodic/multiplicative colorings (group structure on {1..n} extending partial multiplication): searchable by SAT/CSP. Concrete target: find the smallest n not covered by known criteria and settle it (or find n with no multiplicative coloring and attempt a non-existence proof via tiling obstructions). Full theorem needs new idea (tiling Z^d by a polyomino).

## Scores (orchestrator, initial)
N = 3, T = 0.3
