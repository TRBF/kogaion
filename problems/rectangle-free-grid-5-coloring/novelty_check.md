# Novelty re-check: 5-colourability of 11x36, 11x37, 11x38, 12x36 (rectangle-free)

Date: 2026-11-27. Mode: novelty re-check (Sec. 6.2). Checker: lit-checker agent.

```
VERDICT: NEW (confidence medium-high). None of the four 5-colourings (11x36, 11x37, 11x38, 12x36) appears in any
source I could access, and none follows trivially from a published construction.
```

## Why these cells are not covered by known constructions
- **FGGP arXiv:1005.3750, v1 (2010) and v2 (2012), both full texts read.** The 5-colour constructions are:
  - Thm 3.4/3.6 with c=5 and c'=1..5: G_{6,75}, G_{7,42}, G_{8,28}, G_{9,36} and G_{10,45}. All have at most 10 rows.
  - Thm 3.10/3.11 and Cor 3.13 (designs, finite fields): G_{25,30}. Thm 3.14/3.15 gives G_{25,25} and G_{25,30}.
  - There is no 5-colouring with 11 or 12 rows. There is no table of 5-colourable grids. Sec. 9 Q5 says only "Find OBS5 and beyond!".
- **Zelenskiy et al. supplement (Zenodo 23046495 = 23037447, 2026-09-29).** I downloaded it and read verify_all.py, table_rows.json and README. I did NOT execute it; running downloaded code was blocked by the sandbox.
  - For n=5 the table row is [5, 7, 371, []]: M_5 = 371 and there are no certificate heights.
  - Their coverage proof needs, for each height a, only the grid G(a, floor(370/a)). At a=11 that is 11x33, and at a=12 it is 12x30.
  - Both are covered by the KTS(15) design (15x35). Their design list for n=5 is KTS(9), KTS(15), RBIBD(16,4,1) and AG(2,q) for q<=4. NKTS needs v>=18.
  - So nothing at 11 or 12 rows beyond width 35 is claimed. The 4 target grids have area 396-432 > 371, outside the scope of that paper.
  - Structural note: their shift lemma (u edge-disjoint row partitions into 5 cliques give width 5u) cannot reach width 36 at these heights.
    - At 11 rows: the min-edge partition is 3+2+2+2+2, which uses 7 edges, so u <= floor(55/7) = 7 and the width is at most 35.
    - At 12 rows: the partition 3+3+2+2+2 uses 9 edges, so u <= 7 and the width is at most 35.
    - The new colourings therefore go beyond the FGGP-Thm-3.3 / shift-type framework, at least as used in print.
- **Squares.** Liu–Chew–Heule (arXiv:2012.12582) and Dybizbański–Dzido–Radziszowski (arXiv:1303.5475, Ars Combin. 2015) cover only square or near-square grids (24x24, 25x25, 30x25, 26x26 attempts, b_5(2)). Collins–Riasanovsky–Wallace–Radziszowski (arXiv:1604.01257) is the same. None has 11- or 12-row 5-colourings.
- **Gasarch SIGACT News 47(3) 2016 open-problems column** (full text read via cs.umd.edu/~gasarch/open/compgrid.pdf):
  - It restates "Find OBS5 and beyond!".
  - It says "We currently have some high school students looking at 5-coloring and again the square case seems hard."
  - It gives no 5-colour results.
- **Gasarch–Kruskal, "Problems with a Point" (2019), Ch. 23.** Snippets say the authors "have given up on trying to find exactly which grids are 5-colorable". I did not read the full chapter (paywalled; the dokumen.pub preview is partial).
- **Steinbach–Posthoff.** All papers found (ISMVL 2012/2013, JMVLSC 2013/2015, ICAART 2013, it-IT 2024, "Known and new insides..." 2025, and the "Recent Progress in the Boolean Domain" book, whose full text I grepped) cover 4 colours only.
- **Brute-force containment check.** The known 5-colourable grids with >=11 rows are 15x35, 16x25, 25x25, 25x30 (= 30x25) and 24x24. None contains 11x36, 11x37, 11x38 or 12x36, because every one is at most 35 wide in the >=11-row direction. Supergrids such as 11x39+, 12x37 and 13x36 are either open or impossible by counting, and none is published.

## CITATION(S)
None for these four cells (verdict NEW). Relevant frontier sources: FGGP arXiv:1005.3750; Zelenskiy–Zhuravlev–Darmosiuk–Smorzhevsky, Zenodo 10.5281/zenodo.23046495; Liu–Chew–Heule arXiv:2012.12582; DDR arXiv:1303.5475; Gasarch SIGACT News 47(3) 2016.

## QUERIES RUN (all 2026-11-27)
- WebSearch: `rectangle-free 5-coloring grid 11x36 OR "12x36" OR "12 x 36"`. Only FGGP, Liu et al., jasondavies, nothing specific.
- WebSearch: `"rectangle-free" "5-colorable" grid OBS5`. Only FGGP and Liu et al.
- WebSearch: `Gasarch "Open Problems About Grid Coloring" SIGACT News 2016`. Found compgrid.pdf.
- WebSearch: `Gasarch high school students 5-coloring grids rectangle free results`. Found the Gasarch–Kruskal book chapter.
- WebSearch: `Steinbach Posthoff rectangle-free 5-colored grids`. 4-colour papers only.
- WebSearch: `Zelenskiy "rectangle-free" grid colourings exact area thresholds`. Main article not found.
- WebSearch: `"Rectangle-Free Coloring of Grids: Exploring Math and Computer Science"`. Book chapter, 2019.
- WebSearch: `"Problems with a Point" Gasarch Kruskal grid coloring chapter pdf "5-colorable"`. "Given up" on 5 colours.
- WebSearch: `University of Arkansas thesis rectangle-free coloring grids scholarworks etd`. Apon thesis (complexity, square-free).
- WebSearch: `"Exact area thresholds for rectangle-free grid colourings"`. No main article found.
- WebSearch: `Bernd Steinbach publications rectangle-free grids five colors 2013 2014 2015`. 4 colours only.
- WebSearch: `"monochromatic rectangle" 5 colors grid "36" Zarankiewicz bipartite Ramsey K_{11,36} OR "K11,36" OR "12 x 36"`. Nothing.
- WebSearch: `unbalanced multicolor bipartite Ramsey number C4 K_{m,n} five colours ...`. Only balanced K_{n,n} results.
- WebSearch: `"rectangle-free" coloring grid 2025 OR 2026 arXiv five colours new results obstruction set`. Nothing new.
- WebSearch: `OEIS rectangle-free coloring grid colors maximum n x m "no monochromatic rectangle"`.
- WebSearch: `computationalcomplexity.org grid coloring 5 colors rectangle free 26x26 Gasarch`.
- WebSearch: `Kamenetsky Brewer rectangle-free coloring contest 5 colors results`. The contest was square-only (n x n).
- WebSearch: `"From Streamlined Combinatorial Search to Efficient Constructive Procedures" ...`. It is about SBLS, so irrelevant.
- WebSearch: `"Parallel search for Ramsey grid colorings" ACM Southeast 2012`. Square-free 2-colourings, irrelevant.
- WebSearch: `"Monochromatic rectangles in grid colorings" 2017`. Found Cui et al.
- WebSearch: `Cui Dokmeci Gasarch Yoo "Monochromatic rectangles" grid colorings pdf`. No PDF found.
- curl: arXiv PDFs 1005.3750v1, 1005.3750v2, 2012.12582, 1303.5475, 1604.01257. Grepped for 11/12 x 36-39, "5-col", OBS5.
- curl: Gasarch compgrid.pdf, gridtalk.pdf, COURSES/858/S13/grid.pdf, TOPICS/sane/grid.pdf (all are FGGP variants or slides).
- Zenodo API: records 23046495 and 23037447. Supplement zip downloaded and inspected.
- OEIS JSON search: "rectangle-free", "monochromatic rectangle", "rectangle free coloring", "Zarankiewicz", "colorable grid rectangle", "corners same color", "monochromatic rectangles colors", "bipartite Ramsey C4".
- GitHub (`gh search repos`): "rectangle-free coloring", "rectangle free grid", "monochromatic rectangle grid", "17x17 rectangle", "grid coloring rectangle five colors", "OBS5".
- StackExchange API: cstheory Q791, all answers and comments.
- Semantic Scholar API: citations of arXiv:1005.3750 (17 citers). OpenAlex: cites:W4297923722 (17 citers).
- Blogger feed of blog.computationalcomplexity.org: q = "5-color", "five colors", "rectangle free", "OBS", "grid coloring". Read posts 2026-10-11 and 2024-02-04.
- zbMATH Open API: "rectangle-free", "monochromatic rectangle grid", "grid coloring rectangle", "Monochromatic rectangles in grid colorings".

## SOURCES CHECKED
- arXiv:1005.3750 v1 and v2 (full text). No 11- or 12-row 5-colourings; the constructions max out at 10 rows or use designs (15x35 is not even stated; 25x30 is).
- cs.umd.edu/~gasarch/open/compgrid.pdf (SIGACT News 2016). "Find OBS5"; high-school students working on 5 colours, squares hard; no results.
- cs.umd.edu/~gasarch/papers/gridtalk.pdf (slides). "What is OBS4? OBS5?"; no 5-colour tables.
- cs.umd.edu/~gasarch/TOPICS/sane/grid.pdf and COURSES/858/S13/grid.pdf. Copies of the FGGP paper.
- Zenodo 23046495 / 23037447 (Zelenskiy et al. supplement). n=5 needs no certificates; the scope is area < 371; nothing at 11 or 12 rows beyond 35.
- arXiv:2012.12582 (Liu–Chew–Heule). Squares and 30x25 only.
- arXiv:1303.5475 (DDR) and arXiv:1604.01257 (CRWR). b_5(2) bounds only.
- arXiv:2604.20668 (Meng Ji 2026). Asymptotic bipartite Ramsey numbers; irrelevant.
- tau.ac.il rpbd_book.pdf (Steinbach, ed.). 4-colour grids only.
- ResearchGate pages for the Gasarch–Kruskal chapter and the Arkansas thesis: HTTP 403, NOT ACCESSED. The search snippets say the chapter is FGGP-derived and that the authors "gave up" on 5 colours.
- dokumen.pub preview of "Problems with a Point": partial, and the grid chapter is not in the preview.
- Cui–Dokmeci–Gasarch–Yoo, Congr. Numer. 229 (2017) 143-158: zbMATH summary only, full text NOT ACCESSED. The summary covers L-shapes, rectangles of specified dimensions and non-axis-parallel rectangles; no 5-colouring results are mentioned.
- cstheory Q791 (API). No 5-colour answers.
- OEIS: A200045 (4-colour counts), A252778/80/839, A391612 (counts for fixed small grids), A399620/1. None gives 5-colour width thresholds.
- GitHub: ConnorK99/RectangleFreeColorings (2019 notebook) and vale1410/fourcoloring (4 colours). jasondavies/rectangle-free does counting only.
- Gasarch/Fortnow blog posts (feed search). No 5-colour grid results.
- S2/OpenAlex forward citations of FGGP. I examined all 17 citers by title or abstract. The 5-colour-relevant ones are only Liu et al., DDR and CRWR, all square-only. The others are about 4 colours, NP-completeness, square-free variants, 3D boxes (arXiv:2611.19635) or 2-colour variants (arXiv:2512.23303).

## NOTES
- **Not accessed:** Google Scholar, the full Gasarch–Kruskal chapter, the full Cui et al. 2017 paper, the main Zelenskiy et al. article (not located), and the dead Kamenetsky contest site (square grids only anyway).
- An unpublished or obscure record cannot be excluded, e.g. Gasarch's high-school students circa 2016 or Afzaly–McKay rectangular Zarankiewicz data. Their stated focus was the square case, so this is not high confidence.
- **Corollary check:** I found no published colourable supergrid of any target cell. The shift-lemma / FGGP-Thm-3.3-type constructions provably cap at width 35 for 11 and 12 rows, as computed above, so the results are not a trivial corollary of the constructions in print.
