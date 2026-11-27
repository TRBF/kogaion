# lattice-sensitivity-zd-colorings

**Slug:** `lattice-sensitivity-zd-colorings`  
**Source:** Scott Aaronson, 'The "sensitivity" of 2-colorings of the d-dimensional integer lattice', MathOverflow Q31482, 2010-07-12, score 55. https://mathoverflow.net/q/31482 ; Aaronson et al., 'Variations on the Sensitivity Conjecture' (ToC Graduate Surveys, arXiv 1011.0354); M. Boppana, 'Lattice variant of the sensitivity conjecture' (arXiv 1207.1824).  
**Source type:** MO question 31482 (Aaronson)

## Exact statement (verbatim from source, as recorded by scout)

Consider the $d$-dimensional integer lattice, $Z^d$.  Call two points in $Z^d$ "neighbors" if their Euclidean distance is 1 (i.e., if they differ by 1 on exactly one coordinate).

Let $C$ be a two-coloring of $Z^d$, which makes each point either red or blue.  We'll assume $C$ has the following "nontriviality" property: the origin is colored red, but on each of the $d$ axes through the origin, there's a point on that axis that's colored blue.

Let the "sensitivity" of a point $x$ with respect to $C$, or $s_x(C)$, be the number of $x$'s neighbors that are colored differently from $x$.  Then let $s(C) = \max_{x \in Z^d} s_x(C)$.

QUESTION: Can you give me any decent lower bound on $s(C)$ in terms of $d$?  For example, that $s(C) \ge k \sqrt{d}$ for some constant $k > 0$?

## Notability evidence
Posed by Aaronson as a stronger variant of the sensitivity conjecture; Hatami–Kulkarni–Pankratov survey; Boppana paper; MO score 55.

## Known partial results (per scout)
Upper construction s(C)=O(sqrt d) (from Rubinstein's function); Pálvölgyi: with d blue axis-parallel affine subspaces, sensitivity s possible up to d=2s^2-s. Boppana (2012) proved partial results (e.g., for restricted colorings). Huang (2019) proved the Boolean sensitivity conjecture, but the lattice variant (which would imply it) is not implied by Huang's theorem.

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open as stated (no polynomial lower bound s(C) >= d^{Ω(1)} known) — status after Huang not explicitly confirmed in a recent source; flag for verification.

## Tractability notes (per scout)
Huang's spectral signing method on hypercube might extend to Z^d (or finite grids [m]^d with Gray-code structure); small d/m computational search (SAT) for colorings with low sensitivity gives data. A clean proof via Huang-type signed adjacency matrices on grid graphs is plausible-ish.

## Scores (orchestrator, initial)
N = 3, T = 0.2
