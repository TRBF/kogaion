# Lit check: rectangle-free-grid-5-coloring (OBS_5)

Date of check: 2026-11-27. Checker: lit-checker agent.

```
VERDICT: OPEN (confidence medium). OBS_5 is not fully determined, and 26x26 and 27x27 are still
         open. The thin-grid part was SOLVED in 2026: heights 6-10 are settled exactly by
         Zelenskiy et al. (Zenodo, 2026-09-29).
```

## Exact open question (pinned)

- **Definition** (Fenner–Gasarch–Glover–Purewal (FGGP), arXiv:1005.3750v2, 13 Nov 2012, Def 1.2): a rectangle is
  {(a,b),(a+c1,b),(a+c1,b+c2),(a,b+c2)} with c1,c2 >= 1. So the four corners lie in 2 distinct rows and
  2 distinct columns, which is the standard definition. G_{n,m} is c-colorable if some χ: G_{n,m} → [c] has no
  rectangle with all four corners the same color. Equivalently: K_{n,m} has a c-edge-coloring with no monochromatic C4.
- **Def 1.4**: OBS_c is the set of G_{n,m} that are not c-colorable but whose proper subgrids all are. Thm 1.5:
  G_{n,m} is c-colorable iff it contains no element of OBS_c.
- **Sec. 9, Open Question 5 (verbatim)**: "Find OBS5 and beyond!" Here OBS2 = 3 grids, OBS3 = 8 grids and
  OBS4 = 16 grids (Thm 7.7). OBS4 was completed in Feb 2012 by Steinbach–Posthoff (17x17, 18x18, 12x21).
- **TCS SE Q791** (last activity 2012): "Anyone feel up to trying 5-colorings? ;)". No 5-color answer was ever
  posted. The answers there cover only 17x17 and 21x12.
- General bounds: |OBS_c| <= 2c^2 (Thm 4.2), so |OBS_5| <= 50.

## Knowledge frontier for c = 5 (a = number of rows <= b = number of columns; transposes are symmetric)

"Max known 5-colorable width" means G_{a,L} is 5-colorable. "Min proven non-colorable width" means G_{a,U} is not 5-colorable.

| rows a | max known colorable b (source) | min proven NON-colorable b (reason) | open widths |
|---|---|---|---|
| 1-5 | ∞ (trivial) | — | — |
| 6 | 75 (FGGP Thm 3.4/3.6, c'=1) | 76 (FGGP Cor 2.12; pair counting) | none, exact |
| 7 | 52 (Zelenskiy et al. 2026, Thm 4.2) | 53 (pair counting: 53·2 > 5·21) | none, exact |
| 8 | 46 (Zelenskiy et al. 2026) | 47 (47·3 > 5·28) | none, exact |
| 9 | 45 (from 10x45) | 46 (46·4 > 5·36) | none, exact |
| 10 | 45 (FGGP Cor 3.7: G_{2c,2c^2-c}; also Zelenskiy) | 46 (46·5 > 5·45) | none, exact |
| 11 | 35 (KTS(15) coloring of G_{15,35}) | 40 (40·7 > 5·55) | **36, 37, 38, 39** |
| 12 | 35 (KTS(15)) | 37 (37·9 > 5·66) | **36** |
| 13 | 35 (KTS(15)) | 36 (36·11 > 5·78) | none, exact |
| 14 | 35 (KTS(15)) | 36 (36·13 > 5·91) | none, exact |
| 15 | 35 (KTS(15) / Zelenskiy Prop 3.1) | 36 (36·15 > 5·105) | none, exact |
| 16 | 30 (G_{25,30}, FGGP Thm 3.15) | 34 | **31, 32, 33** |
| 17 | 30 | 33 | **31, 32** |
| 18 | 30 | 32 | **31** |
| 19 | 30 | 32 | **31** |
| 20 | 30 | 32 | **31** |
| 21-25 | 30 (G_{25,30}) | 31 (FGGP Cor 2.10: G_{25,31} not 5-colorable; pair counting for 21-24) | none, exact |
| 26 | 25 (G_{25,30} transposed: G_{30,25}) | 30 (G_{30,26}: row pair-counting) | **26, 27, 28, 29** |
| 27 | 25 | 30 | **27, 28, 29** (27x26 = 26x27 is already listed) |
| 28-30 | 25 | 28 (z(28)=156 < ceil(784/5)=157) / 26 for a=30 | none with b >= a (the cells 26x28, 27x28, 26x29, 27x29 are listed above) |
| >= 31 | — | G_{30,30} not colorable (FGGP Thm 4.1), and nothing with >= 31 rows and >= 26 columns is colorable | — |

**Open cells (a <= b), 20 in total:** 11x36, 11x37, 11x38, 11x39, 12x36, 16x31, 16x32, 16x33, 17x31, 17x32,
18x31, 19x31, 20x31, 26x26, 26x27, 26x28, 26x29, 27x27, 27x28, 27x29.

**OBS_5 elements that are certain:** G_{6,76}, G_{7,53}, G_{8,47}, G_{9,46} and their 4 transposes.
All other OBS_5 elements depend on the open cells. The candidate boundary cells are 11x36..40, 12x36/37, 13x36,
16x31..34, 17x31..33, 18x31/32, 19x31, 20x31, 21x31, 26x26..30, 27x27..29, 28x28.

The square case is the well-known part: b_5(2) is the smallest n such that every 5-coloring of K_{n,n} has a monochromatic C4,
which equals the smallest non-5-colorable n×n grid. The bounds are **26 <= b_5(2) <= 28**: 25x25 is colorable and 28x28 is not.
Dybizbański–Dzido–Radziszowski (arXiv:1303.5475, Ars Combin. 2015) **conjecture b_5(2) = 28**, i.e. that 27x27 is 5-colorable.
Liu–Chew–Heule (arXiv:2012.12582, SoCS 2021) say explicitly "the 25 by 30 grid is 5-colorable, but for other grids
such as 26 by 26 the problem remains open". Their best SAT attempt left 2 unsatisfied clauses. They proved that
26x26 has no coloring with a full shift pattern (CaDiCaL/Z3 UNSAT for some restricted pattern families).

**Caveat on the frontier table.** I compiled it myself (script /tmp/rf5/own/frontier.py). It combines:
- the constructions listed above;
- pair counting in both directions, i.e. b·μ(a,5) <= 5·C(a,2), where μ is the minimum number of monochromatic
  row pairs in a column;
- the integer KST/Reiman degree bound on rectangle-free sets;
- the exact square Zarankiewicz values z(n) for n <= 31 (Collins–Riasanovsky–Wallace–Radziszowski, arXiv:1604.01257, Table 3).

I did not have exact *rectangular* Zarankiewicz values z(m,n) for 11..31. Those (Afzaly–McKay, unpublished)
could rule out a few of the upper open cells, e.g. 11x39, 16x33, 26x29, 27x29.
No source I found states the 11-, 12- or 16..20-row open cells explicitly. The literature only names 26x26
(Liu et al.) and the square bounds 26..28 (DDR).

## Independent verification done here
- Wrote my own (non-downloaded) code: greedy choice of disjoint mono pairs + König bipartite edge coloring.
  It produced and checked rectangle-free 5-colorings of **6x75, 7x52, 8x46, 10x45**
  (/tmp/rf5/own/check5.py). Pair counting shows each is width-maximal, so heights 6-10 are confirmed exact.
- Built a KTS(15) from a packing of PG(3,2) into 7 spreads. It gives a checked rectangle-free **15x35**
  5-coloring (/tmp/rf5/own/kts15.py). With pair counting this makes heights 13-15 exact at width 35.
- The downloaded Zelenskiy et al. scripts were NOT executed; only their README and source were read.

## CITATION(S)
- S. Fenner, W. Gasarch, C. Glover, S. Purewal, "Rectangle Free Coloring of Grids", arXiv:1005.3750 (v2 2012). Source of the open question.
- J. Dybizbański, T. Dzido, S. Radziszowski, "On some Zarankiewicz numbers and bipartite Ramsey numbers for quadrilateral", arXiv:1303.5475 (Ars Combin. 119 (2015)). 26 <= b_5(2) <= 28, Conj. b_5(2)=28.
- A. Collins, A. Riasanovsky, J. Wallace, S. Radziszowski, "Zarankiewicz numbers and bipartite Ramsey numbers", arXiv:1604.01257 (2016). Repeats 26 <= b_5(2) <= 28; exact z(n) for n <= 31.
- Z. Liu, L. Chew, M. Heule, "Avoiding Monochromatic Rectangles Using Shift Patterns", arXiv:2012.12582 / SoCS 2021. 26x26 open; 24x24, 25x25, 30x25 5-colorings.
- O. Zelenskiy, V. Zhuravlev, V. Darmosiuk, Y. Smorzhevsky, "Exact area thresholds for rectangle-free grid colourings". Supplementary material is Zenodo 10.5281/zenodo.23037447 / 23046495 (2026-09-29). Thm 4.2: G(a, B_n(a)) is n-colorable for n < a <= 2n, so the thin-grid thresholds are exact. Thm 5.4: the minimum area of a non-n-colorable grid is M_n; M_5 = 371 (7x53). I could not locate the main article itself (no arXiv/journal link found).

## WHAT REMAINS OPEN
The full OBS_5. Concretely: 5-colorability of the 20 cells listed above, and with them which of the candidate boundary
grids are in OBS_5. The headline cases are 26x26 (the smallest open square) and 27x27 (conjectured colorable).
The structured target 26x26 has resisted SAT with shift-pattern streamlining (Liu–Chew–Heule 2020).

## BEST KNOWN BOUNDS / PARTIAL RESULTS
See the table. Squares: 25 <= max 5-colorable n <= 27. Rows 6-10, 13-15 and 21-25 are exact.

## QUERIES RUN (all 2026-11-27)
- WebSearch: "rectangle-free 5-coloring grid 26x26 open"; ""rectangle-free" grid "five colors" OR "5 colors" SAT Steinbach Posthoff";
  "Gasarch blog "OBS5" OR "5-colorable" rectangle free grid". **All three returned no results because the session
  WebSearch budget was exhausted (200/200).** All later searching used APIs via curl or WebFetch.
- Semantic Scholar API, citations of arXiv:1005.3750: HTTP 429, not accessible.
- OpenAlex: DOI lookup of 1005.3750; search "rectangle free coloring of grids". Forward citations (filter cites:) of
  W4297923722 (1005.3750, 17 citers), W1614138082 (Gasarch–Kruskal book chapter 2018), W2115580269 (Steinbach–Posthoff ISMVL 2012),
  W2107255201 (S–P ISMVL 2013), W2294174493 (S–P JMVLSC 2013), W1994052366, W4407248590, W2280840659, W1523632254.
- OpenAlex searches (from 2012): "monochromatic rectangles grid coloring", "rectangle-free grid", "five colors rectangle grid",
  "bipartite Ramsey number quadrilateral five colors", "Zarankiewicz number 26", "obstruction set grid coloring",
  "monochromatic rectangle SAT grid 5-coloring", "C4 bipartite Ramsey b5(2)", "Exact area thresholds rectangle-free grid colourings",
  "Afzaly McKay Zarankiewicz".
- Crossref: "rectangle-free grid colourings area thresholds".
- arXiv API (several abs: queries for "rectangle-free", "monochromatic rectangle(s)", "bipartite Ramsey" C4): HTTP 429, no results.
  arXiv web search via WebFetch: 429.
- StackExchange API: Q791 with all answers; search "monochromatic rectangle grid" on cstheory, mathoverflow, math.SE.
- Blogger feed search on blog.computationalcomplexity.org: q = "rectangle free", "17x17", "5-color", "grid coloring", "OBS".
- GitHub: gh search repos "rectangle-free"; gh search code "rectangle-free colouring"; openai/math CONTENTS.md grep
  (rectangle|zarankiewicz|bipartite ramsey|grid colou?r|obstruction|C4|four corners|axis-parallel|grid).
- Zenodo API via WebFetch: q="rectangle-free", sorted newest.
- DuckDuckGo/Bing HTML via curl: blocked (empty results).

## SOURCES CHECKED
- https://arxiv.org/abs/1005.3750 (PDF text read). Definition is standard; Open Q5 "Find OBS5 and beyond!"; no 5-color frontier given. Gives G_{6,75}, G_{2c,2c^2-c}=G_{10,45}, G_{25,30} colorable, and G_{25,31}, G_{30,30} not.
- https://cstheory.stackexchange.com/q/791. Question updated to "Anyone feel up to trying 5-colorings?"; no answers on 5 colors.
- cstheory Q12467, Q6747 (titles only). Counting / distance variants, not OBS_5.
- arXiv:2012.12582 (full text). 26x26 explicitly open; failed SAT attempts; shift-pattern UNSAT results for 26x26.
- arXiv:1303.5475 (text). 26 <= b_5(2) <= 28 (Thm 10), Conj 11: b_5(2)=28.
- arXiv:1604.01257 (text). Same bounds restated in 2016; z(n;2) table up to 31 (z(26)=138, z(27)=147, z(28)=156).
- arXiv:2402.16816 (Dybizbański–Rowshan 2024, AJC 2026). Multipartite variant; no update on b_5(2).
- Radziszowski DS1.17 (June 2024). Excludes bipartite Ramsey numbers; no info.
- Zenodo 10.5281/zenodo.23046495 (supplementary zip downloaded; README and verify_all.py/exactbeta.py read, not executed). Exact thresholds for n < a <= 2n; M_5 = 371 at height 7.
- Zenodo 10.5281/zenodo.24457907 (Genkin 2026) and arXiv:2611.19635 (Alm–Miller 2026). 3D box-free 2-colorings; not relevant.
- Steinbach–Posthoff 2024 (it-Information Technology, 10.1515/itit-2024-0069) abstract. 4 colors only, rotation patterns.
- Gasarch SIGACT News 47(3) 2016 "Open Problems About Grid Coloring...". Only the landing page was accessible; full text not read.
- Apon–Gasarch–Lawler, "The Complexity of Grid Coloring" (ToCS 2022). Abstract not available; NP-completeness of extension, not OBS_5.
- Blog posts: 2009-11-30, 2012-02-08, 2012-05-31 (17x17 solved, 12x21 open at the time, Kamenetsky contest), 2024-02-04, 2026-10-11 (OpenAI document dump). None mention 5-color progress.
- https://lance.fortnow.com/openai-math-tcs.htm and github.com/openai/math CONTENTS.md. No rectangle-free grid coloring, OBS, or b_5(2) result among the claimed AI solutions.
- github.com/jasondavies/rectangle-free (2026). Exact *counting* of 4-colorings; nothing on 5-colorability.
- Gasarch UMD pages: the grid topic page returned 404; ramseyrect page is unrelated.

## NOTES
- **Contradicts the scout statement.** The scout's "25x30 is 5-colorable while 26x26 open" is correct but incomplete.
  The 2026 Zelenskiy et al. supplementary settles rows 6-10 exactly (7x52, 8x46, 9x45/10x45 maximal). I verified this independently.
- The Kamenetsky–Brewer 2012 contest ("largest n×n c-colorable", c up to 21) may hold unpublished 5-color
  attempts at 26x26. The contest site (infinitesearchspace.dyndns.org) was not checked because it has been dead since about 2012.
- Not accessed: Google Scholar, Semantic Scholar (429), zbMATH, and the full texts of the Gasarch–Kruskal 2018 book chapter
  and the SIGACT 2016 column. I could not find the main Zelenskiy et al. article. One of these could hold
  5-color results that I missed, hence confidence medium.
- Tractability: each open cell is a finite SAT instance. 11x36 and 12x36 sit right at pair-counting tightness:
  11x39 needs 273 of the 275 (color, row-pair) slots. That makes them attractive for design-based constructions
  (packings of K_11/K_12 into 5-part partitions) or UNSAT proofs. 26x26 is the famous hard instance.
