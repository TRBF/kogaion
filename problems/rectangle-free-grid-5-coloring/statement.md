# rectangle-free-grid-5-coloring

**Slug:** `rectangle-free-grid-5-coloring`  
**Source:** 'Grid k-coloring without monochromatic rectangles', cstheory.SE Q791, 2010-08-31, score 38. https://cstheory.stackexchange.com/q/791 ; S. Fenner, W. Gasarch, C. Glover, S. Purewal, 'Rectangle Free Coloring of Grids', arXiv:1005.3750 (v2 2012), Sec. 9.  
**Source type:** TCS SE question 791 (open-problem tag)

## Exact statement (verbatim from source, as recorded by scout)

Consider a $k$-coloring of the $n$-by-$m$ grid graph. A monochromatic rectangle exists whenever four cells with the same color are arranged as the corners of some rectangle. [...]

[Original question: 4-colorability of the 17x17 grid — since solved.] Update: The obstruction set (i.e. the NxM "barrier" between colorable and uncolorable grid sizes) for all monochromatic-rectangle-free 4-colorings is now known.

Anyone feel up to trying 5-colorings? ;)

[Formal version, Fenner–Gasarch–Glover–Purewal, Open Question 5:] Find OBS5 and beyond! (OBS_c is the set of all grids G_{n,m} such that G_{n,m} is not c-colorable but all grids properly contained in G_{n,m} are c-colorable.)

## Notability evidence
Gasarch's $289 bounty for 17x17 (solved by Steinbach–Posthoff 2012, widely publicized); OBS_4 determined; OBS_5 stated open.

## Known partial results (per scout)
OBS_2, OBS_3, OBS_4 known (17x17 4-colorable: Steinbach–Posthoff 2012). For 5 colors, 25x30 is 5-colorable while e.g. 26x26 status was open (per Gasarch et al.).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
OBS_5 open as of arXiv v2 (2012) and later Gasarch writings; no complete determination found.

## Tractability notes (per scout)
Pure finite SAT/CSP instances; non-colorability proved via maximum rectangle-free set sizes (Zarankiewicz numbers z(n,m;2,2)) when counting suffices, otherwise SAT with symmetry breaking (as Steinbach–Posthoff did for 17x17 c=4). Individual open grid sizes (e.g. 26x26, 22x30-type boundary cases) are concrete targets; full OBS_5 may be large but each case is decidable.

## Scores (orchestrator, initial)
N = 3, T = 0.3
