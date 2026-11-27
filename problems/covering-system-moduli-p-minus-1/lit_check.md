# Lit check: covering-system-moduli-p-minus-1 (Erdős Problem #273)

Checked 2026-11-27 by lit-checker.

```
VERDICT: OPEN (confidence med-high)
```

## Exact statement (pinned)

**Original source, verified by OCR of the scan of Erdős–Graham, *Old and new problems and results in combinatorial number theory* (1980), p. 24, §3 "Covering congruences".** The scan is at mathweb.ucsd.edu/~ronspubs/80_11_number_theory.pdf, PDF page 20.

> "A family of residue classes a_i (mod n_i) with **1 < n_1 < ... < n_k**, is called a system of covering congruences if every integer belongs to at least one of the residue classes ... Can one choose all the n_i to be of the form p − 1 for p prime and at least 5? If p = 3 is allowed then Selfridge has given such an example using the divisors of 360."

So:
- **The moduli are distinct.** This is built into the ErGr80 definition (strict inequalities). Without it the problem is trivial, for example 0, 1, 2, 3 mod 4.
- **p ≥ 5.** The modulus 2 = 3 − 1 is excluded. The allowed moduli are {4, 6, 10, 12, 16, 18, 22, 28, 30, 36, 40, 42, 46, 52, 58, 60, ...}.
- **Moduli are not required to be all such numbers.** Each modulus must be of the form p − 1, a finite family, each modulus used once. They do not have to be "exactly the set" of p − 1 values.
- **The system is finite.** ErGr80 states on the same page that a covering system is always assumed finite.
- erdosproblems.com/273 says: "Is there a covering system all of whose moduli are of the form p−1 for some primes p≥5?" Site status: **open**. The teorth/erdosproblems DB records status open with last_update 2025-08-31. The page was last edited 1 Oct 2025, and the history shows no change to the statement.
- The formalisation is google-deepmind/formal-conjectures `ErdosProblems/273.lean`. `erdos_273` is stated with `StrictCoveringSystem ℤ` (distinct moduli), `p.Prime ∧ 5 ≤ p`, and tagged `research open`. The variant `erdos_273.variants.three` (p ≥ 3) is tagged `solved` with "TODO find reference".
- Selfridge's p = 3 pool: the divisors of 360 that are p − 1 are {2, 4, 6, 10, 12, 18, 30, 36, 40, 60, 72, 180}, with reciprocal sum 23/18. The covering uses modulus 2 essentially. The forum reports exact search shows the {p − 1, p ≥ 5} pool admits no covering at lcm 360.

## Citations and partial results

### Direct partial results on #273 (all 2026, all computational or AI-assisted, none peer-reviewed)

1. **R. Zeraoulia, "A Computer-Assisted Lower Bound for Covering Systems with Prime-Minus-One Moduli", Zenodo doi:10.5281/zenodo.21613011, 2026-07-27.** It was written using OpenAI GPT-5.6 Thinking per the erdosproblems proof-claim entry. It proves **lcm L ≥ 393120** in three steps:
   - The reciprocal-sum sieve leaves 28 candidate L < 393120. The condition is that the sum of 1/m over divisors m ≥ 4 of L with m + 1 prime must be ≥ 1.
   - A "parity-capacity" argument using the forced moduli 4 and 6 kills 23 of them.
   - A CRT forced-residue certificate kills the remaining 5.

   This is the source of the "393120" bound in the scout notes. The claim was posted in the erdosproblems proof-claims thread for #273 and is labelled there as a partial result. It was independently re-implemented by veljjanoski (`zeraoulia_check.py/.log` in his repo).
2. **veljjanoski (erdosproblems forum, 24 and 28 Sep 2026; github.com/veljjanoski/erdos273; Claude-assisted):**
   - **Parity reduction.** All moduli are even, so a #273 covering is equivalent to two coverings with **disjoint** sets of half-moduli q = (p−1)/2 (2q + 1 prime). One of the two cannot use q = 2, so it is a distinct covering with all moduli q ≥ 3 such that 2q + 1 is prime. Note that q ∉ {4, 7, 10, 12, 13, ...}.
   - Exact DFS shows no covering with lcm ≤ 30240.
   - Later, two independent exact searches over all counting-test-surviving maximal L (213 values in [2e6, 4e6) and 420 in [4e6, 8e6)) give **no covering with lcm < 8·10^6**. This is the current best lcm lower bound and is forum-only.
   - Heuristic gauge: greedy plus local search leaves 10–14% uncovered for L from 55440 to 1.66e6.
   - Counting fact: the sum of 1/m over m | L with m + 1 prime is < 1 for every L < 55440.
3. **ideal_ombrer / github.com/idealombrer/erdos-273-covering-pm1 (forum 12 Jul 2026, AI-assisted, PAPER_273):**
   - **Theorem A.** Any such covering uses a modulus p − 1 with p > 877. The 149 moduli with p ≤ 877 cannot cover ℤ. The proof applies the BBMST distortion sieve (arXiv:1811.03547) to this pool, with an exact rational certificate.
   - **Theorem B.** Σ 1/(p−1) ≥ 1 + exp(−3.36·10^21). This follows from Filaseta–Kalogirou (arXiv:2407.15280), given that the 3-smooth members of the pool (Pierpont primes minus 1) have reciprocal sum about 0.706 < 11/12.
   - A Lean-checked parity reduction.
4. Other public AI- or SAT-driven attempts. All are negative, and none claims a construction or an impossibility proof:
   - **Sanexxxx777/erdos-computational-bounds:** LRAT-certified UNSAT showing no covering using only moduli p − 1 ≤ 57.
   - **jaredwilder/erdos273-covering-systems:** parity reduction plus SAT ladder.
   - **reescalder/erdos-273:** campaign "retired" 2026-09-02 after 13,437 exact UNSAT instances, no covering found.
   - **LevityLeads/erdos-solvers:** kissat farm.
   - **zaidwhy/erdos-swing:** found 14 moduli p − 1 that cover all even integers ("half a covering"), with the odd half open. Note that covering the evens with moduli of the form 2q is just a q-covering, which Selfridge-like pools give easily if q = 2 is allowed. The hard part is the complementary half avoiding q = 2.
   - **vibemathing** single-problem repo.

### General covering-system theory: nothing rules #273 out

- **Hough (Annals 2015, arXiv:1307.0874).** The minimum modulus of a distinct covering is ≤ 10^16. Not an obstruction, since the minimum modulus here is 4.
- **BBMST (arXiv:1811.03547, Ann. Math.? / "The Erdős covering problem: density of the uncovered set").** Distortion method, min modulus ≤ 616000, proof of Schinzel's conjecture (some modulus divides another). Not an obstruction: 4 | 12, 6 | 12, and so on. The density criterion needs Σ over moduli with weight about (log p)^{3+ε}/p to be small. Here the pool's reciprocal sum Σ 1/(p−1) diverges, so the criterion only bites on truncated pools, which is exactly ideal_ombrer's Theorem A at p ≤ 877.
- **BBMST "The structure and number of Erdős covering systems" (arXiv:1904.04806)** and **BBMST "Erdős covering systems" exposition (arXiv:2211.01417).** No result applies.
- **Hough–Nielsen, "Covering systems with restricted divisibility" (Duke 2019, arXiv:1703.02133).** Every distinct covering has a modulus divisible by 2 or 3. Here every modulus is even, so no obstruction.
- **BBMST, odd squarefree moduli; Erdős–Selfridge odd problem (#7).** Irrelevant, since all p − 1 are even.
- **Filaseta–Kalogirou (arXiv:2407.15280).** If m_0 > 4 then Σ1/m ≥ 1 + ε. Here m_0 = 4 is allowed, so it applies only in the refined 3-smooth form (Theorem B above), giving a budget condition, not an obstruction.
- **Filaseta–Kalogirou–Klein (arXiv:2610.34541, Nov 2026).** Prime min modulus q ≥ 11 implies sum ≥ 1 + 10^{-33}. No covering by distinct multiples of q. Not applicable.
- **Dai–Li–Li–Yi (arXiv:2611.15110, Nov 2026).** Min modulus ≤ 14000 for distinct coverings, odd-covering lcm divisible by 45. Not applicable; no mention of p − 1.
- **Krukenberg; Nielsen; Owens; Klein; Zhang–Zhang (arXiv:2607.19029); Zhang (arXiv:2611.01282); Harrington–Klein–Lowrance–Trifonov (arXiv:2605.18644).** Minimum-lcm results for fixed min modulus, for example L_min(4) = 360, L_min(7) = 10080. These are context for constructions, but none addresses p − 1 moduli.
- **Cummings–Filaseta–Trifonov (squarefree minimum modulus ≤ 118).** Not applicable.

## What remains open

The whole existence question remains open, in both directions:
- No construction is known.
- No theoretical obstruction is known. Every known structural theorem (Hough, BBMST, Hough–Nielsen, Filaseta–Kalogirou) is satisfied or inapplicable.
- The only negative results are finite: lcm ≥ 393120 (Zeraoulia, Zenodo) and lcm ≥ 8·10^6 (veljjanoski, forum only, two independent codes).
- There are also necessary conditions: a modulus with p > 877 (BBMST sieve) and Σ1/m ≥ 1 + exp(−3.36e21).

A positive answer is finitely checkable, by exhibiting an explicit covering. A negative answer would need a new obstruction, since the pool's reciprocal sum diverges and no density argument applies to the full pool.

## Best known bounds and partial results

- lcm L ≥ 8·10^6. This is computational, forum post by veljjanoski, 28 Sep 2026, not refereed, with two independent searches.
- lcm L ≥ 393120. This is computational, Zeraoulia, Zenodo 2026, not refereed, independently reproduced.
- Counting: L must satisfy Σ_{m | L, m ≥ 4, m+1 prime} 1/m ≥ 1, which forces L ≥ 55440.
- Any covering needs a modulus p − 1 with p > 877. This uses the BBMST sieve with an exact certificate, by ideal_ombrer, not refereed.
- Σ 1/(p−1) ≥ 1 + exp(−3.36·10^21), via Filaseta–Kalogirou.
- Equivalent reformulation: two distinct coverings with disjoint moduli sets drawn from {q : 2q + 1 prime}, one avoiding q = 2.
- p = 3 variant: Selfridge, divisors of 360. Solved.

## Queries run (2026-11-27)

The WebSearch tool was unavailable: the session's 200-search budget was exhausted. The following 4 queries were attempted but **not performed**:
- "covering system moduli "p-1" primes Erdős Selfridge 360"
- ""Erdős problem 273" covering system"
- ""covering system" moduli "shifted primes" OR "of the form p-1""
- "Filaseta Kalogirou arXiv 2407.15280 ..."

Substitute searches, run directly:
- erdosproblems.com: /273, /forum/thread/273, /forum/thread/273/proof-claims, /latex/273, /history/273.
- arXiv API (export.arxiv.org): HTTP 429, rate-limited, no results.
- arXiv web search (arxiv.org/search, all fields, newest first):
  - "covering system moduli prime"
  - "covering systems minimum modulus"
  - "covering system p-1"
- arXiv full text: downloaded and grepped 19 PDFs for "273", "p−1 for", "of the form p−1", "shifted prime", "Selfridge … 360".
- Semantic Scholar API, forward citations of: arXiv:1811.03547 (3 results), arXiv:2407.15280 (2 results), arXiv:1307.0874 (about 70 results). Citations of 2211.01417 and 1904.04806 returned HTTP 429, not obtained.
- zbMATH Open API:
  - ti:"covering system" py:2023-2026
  - "covering" "p-1" "Erdős"
- StackExchange API, MathOverflow:
  - "covering system p-1"
  - "covering system moduli primes"
  - "covering congruences p-1"
- StackExchange API, Math.SE: "covering system p-1".
- GitHub API repo search: "erdos 273" and "paper_273". Read the READMEs of 8 repos.
- Zenodo API: record 21613011.
- DuckDuckGo HTML: "covering system" moduli "p-1" Erdős Graham Selfridge. Returned no parseable results.
- Erdős–Graham 1980 scan (UCSD ronspubs): OCR of pp. 18–34 with tesseract.

## Sources checked

- https://www.erdosproblems.com/273: statement as above, status open, 4 comments, 1 proof claim.
- https://www.erdosproblems.com/forum/thread/273: veljjanoski (lcm ≥ 30240, then ≥ 4e6, then ≥ 8e6, parity reduction) and ideal_ombrer (Theorems A and B). Commenting is suspended.
- https://www.erdosproblems.com/forum/thread/273/proof-claims: Zeraoulia, partial result, lcm ≥ 393120, GPT-5.6-assisted.
- https://www.erdosproblems.com/history/273: one revision (2025-10-20), statement unchanged.
- formal-conjectures ErdosProblems/273.lean: StrictCoveringSystem, p ≥ 5, open. The p ≥ 3 variant is "solved" (TODO reference).
- teorth/erdosproblems problems.yaml: #273 open, last_update 2025-08-31.
- ErGr80 p. 24 (UCSD scan, OCR): exact original wording. Distinct moduli 1 < n_1 < … < n_k, "p − 1 for p prime and at least 5".
- zenodo.org/records/21613011: Zeraoulia paper metadata, lcm ≥ 393120, says the question remains open.
- github.com/veljjanoski/erdos273: code and logs, includes zeraoulia_check.
- github.com/idealombrer/erdos-273-covering-pm1: Theorems A and B, Lean parity reduction, "Open".
- github.com/Sanexxxx777/erdos-computational-bounds: LRAT UNSAT for moduli ≤ 57. Says "remain open".
- github.com/jaredwilder/erdos273-covering-systems: SAT ladder, says "remains open".
- github.com/reescalder/erdos-273: negative campaign, retired.
- github.com/zaidwhy/erdos-swing: half-covering only, says open.
- github.com/LevityLeads/erdos-solvers, vibemathing repo: no results claimed.
- arXiv:1307.0874 (Hough): min modulus bound. No obstruction.
- arXiv:1811.03547 (BBMST): distortion method, Schinzel's conjecture. No obstruction for the full pool.
- arXiv:1904.04806, 2211.01417 (BBMST): no mention.
- arXiv:1703.02133 (Hough–Nielsen): 2 or 3 divides some modulus. Satisfied trivially.
- arXiv:2407.15280 (Filaseta–Kalogirou): m_0 > 4 implies budget > 1. Applies only partially (m_0 = 4 is allowed).
- arXiv:2610.34541 (Filaseta–Kalogirou–Klein): no mention of p − 1.
- arXiv:2611.15110 (Dai–Li–Li–Yi): no mention.
- arXiv:2611.01282 and 2607.19029 (Zhang; Zhang–Zhang): min-lcm constructions, no mention.
- arXiv:2605.18644 (Harrington et al.): {2,3,5}-smooth lcm, no mention.
- arXiv:2610.35139 (Chen): Dedekind-domain density, no mention.
- arXiv:2506.11359: no covering with moduli in [n, 10n]. Not applicable, because the pool is unbounded.
- arXiv:2501.15170, 2504.09579: Erdős–Graham #204, different problem.
- arXiv:2606.05251, 2611.03290, 2601.03212, 2607.25628 (odd covering, #7, lcm > 10000), 2208.09720, 1905.07386: no mention of p − 1 moduli.
- MathOverflow and Math.SE: no thread on this problem found.
- zbMATH: nothing relevant.
- **Not accessed:** Google Scholar (no API, WebSearch budget exhausted); the general web via a search engine; Guy, *UPINT* F13 (it may restate the problem; not checked); Semantic Scholar citations of BBMST 2211.01417 and 1904.04806 (rate-limited).

## Notes

- The scout's "Zeraoulia lcm ≥ 393120" is accurate, but it is **already superseded** on the forum by lcm ≥ 8·10^6 (veljjanoski, Sep 2026). Any computational attack must work at L ≥ 8·10^6, for example highly composite L ≥ 8648640, and needs moduli p − 1 with p > 877.
- At least 7 AI-assisted public campaigns (Jul–Nov 2026) attacked this constructively with SAT, ILP, local search and DFS, and **all failed to find a covering**. ideal_ombrer: "a covering has to live at large moduli with forced overlaps, which is where all our searches died." This is significant negative evidence on tractability: the low-hanging computational fruit has been picked.
- The useful structural reformulation is the parity split. One needs a distinct covering using only moduli q ≥ 3 with 2q + 1 prime (a "Sophie-Germain-index" covering, without 4, 7, 10, 12, 13, 16, 17, 19, 22, 24, 25, ...), plus a disjoint second covering. Even the first object alone does not appear to be known in the literature.
- The proof-claim and forum results are not peer-reviewed. Treat the lcm bounds as reproducible computations, not theorems.
- No theorem rules out existence. The problem is wide open in both directions. Erdős's phrasing ("Can one choose…") does not indicate an expected answer, and the community guess (ideal_ombrer) is "probably yes".
