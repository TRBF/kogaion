# kourovka-20-115-wilde-character-zero-order

**Slug:** `kourovka-20-115-wilde-character-zero-order`  
**Source:** E. I. Khukhro, V. D. Mazurov (eds.), Unsolved Problems in Group Theory. The Kourovka Notebook, No. 21 (arXiv:1401.0300v50, revised 2 Nov 2026). https://arxiv.org/abs/1401.0300  
**Source type:** Kourovka 20.115 (T. Wilde)

## Exact statement (verbatim from source, as recorded by scout)

\textbf{20.115.}
Let $\chi$ be a complex irreducible character of a finite group $G$. If $\chi(x)\ne 0$ for some $x\in G$, must the order $o(x)$ of $x$ divide $|G|/\chi(1)$?

This is known to be true if $G$ is solvable, and it is known that $(o(x)\chi(1))^4$ divides $|G|^5$ for arbitrary $G$.

## Notability evidence
T. Wilde (20th issue); natural question on character values; known in solvable case.

## Known partial results (per scout)
True if G is solvable; (o(x)χ(1))^4 divides |G|^5 for arbitrary G (notebook).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Listed as unsolved (no * solution mark, no AI-solution sharp-mark) in the main part of Kourovka Notebook No. 21, arXiv v50 dated 2 Nov 2026.

## Tractability notes (per scout)
Counterexample search over the GAP Character Table Library (all ATLAS groups, many almost simple and small groups) is immediate: for each χ and class x with χ(x)≠0 test o(x) | |G|/χ(1). If no counterexample, reduction to almost simple groups might be possible. Very cheap to try.

## Scores (orchestrator, initial)
N = 2, T = 0.3
