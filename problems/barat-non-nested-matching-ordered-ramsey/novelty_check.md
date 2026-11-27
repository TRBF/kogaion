# Novelty re-check (Section 6.2): Barát non-nested matching ordered Ramsey
Date: 2026-11-27. Checker: literature subagent.

## Claims under test
(C1) Exact values R(4)=11, R(5)=14, R(6)=17, R(7)=20 (DRAT-certified) and R(8) >= 23.
(C2) Extremal colouring family on [3n-2]: A=[1,n-1], B=[n,2n-1], C=[2n,3n-2]; red = inside A + A-B (+ edge (1,3n-2)); rest blue.

## VERDICTS
- C1, exact values R(4..7): NEW as public/published results (confidence medium-high).
  No source states any exact value for n>=4. The only trace is CC25 (arXiv:2511.02892, Problem 1.1): a group
  including B. Kovacs and K. Zolomy "also checked the small cases up to n = 5 or 6". That is unpublished, has no
  certificate or details, and is not repeated in BFT (which cites the same group [12] only for the
  unpublished upper bound 4k-6). So R(4), R(5) and maybe R(6) were very likely already checked privately.
  Write it as "first public, certified verification for n=4..6; n=7 goes beyond every claim so far".
  Do not call R(4), R(5) "new values" without that caveat.
- C1, R(8) >= 23: KNOWN/TRIVIAL. It is the general lower bound 3n-1 (Cockayne-Lorimer colouring, BGT Sec. 2.2).
  It adds nothing new.
- C2, the A/B/C colouring: PARTLY NEW, and the novelty framing in compute/report.md has to be corrected.
  * BGT's lower bound (arXiv:2210.10135 v1 and v2, Sec. 2.2, text after Conj. 2.5) is exactly the
    Cockayne-Lorimer type: "a 2-coloring of K_{3n-2} is obtained from a red K_{2n-1} and n-1 further vertices
    incident to blue edges". The vertex placement is not specified. So BGT does not contain the A/B/C form.
    BFT, CC25, the Renyi board and de Castro give no Ramsey lower-bound colourings at all.
  * However, the A/B/C colouring is a single-colour-class perturbation of Cockayne-Lorimer. I checked it by brute force
    (/tmp/nc/t.py, n=2..5). If you make ALL A-C edges red, the colouring is exactly Cockayne-Lorimer with colours
    swapped: red = all edges meeting A (|A|=n-1, a vertex cover), blue = K_{2n-1} on B u C. It works for every
    colouring of the (n-1)^2 A-C edges: all-red, all-blue, and 200 random trials each for n=2..5 had no
    monochromatic NN M_n. So the right statement is: "CL with the cover set placed as the initial segment
    [1,n-1] and the cover/clique crossing edges A-C (which all nest over B) coloured arbitrarily". This gives
    >= 2^{(n-1)^2} extremal colourings, and their union contains CL. The specific solver output (A-C blue except (1,3n-2))
    is literally not CL, but it is NOT a "genuinely different family". The edge (1,3n-2) is just the WLOG unit
    from the SAT encoding. No source I found states this free-edge family. BFT's Lemma 3.3 proof only notes that edges
    of length >= m-k+1 lie in no NN k-matching (only C(k,2) edges), which is much weaker. So the family is NEW
    only as a minor observation. It is not a structurally new construction.

## QUERIES RUN (all 2026-11-27)
1. curl arXiv PDFs: 2210.10135 v1, v2 (v3 does not exist), 2512.15461 v1 and v2, 2511.02892, 2609.14484, 2604.16188,
   2611.08375, 2607.06817; Renyi Emlektabla2025_1.pdf. Each was converted with pdftotext and grepped for
   non-nested|nonnested|3n-1|3k-1|4k-6|computer|SAT|checked|verified|Kovacs|Zolomy|lower bound|construct|extremal.
2. arXiv API (version metadata) id_list=2210.10135,2512.15461,2511.02892: returned no output (likely rate-limited).
   The versions were instead determined by downloading.
3. arXiv API search, sorted by date: all:nonnested; all:"non-nested" (and earlier attempts with "non-nested matching"
   and "ordered complete graph" AND monochromatic, which returned empty because of the rate limit).
4. Semantic Scholar API: forward citations of 2210.10135, 2512.15461, 2511.02892, 2609.14484.
   A follow-up S2 title search returned HTTP 429.
5. zbMATH Open API: "non-nested matching"; "nonnested matchings".
6. Google Scholar: "non-nested matching" monochromatic. Fetched with curl and parsed. Results were consistent with zbMATH.
7. OEIS: seq 5,8,11,14,17,20 + ramsey (no results); "nested matching ramsey" (only Fibonacci/Catalan).
8. WebSearch: "non-nested matching" Ramsey ordered complete graph exact values SAT
9. WebSearch: Kovacs Zolomy Kodmon Frankl Szabo non-nested matching 4k-6 ordered Ramsey
10. WebSearch: monochromatic non-nested matching twisted drawing 2-coloring 3n-1 conjecture 2026
11. WebSearch: github "non-nested" matching ordered Ramsey SAT solver Barat conjecture
12. WebSearch: "Minimum blockers for nonnested perfect matchings"
13. WebSearch: Cockayne Lorimer ordered "non-nested" matching extremal coloring 3n-2 vertices
14. WebSearch: twisted drawing complete graph 2-colored monochromatic plane matching size n vertices bound
15. WebSearch: "twisted" drawing "monochromatic plane matching" edge-colored complete graph
16. WebSearch: Zolomy Kristof ordered matching Ramsey ELTE thesis non-nested
17. WebFetch: de Castro publications page (sites.google.com/cin.ufpe.br/decastropmm/publications)
18. Local brute-force check of the A-C freedom (/tmp/nc/t.py)

## SOURCES CHECKED
- arXiv:2210.10135 v1 and v2 (BGT, JGT 105 (2024)). Conj. 2.5 is stated. The lower bound is the CL red K_{2n-1} + n-1 blue-incident
  vertices with no placement given. The only exact values are R(2)=5 and R(3)=8 (Thms 2.9/2.10 via R*(2,n), R*(3,n)), proved by
  hand. There are no computations for n>=4. They remark that the 4n-2 bound improves to 4n-3 via crossing M_n (Thm 2.18).
- arXiv:2512.15461 v1 and v2 (Barat-Freschi-Toth). Sec. 3.2 states 3k-1 <= R <= 4k-6 (upper bound from [12] Frankl, Kovacs,
  Kodmon, Szabo, Zolomy, personal communication). It has no small-n values, no mention of computer checks, and no Ramsey lower-bound colouring.
  Lemma 3.3 is conditional on Conj. 2.6.
- arXiv:2511.02892 (CC25, Problem 1.1). Says Kovacs, Zolomy et al. "checked the small cases up to n = 5 or 6" (unpublished, no
  details). This is the only prior-verification claim.
- users.renyi.hu/~emlektab/Emlektabla2025_1.pdf (Renyi board, Problem 1). Gives only the question and "easy 4n-2". No values.
- arXiv:2609.14484 v2 (de Castro). Covers Turan/blockers for nonnested matchings and disproves BFT Conj. 2.6 for k>=5. It has no Ramsey values.
  The S2 entry "Minimum blockers for nonnested perfect matchings" is the same work (title on author page).
- arXiv:2604.16188 (Basic-Damnjanovic-Stevanovic-Stosic, Kissat). Treats NESTED matchings only (Thm 4.27 R_ord(M_a^nest,M_b^nest)=a+b-2).
  It has no non-nested matchings.
- arXiv:2611.08375 (Kucheriya-Petr-Yan, Nov 2026, follow-up on Basic et al.'s conjectures). Covers nested matchings only.
- arXiv:2607.06817 (Damnjanovic-Dordevic, reflective/dihedral Ramsey). Covers nested matchings only.
- Semantic Scholar forward citations. BGT: BFT, CC25, Dudek-Grytczuk-Rucinski x2, 2303.15610, a layout paper, de Castro.
  BFT: de Castro (x2), 2603.12358, CC25. CC25 and de Castro: none. None of these gives exact R(n) values.
- zbMATH: only BGT, BFT, de Castro are relevant. Google Scholar (curl) gave the same picture.
- OEIS: no sequence 5,8,11,14,17,20 tied to Ramsey/matching.
- GitHub/Zenodo: no repository found by web search. I did not run GitHub's own code search, so this is
  unverified beyond web-search indexing.
- de Castro publications page: no Ramsey work.
- Not accessible: any Frankl-Kovacs-Kodmon-Szabo-Zolomy preprint or slides (none found anywhere). Their exact
  computational range ("5 or 6") cannot be confirmed.

## NOTES
- Recommended wording: "R(n)=3n-1 verified for n<=7 with DRAT certificates. To our knowledge, this is the first public
  verification for n>=4. CC25 reports an unpublished check up to n=5 or 6 by Kovacs, Zolomy et al." n=7 is new under any reading.
- Correct C2 in the writeup. State that the family contains CL (all A-C red) and that the A-C edges are free
  because each nests over all of B. Do not describe it as distinct from CL.
- The lit_check.md claim that "R(n) <= 4n-3 is published" checks out against BGT v2 ("We can improve this only by one",
  Thm 2.18 crossing).
