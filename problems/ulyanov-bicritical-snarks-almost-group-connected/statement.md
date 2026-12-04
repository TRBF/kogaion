# ulyanov-bicritical-snarks-almost-group-connected

**Slug:** `ulyanov-bicritical-snarks-almost-group-connected`  
**Source:** Onderko (ed.), Open problems of the 33rd Workshop on Cycles and Colourings, arXiv:2511.02892, Problem 7.1 (N. Ulyanov)  
**Source type:** user-supplied via /attack  
**Recorded:** 2026-12-01

## Exact statement (verbatim from source)

**Verbatim (arXiv:2511.02892, Problem 7.1, N. Ulyanov; elisions marked [...]):**

[...] by exhaustive search it's possible to show that for the Petersen graph all boundaries are admissible except for $\partial f = 0$, both for $\mathbb{Z}_2^2$ and $\mathbb{Z}_4$ groups. We will call such graphs *almost*-$A$-*connected* graphs. [...] Every bicritical snark is almost-$\mathbb{Z}_2^2$-connected and almost-$\mathbb{Z}_4$-connected.

Definitions (from the source): a snark is *bicritical* if the removal of any two distinct vertices produces a 3-edge-colourable graph; $G$ is $A$-connected if for every $b\colon V \to A$ with $\sum_{x\in V} b(x) = 0$ there is $f\colon E \to A\setminus\{0\}$ with $b = \partial f$.

**User's phrasing (2026-12-01):** every bicritical snark is almost-Z2^2-connected and almost-Z4-connected (all boundaries b with sum 0 are admissible for nowhere-zero A-valued f, except b = 0). Verified by the poser for Petersen and both Blanuša snarks.

## Interpretation
- $\partial f(v) = \sum$ of $f$ over edges at $v$ with a fixed orientation (out minus in); for $\mathbb{Z}_2^2$ orientation is irrelevant. Admissibility does not depend on the chosen orientation (negate f on reversed edges).
- Almost-$A$-connected: every zero-sum $b \neq 0$ is $\partial f$ for some nowhere-zero $f$, while $b = 0$ is not (a snark has no nowhere-zero $\mathbb{Z}_2^2$- or $\mathbb{Z}_4$-flow, so $b=0$ always fails).
- Conjecture: every bicritical snark has this property for both groups. A single bicritical snark with a non-admissible nonzero zero-sum boundary disproves it. Need to confirm with the source whether "snark" includes girth ≥ 5 / cyclically 4-edge-connected conditions.

## Interpretation
(orchestrator: record any reading of ambiguous quantifiers or definitions here, explicitly)

## Notability evidence
(to be filled by lit-checker)

## Known partial results
(none recorded yet; lit-checker fills this in)

## Last known status
Unknown at intake; see lit_check.md.

## Tractability notes
(orchestrator fills in after lit-check)

## Scores (orchestrator, initial)
N = 2, T = 0.35
