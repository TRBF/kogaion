# behague-hypercube-connected-1-factorization-r-d

**Slug:** `behague-hypercube-connected-1-factorization-r-d`  
**Source:** Baber, Behague, Calbet, Ellis, Erde, Gray, Ivan, Janzer, Johnson, Milićević, Talbot, Tan, Wickes, A collection of open problems in celebration of Imre Leader's 60th birthday, arXiv:2310.18163 (Oct 2023). https://arxiv.org/abs/2310.18163 (Question 2.1, Natalie Behague); originally N. Behague, Semi-perfect 1-factorizations of the hypercube, Discrete Math. 342 (2019) 1696-1702.  
**Source type:** arXiv workshop/problem collection (Leader 60th birthday), Question 2.1

## Exact statement (verbatim from source, as recorded by scout)

For each $d \in \mathbb{N}$ with $d \geq 3$, let $r=r(d)$ be the minimal positive integer such that there exists a 1-factorization $\mathcal{M}$ of $Q_d$ where the union of any $r$ distinct 1-factors is connected. What is the value of $r(d)$?

## Notability evidence
Posed by Behague (2019), repeated in the Leader-60 problem collection; follow-up papers by Hollom & Randall Shaw (arXiv:2508.15698, 2025) and Lambard (arXiv:2607.15609, 2026). Related to Kotzig's perfect 1-factorization conjecture.

## Known partial results (per scout)
Laufer's lemma gives r(d)>=3 for all d>=3. Behague: Q_{k+l} has a 1-factorization F with G[F] = K_{k,l} for all k,l except possibly k=l=3, giving r(d) <= ceil(d/2)+1 for d != 6. Hollom-Randall Shaw (2025): random construction with r(d) <= 45 log2 d for d >= 3000. Lambard (Jul 2026, computer certificate): Q_6 has a 1-factorization with G[F] = K_{3,3}, hence (my inference) r(6)=3. Also r(3)=3 trivially and r(4)=3 via K_{2,2} (my inference: any 3 of 4 factors contain a Hamiltonian pair).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open in general (Hollom-Randall Shaw 2025 state 3 <= r(d) <= 45 log2 d and say even improving the lower bound to a larger constant would be of great interest). Small cases: r(5) in {3,4} and r(7),r(8) in {3,...,5} by my reading of Behague's bound; I found no paper settling r(5) or r(7). As of Nov 2026.

## Tractability notes (per scout)
Excellent finite computational target: determine r(5) (Q_5 has 80 edges, 5 perfect matchings) by SAT/exhaustive search over 1-factorizations with every triple union connected; then attempt d=7,8 with symmetry-restricted (e.g. cyclic/linear-algebraic) constructions. The Q_6 case was just settled by a computer-found certificate, showing feasibility. Finding r(d)=3 constructions for all d would need a structural idea, but a pattern from small d is plausible. Disproving r(d)=3 for some small d (lower bound 4) would also be new.

## Scores (orchestrator, initial)
N = 2, T = 0.5
