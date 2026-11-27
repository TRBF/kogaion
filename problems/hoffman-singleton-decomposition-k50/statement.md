# hoffman-singleton-decomposition-K50

**Slug:** `hoffman-singleton-decomposition-k50`  
**Source:** Douglas B. West, Open problems page 'Hoffman-Singleton Decomposition of K_50', http://dwest.web.illinois.edu/openp/hoffsing.html ; quoted in MathOverflow Q450268 'Brute force open problems in graph theory', answer 450325 (2023-07-07, score 12). https://mathoverflow.net/a/450325  
**Source type:** West's graph theory open problems; MO answer

## Exact statement (verbatim from source, as recorded by scout)

Question: Does $K_{50}$ decompose into seven copies of the Hoffman-Singleton graph?
[...] Definitions: The Hoffman-Singleton graph [HS] is a $7$-regular graph with girth $5$ on $50$ vertices. It is the only such graph with the fewest vertices, which makes it the unique $(7,5)$-cage. [...] The graph consists of ten $5$-cycles $P_0,\dotsc,P_4$ and $Q_0,\dotsc,Q_4$, each with vertices modulo $5$, and vertex $i$ of $P_j$ adjacent to vertex $i+jk \mod 5$ of $Q_k$.

## Notability evidence
On Doug West's curated open-problem list; discussed by Cameron–Cioabă ('A graph partition problem', Amer. Math. Monthly 2015, arXiv 1408.0371); analogue of Petersen-graph decomposition of K_10 (impossible).

## Known partial results (per scout)
Šiagiová and Meszka found 5 edge-disjoint copies of HS in K_50 (voltage graphs). Analogous question for Petersen graph and K_10 answered negatively by eigenvalue argument; the eigenvalue argument does not apply directly here (Cameron–Cioabă).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open per West's page and Cameron–Cioabă (2014/2015); no resolution found as of Nov 2026.

## Tractability notes (per scout)
Finite and highly structured: 7 edge-disjoint copies of a fixed 50-vertex graph with 175 edges each, exactly covering 1225 edges. Approaches: exact cover / SAT with large symmetry breaking (|Aut(HS)|=252000), search over copies invariant under a common subgroup (e.g. Z_5 or Z_7 action), or a spectral/eigenspace non-existence proof (all copies would be strongly regular with eigenvalues 7,2,-3; an interlacing/eigenspace argument like for Petersen may work with more care). Good candidate.

## Scores (orchestrator, initial)
N = 3, T = 0.3
