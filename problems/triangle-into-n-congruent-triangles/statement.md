# triangle-into-n-congruent-triangles

**Slug:** `triangle-into-n-congruent-triangles`  
**Source:** T. F. Bloom, Erdős Problem #634, https://www.erdosproblems.com/634 (accessed 2026-11-27). Original sources: [So09c] Soifer, Alexander, Is there anything beyond the solution? . (2009), 47-50.  
**Source type:** erdosproblems.com #634

## Exact statement (verbatim from source, as recorded by scout)

Find all $n$ such that there is at least one triangle which can be cut into $n$ congruent triangles.

## Notability evidence
Erdős $25 problem reported by Soifer; Beeson's computational work; Snover–Waiveris–Williams classification of similar case.

## Known partial results (per scout)
All squares, and 2n^2,3n^2,6n^2,n^2+m^2 work (Soifer [So09c]). Beeson: 7 and 11 do not work. Zhang [Zh25]: n^2ab works for n>=3ceil((a^2+b^2+ab-a-b)/(ab)). Similar-triangle version classified (n^2,n^2+m^2,3n^2) [SWW91].

## Last known status (per scout, 2026-11-27T15:00:47+00:00)
Site status 'open', DB last_update 2025-08-31; page edited 30 Dec 2025. 0 comments, 2 proof claims (unaccepted). Not known whether 19 works.

## Tractability notes (per scout)
Beeson's methods for 7 and 11 are computer-assisted tiling case analyses; deciding N=19 (and other primes 4n+3) is a finite-ish combinatorial geometry search (tile shapes determined by angle constraints). A clean computational attack on the smallest open case N=19 looks plausible. Full classification of all N is harder.

## Scores (orchestrator, initial)
N = 3, T = 0.1
