# great-circle-arrangement-3-colorability

**Slug:** `great-circle-arrangement-3-colorability`  
**Source:** Demaine, Mitchell, O'Rourke (eds.), The Open Problems Project, Problem 44. https://topp.openproblem.net/p44 ; Felsner, Hurtado, Noy, Streinu, 'Hamiltonicity and colorings of arrangement graphs' (SODA 2000 / DAM 2006).  
**Source type:** TOPP Problem 44; Open Problem Garden

## Exact statement (verbatim from source, as recorded by scout)

Is every zonohedron face $3$-colorable when viewed as a planar map?
An equivalent question, under a different guise, is the following:
is the arrangement graph of great circles on the sphere always
vertex $3$-colorable?
(The \emph{arrangement graph} has a vertex for each intersection point,
and an edge for each arc directly connecting two intersection points.)
Assume that no three circles meet at a point,
so that this arrangement graph is $4$-regular.

## Notability evidence
Posed by Stan Wagon (CCCG 2002) and Felsner–Hurtado–Noy–Streinu (2000); on Open Problem Garden; Chiu–Felsner–Scheucher–Schröder–Steiner–Vogtenhuber, 'Coloring circle arrangements: new 4-chromatic planar graphs' (Eur. J. Combin. 2024, arXiv 2205.08181).

## Known partial results (per scout)
Verified for all arrangements of up to 11 great circles (Aichholzer 2002). Chiu et al. (2022/2024): conjecture holds for triangle-saturated (pseudo)circle arrangements; constructed 4-chromatic arrangement graphs of other (non-great) circle classes; propose three strengthened conjectures based on exhaustive experiments. (An arXiv preprint math/0408363 claiming a proof is not accepted as resolving it; later literature still calls it a conjecture.)

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open per Chiu et al. 2024 (arXiv 2205.08181).

## Tractability notes (per scout)
Finite per number of circles; equivalent to 3-coloring vertices of 4-regular planar graphs from simple great-(pseudo)circle arrangements = arrangements of great pseudocircles ~ projective pseudoline arrangements (enumerated up to ~11-12 lines). Extend exhaustive check to 12-13 pseudolines (via Scheucher's enumeration) or search for a counterexample among pseudo-arrangements first, then realizability. A counterexample would likely be found by SAT on large structured arrangements.

## Scores (orchestrator, initial)
N = 3, T = 0.25
