# avoidability-index-6-pattern

**Slug:** `avoidability-index-6-pattern`  
**Source:** Mark Sapir, 'Avoidable words', MathOverflow Q93997, 2012-04-14, score 21. https://mathoverflow.net/q/93997 ; also 'Ten Conferences WORDS: Open Problems and Conjectures' (arXiv 1705.04055).  
**Source type:** MO question 93997; WORDS open problems list

## Exact statement (verbatim from source, as recorded by scout)

Let $u(x_1,...,x_n)$ be a word, $k\in \mathbb{N}$. We say that $u$ is $k$-avoidable if there exists an infinite word in $k$ letters $\{a_1,...,a_k\}$ which does not contain values of $u$ (i.e. words of the form $u(v_1,...,v_n)$, $v_i\in \{a_1,...,a_k\}^+$ as a subword. [...]

Is there an example of a $6$-avoidable but not $5$-avoidable word?

## Notability evidence
Classical problem in combinatorics on words (Bean–Ehrenfeucht–McNulty, Zimin); listed in the WORDS open-problems survey; Clark's 5-avoidable-not-4-avoidable pattern (IJAC 2006) is the record.

## Known partial results (per scout)
x^3 index 2; x^2 index 3; Baker–McNulty–Taylor abwbcxcayba index 4; R. Clark (2006) abubawacxbcycdazdcd index 5. Upper bounds on avoidability of k-variable avoidable patterns: 9k+20 (Baker–McNulty–Taylor), 3⌊k/2⌋+3 (Mel'nichuk).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open; largest known avoidability index is 5 (per WORDS open problems, 2017, and later literature).

## Tractability notes (per scout)
Constructive: search candidate patterns (Zimin-type, many variables), prove 6-avoidability via an explicit morphic word checked by computer (Cassaigne/Ochem-style methods), and prove non-5-avoidability by exhaustive backtracking showing no long 5-ary word avoids it (finite tree search). Both halves are computationally verifiable; search space large but structured.

## Scores (orchestrator, initial)
N = 3, T = 0.2
