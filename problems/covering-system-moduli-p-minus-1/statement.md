# covering-system-moduli-p-minus-1

**Slug:** `covering-system-moduli-p-minus-1`  
**Source:** T. F. Bloom, Erdős Problem #273, https://www.erdosproblems.com/273 (accessed 2026-11-27). Original sources: [ErGr80,p.24] Erdős, P. and Graham, R., Old and new problems and results in combinatorial number theory . Monographies de L'Enseignement Mathematique (1980).  
**Source type:** erdosproblems.com #273

## Exact statement (verbatim from source, as recorded by scout)

Is there a covering system all of whose moduli are of the form $p-1$ for some primes $p\geq 5$?

## Notability evidence
Erdős–Graham problem [ErGr80,p.24]; Selfridge's example with p=3 allowed.

## Known partial results (per scout)
Selfridge: example with divisors of 360 if p=3 allowed. Forum: no such covering with lcm<=30240 by exact search; Zeraoulia (July 2026, proof claim): lcm>=393120.

## Last known status (per scout, 2026-11-27T15:00:47+00:00)
Site status 'open'; DB last_update 2025-08-31; page edited 1 Oct 2025. 4 comments, 1 partial proof claim (lcm bound).

## Tractability notes (per scout)
Purely constructive: find a distinct covering system with moduli in {p-1: p>=5 prime}. Moduli pool for lcm L like 720720 or 1441440 has large reciprocal sum; ILP/SAT/greedy+local search for coverings at larger lcm is a classic computational task. Existence is plausible by analogy with other covering problems (Hough-type obstructions concern min modulus, not this). Good computational candidate.

## Scores (orchestrator, initial)
N = 3, T = 0.15
