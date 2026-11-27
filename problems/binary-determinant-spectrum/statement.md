# binary-determinant-spectrum

**Slug:** `binary-determinant-spectrum`  
**Source:** Gerhard Paseman, answer 358430 to MathOverflow Q358385 'List of long open, elementary problems which are computational in nature', 2020-04-24, score 9. https://mathoverflow.net/a/358430 ; W. Orrick & B. Solomon, spectrum page (http://www.indiana.edu/~maxdet/spectrum.html, archived); Brent–Orrick–Osborn–Zimmermann, 'Maximal determinants and saturated D-optimal designs of orders 19 and 37' (arXiv 1112.4160).  
**Source type:** MO answer (big-list); Orrick–Solomon determinant spectrum

## Exact statement (verbatim from source, as recorded by scout)

Fix n, look at the set of n by n binary (I like 0-1 matrices, others prefer 1,-1, but they are morally equivalent) matrices, and compute their determinants over the integers. What is the set of values thus obtained? This is open for n=11, 13, and larger. (Unfortunately, Will Orrick's website at Indiana.edu is down at present, so you have to find an archived copy. The index n shifts by one sometimes, so it may be reported as 12, and 14 or larger.)

## Notability evidence
Classical (Craigen 1990 'The range of the determinant function on the set of n×n (0,1)-matrices'); OEIS A003432 / A013588-type sequences; Hadamard maximal determinant literature.

## Known partial results (per scout)
Full spectrum known for ±1 matrices up to order 11 (0-1 up to order 10), Orrick 2005; conjectured spectra for ±1 orders 12 and 14–17 (Orrick–Solomon). Maximal determinant known for 0-1 order 11 and more. Fibonacci-matrix constructions hit all determinants in (-2F(n-1),2F(n-1)) (Paseman).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open for 0-1 order 11 (±1 order 12) and beyond, as of the 2020 MO answer; no later resolution found.

## Tractability notes (per scout)
Achievability is easy (random/local search finds matrices with given determinants); the hard part is proving certain values (gaps near the max) are NOT attained, which needs exhaustive search with strong pruning (Gram-matrix / max-det style bounds as in Orrick's order-11 work). Finite and decidable; a focused computation for 0-1 order 11 seems feasible with modern hardware.

## Scores (orchestrator, initial)
N = 2, T = 0.35
