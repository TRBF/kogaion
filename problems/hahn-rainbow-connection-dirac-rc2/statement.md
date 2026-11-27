# hahn-rainbow-connection-dirac-rc2

**Slug:** `hahn-rainbow-connection-dirac-rc2`  
**Source:** Onderko (ed.), Open problems of the 32nd Workshop on Cycles and Colourings (Poprad, Sept 2024), arXiv:2411.10046 (Nov 2024). https://arxiv.org/abs/2411.10046 (Problem 4.1, Geňa Hahn); see also J. Gimbel, A conjecture on rainbow connectivity, ITI series 2024 no. 687.  
**Source type:** arXiv workshop open problem session (Cycles and Colourings 2024), Problem 4.1

## Exact statement (verbatim from source, as recorded by scout)

Does there exist a constant $c \geq 0$ such that if $G$ is a non-complete graph of order $n$ with $\delta(G) \geq \frac{n}{2}+c$, then $\mathrm{rc}(G) = 2$? In particular, does $\delta(G) \geq \frac{n}{2}$ imply that $\mathrm{rc}(G) = 2$?

## Notability evidence
Rainbow connection (Chartrand et al.) is a well-studied parameter; question recorded by Hahn/Gimbel; Barát-Boyadzhiyska-Freschi (arXiv:2609.11437, Sep 2026) address it directly.

## Known partial results (per scout)
Gimbel: delta >= n/2 + log2(n) - 1 implies rc=2 (Kemnitz-Schiermeyer type earlier bounds delta >= n/2 + log n). delta >= n/2 - 1 does not suffice (diameter 3 examples). Barát-Boyadzhiyska-Freschi (2026): affirmative for graphs close to K_{n/2,n/2} or 2K_{n/2}, and for a broader class slightly above n/2; asymptotic version (all but o(n^2) pairs) for delta >= (n-1)/2.

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open as of Sep 2026 (arXiv:2609.11437 proposes related open problems).

## Tractability notes (per scout)
Small-case exhaustive search is natural: enumerate graphs with delta >= n/2 up to n ~ 11-12 (geng -d) and decide rc(G)=2 by SAT (2-edge-colouring so every non-adjacent pair has a red-blue 2-path). A counterexample would answer the 'in particular' question negatively. Proof of the constant-c version likely needs the stability approach of the 2026 paper.

## Scores (orchestrator, initial)
N = 2, T = 0.3
