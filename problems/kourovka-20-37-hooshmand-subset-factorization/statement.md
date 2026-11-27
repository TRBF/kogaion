# kourovka-20-37-hooshmand-subset-factorization

**Slug:** `kourovka-20-37-hooshmand-subset-factorization`  
**Source:** E. I. Khukhro, V. D. Mazurov (eds.), Unsolved Problems in Group Theory. The Kourovka Notebook, No. 21 (arXiv:1401.0300v50, revised 2 Nov 2026). https://arxiv.org/abs/1401.0300  
**Source type:** Kourovka 20.37 (M. H. Hooshmand)

## Exact statement (verbatim from source, as recorded by scout)

\textbf{20.37.}
Is it true that for every finite group $G$ and every factorization $|G|=ab$ there exist subsets $A,B\subseteq G$ with $|A|=a$ and $|B|=b$ such that $G=AB$? Cf. 19.35 in Archive.

{\it Comment of 2025}:
any minimal counterexample $G$ must be a simple group without prime-index subgroups (R.\,R.\,Bildanov, V.\,A.\,Goryachenko, A.\,V.\,Vasil'ev, {\it Siberian Electron. Math. Rep.}, \textbf{17} (2020), 683--689;
\ M.\,H.\,Hooshmand, h{Commun. Algebra}, \textbf{49}, no.\,7 (2021), 2927--2933).

## Notability evidence
M. H. Hooshmand (20th issue); follows Archive 19.35; several papers (Bildanov-Goryachenko-Vasil'ev 2020, Hooshmand 2021).

## Known partial results (per scout)
Notebook comment of 2025: any minimal counterexample must be a simple group without prime-index subgroups (Bildanov, Goryachenko, Vasil'ev, Sib. Electron. Math. Rep. 17 (2020); Hooshmand, Commun. Algebra 49 (2021)).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Listed as unsolved (no * solution mark, no AI-solution sharp-mark) in the main part of Kourovka Notebook No. 21, arXiv v50 dated 2 Nov 2026.

## Tractability notes (per scout)
Checkable for small simple groups: for each factorization |G|=ab, search for A,B (e.g. A a union of cosets / subgroup chains, B transversal-like) via SAT/ILP or exact cover. A5 (order 60), PSL(2,7), A6, PSL(2,8) ... have many factorizations; subgroup-based constructions (A a subgroup of order a, B a transversal) handle a whenever a subgroup of that order exists, so the hard cases are a with no subgroup of order a. Computer search for small simple groups plausible; general proof needs CFSG-level case analysis.

## Scores (orchestrator, initial)
N = 3, T = 0.2
