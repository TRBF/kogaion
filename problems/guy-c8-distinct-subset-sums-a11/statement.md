# guy-c8-distinct-subset-sums-a11

**Slug:** `guy-c8-distinct-subset-sums-a11`  
**Source:** R. K. Guy, Unsolved Problems in Number Theory, 3rd ed., C8; OEIS A276661 https://oeis.org/A276661  
**Source type:** Guy UPINT C8 / OEIS A276661

## Exact statement (verbatim from source, as recorded by scout)

Least $k$ such that there is a set $S$ in $\{1, 2, \ldots, k\}$ with $n$ elements and the property that each of its subsets has a distinct sum. [Open target: determine $a(11)$; known $a(11) \le 594$.] Guy, UPINT C8: Erdős's distinct subset sums problem / is the Conway–Guy sequence optimal?

## Notability evidence
Erdős $500 problem (asymptotic version, erdosproblems #1); Conway–Guy sequence; Bohman 1996/1998; Lunnon 1988.

## Known partial results (per scout)
a(n) known exactly for n<=10 (…, 161, 309). a(11) <= 594 (Conway–Guy witness, Branicky Jan 2026); a(12)<=1157, a(13)<=2249 (Popov–Branicky 2026). Oct 2026 OEIS comment (Z. Sharp): bounds for n=14..20 below Conway–Guy values (suggesting Conway–Guy not optimal there).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
a(11) open as of OEIS Jan–Oct 2026.

## Tractability notes (per scout)
Determining a(11) is a finite search: prove no 11-element distinct-subset-sum set lies in [1,593] (or find one). Lunnon-style branch-and-bound with strong pruning (e.g. sum bounds, Dubroff–Fox–Xu variance bound, modular constraints) plus parallel compute — plausibly days–weeks of CPU. High tractability for a finite answer.

## Scores (orchestrator, initial)
N = 4, T = 0.3
