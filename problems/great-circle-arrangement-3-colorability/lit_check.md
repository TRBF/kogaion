# Lit check: great-circle-arrangement-3-colorability (TOPP #44 / FHNS conjecture)

Date of check: 2026-11-27

VERDICT: OPEN (confidence high)

CITATION(S):
- [FHNS00] S. Felsner, F. Hurtado, M. Noy, I. Streinu, "Hamiltonicity and colorings of arrangement graphs", SODA 2000, 155-164; journal version Discrete Appl. Math. 154 (2006) 2470-2483 [FHNS06]. Source of the conjecture.
- TOPP Problem 44 (Demaine–Mitchell–O'Rourke), https://topp.openproblem.net/p44, and its GitHub source edemaine/topp Problems/P.000044. Status: "Open."
- M.-K. Chiu, S. Felsner, M. Scheucher, F. Schröder, R. Steiner, B. Vogtenhuber, "Coloring circle arrangements: New 4-chromatic planar graphs", Eur. J. Combin. (2024), doi S0195669823001579; arXiv:2205.08181; extended abstract EUROCOMB 2021. This is the most recent authoritative status statement: conjecture still open, "little progress in the last 20 years".

EXACT STATEMENT (pinned):
- Conjecture 1 in Chiu et al. (attributed to [FHNS00, FHNS06]): "The arrangement graph of every simple arrangement of great-circles on the sphere is 3-colorable."
- Arrangement graph: one vertex per intersection point, one edge per arc between consecutive intersection points. "Simple" means no three circles share a point, so the graph is 4-regular and planar. (Two great circles always meet in 2 antipodal points, so n circles give n(n-1) vertices.)
- TOPP form: "Is every zonohedron face 3-colorable when viewed as a planar map?" This is the dual: the faces of a zonohedron correspond to the vertices of the great-circle arrangement given by its zones.
- "Simple" is essential. Non-simple great-circle arrangements with chi = 4 exist: Chiu et al. Fig. 1(a) uses a Moser spindle inside a line arrangement and lifts it gnomonically.
- "Great" is essential. Koester's simple arrangement of 7 circles in the plane has chi = 4, and Chiu et al. build infinite 4-chromatic families of (intersecting) pseudocircle and circle arrangements.
- The natural combinatorial generalisation is to simple great-pseudocircle arrangements. These are in bijection with simple projective pseudoline arrangements, and their arrangement graph is the projective arrangement graph. Some great-pseudocircle arrangements are not realisable by great circles. The pseudo version is the one people verify computationally. No one has published that it is equivalent to the geometric version. Proving the pseudo version would prove the conjecture. A counterexample to the pseudo version would also need a check that it is realisable by actual great circles.

WHAT REMAINS OPEN: the full conjecture, for both great circles and great pseudocircles, for every n >= 12.

BEST KNOWN BOUNDS/PARTIAL RESULTS:
- Exhaustive verification up to n = 11:
  * O. Aichholzer (with Aurenhammer and Krasser), August 2002: all arrangement graphs of up to 11 great circles are 3-colorable. Sources: TOPP P44; CCCG 2002 open problems (arXiv cs/0212050); Krasser, PhD thesis, TU Graz 2003, Ch. 4.6.4 [Kra03]; Wagon CCCG 2002 [Wag02]. The thesis did not say explicitly whether non-realizable arrangements were included.
  * Chiu, Felsner, Scheucher, Schröder, Steiner, Vogtenhuber (arXiv 2022 / EJC 2024) regenerated the data and also checked the non-realizable ones. Their words: "by this confirming it for all arrangements of up to 11 great-pseudocircles."
  * => LARGEST VERIFIED n = 11, for all simple great-(pseudo)circle arrangements, i.e. all 41,848,591 projective pseudoline order types at n = 11 (OEIS A006248).
  * n = 12 has NOT been checked. The enumeration exists: 10,320,613,331 simple projective pseudoline arrangements on 12 lines (Scheucher & Rote, Sept 2019, OEIS A006248). No published paper, thesis, preprint, or database note that I found reports 3-colouring all of them.
- Proven infinite classes (Chiu et al.):
  * Every simple triangle-saturated (4-saturated) pseudocircle arrangement is 3-colorable (Theorem 2). This covers the 4-saturated great-pseudocircle arrangements, for example Blanc's infinite families and the doubling method.
  * A bundle-replacement construction keeps 3-colorability, so it yields further infinite 3-colorable families (Proposition 4).
  * For any intersecting arrangement of n pseudocircles, chi_f <= 3 + O(1/n).
- Strengthenings proposed by Chiu et al., Conjecture 17 (numbered 8 in some versions):
  (a) every simple diamond-free intersecting arrangement of n >= 6 pseudocircles is 3-colorable;
  (b) every simple intersecting arrangement of sufficiently many pseudocircles is 3-colorable;
  (c) every simple arrangement of n >= 7 great-pseudocircles has an ANTIPODAL 3-coloring. Equivalently, the projective arrangement graph of a simple projective arrangement of n >= 7 pseudolines is 3-colorable (restated as Conjecture 3 in Roch's thesis, 2025).
- Claimed refutation of 17(c): J. Seamons, "A Counterexample to the Antipodal Colouring Conjecture for Great-Pseudocircle Arrangements", Zenodo record 22969049, 26 Sept 2026. This is not peer-reviewed and I did not check the certificate myself.
  * The witness is Blanc's 26-line triangle-saturated projective arrangement, which is realised by actual great circles using coordinates from Parpalak–Utkin.
  * The projective graph has 325 vertices. Its 215 triangles plus 1 pentagon cover every vertex twice, so any independent set has at most 108 vertices. Since 108 < 325/3, no antipodal 3-colouring exists.
  * The record says the ordinary spherical graph of the same arrangement IS 3-colorable, so the main conjecture is unaffected. That is also forced by Chiu et al.'s theorem that triangle-saturated arrangements are 3-colorable.
  * The counting argument is elementary and looks plausible. Relevance: the antipodal route (colour the projective graph and lift the colouring) cannot prove the conjecture in general.
- Discredited proof claim: I. Cahit, arXiv math/0408363 (2004) claims a full proof. It was never published in a journal. On Open Problem Garden an expert replied "The conjecture is still open ... it certainly does not contain a proof." TOPP, Chiu et al. 2024, and Roch 2025 all still treat the problem as open.

QUERIES RUN (all 2026-11-27):
1. WebFetch topp.openproblem.net/p44 — statement, status Open, n<=11 by Aichholzer Aug 2002.
2. gh search code "3-Colorability of Arrangements of Great Circles"; gh api edemaine/topp Problems/P.000044 (+ commit history) — status Open; last change 2020-10-12 (Smith-version import).
3. WebFetch arxiv.org/abs/2205.08181; curl + pdftotext of the full PDF; grep for great/verif/up to/exhaust/Kra03/FS.
4. WebSearch "3-colorability arrangement great circles conjecture Felsner Hurtado Noy Streinu 2024 2025".
5. Semantic Scholar API citations of arXiv:2205.08181 — HTTP 429, not accessible.
6. OpenAlex forward citations (cites:) of Chiu et al. 2023/2024 (W4387456339, W3194093154), FHNS06 (W2003299221), and FHNS00 (W2006231273).
7. WebSearch "\"Coloring problems on arrangements of pseudolines\" great pseudocircles 3-colorable".
8. WebSearch "\"A new 4-chromatic edge critical Koester graph\"".
9. WebFetch openproblemgarden.org/op/3_colourability_of_arrangements_of_great_circles.
10. curl/pdftotext arXiv 2402.12564 (Roch) and Roch's dissertation draft (page.math.tu-berlin.de/~roch/files/diss_draft.pdf); grep great/3-color/FHNS.
11. WebSearch "great-pseudocircle arrangements 3-colorable verified 12 pseudolines projective arrangement graph chromatic number".
12. WebSearch "arXiv 2025 arrangement graph great circles 3-colouring zonohedron faces conjecture".
13. WebFetch oeis.org/A006248.
14. WebFetch zenodo.org/records/22969049.
15. WebSearch "\"great circles\" arrangement \"3-colorable\" OR \"three-colorable\" proof 2026".
16. WebSearch "Kalai blog \"great circles\" 3-colorable arrangement conjecture".
17. WebSearch "AI solves great circle arrangement 3-coloring conjecture TOPP problem 44".
18. WebFetch arxiv.org/abs/2611.15244; WebFetch arxiv.org/abs/math/0408363.
19. curl/pdftotext arXiv 1708.06449 (Felsner–Scheucher, triangles and drawings); grep colo(u)r.
20. curl/pdftotext arXiv cs/0212050 (CCCG 2002 open problems); grep great circle.

SOURCES CHECKED:
- https://topp.openproblem.net/p44 — Open; up to 11 great circles verified by Aichholzer (Aug 2002).
- github.com/edemaine/topp Problems/P.000044 — same text; Status Open; no updates since 2020.
- https://arxiv.org/abs/2205.08181 (EJC 2024; EUROCOMB 2021) — main modern source. Conjecture 1 is still open; n <= 11 verified for great circles and great-pseudocircles; triangle-saturated case proved; chi_f bound; Conjecture 17(a)-(c).
- Krasser PhD thesis TU Graz 2003, Ch. 4.6.4 — cited by Chiu et al. for the n <= 11 check; I did not access it directly.
- Wagon, CCCG 2002 "A machine resolution of a four-color hoax" — cited; I did not access it directly.
- https://arxiv.org/abs/cs/0212050 (CCCG 2002 open problems) — confirms the Aichholzer n <= 11 statement.
- https://www.openproblemgarden.org/op/3_colourability_of_arrangements_of_great_circles — Open; the Cahit claim is rebutted in the comments; adds a 3-choosability strengthening.
- https://arxiv.org/abs/math/0408363 (Cahit 2004) — unrefereed claimed proof; not accepted.
- OpenAlex: forward citations of Chiu et al. — Dobrynin 2023 "A new 4-chromatic edge critical Koester graph" (Discrete Math. Lett. 12 (2023) 6-10; about general circles, not great circles); Roch 2024 arXiv 2402.12564 (pseudoline crossing colourings; not this conjecture); "Sweeping arrangements of non-piercing curves/regions" 2024/2026 (unrelated). None resolves the conjecture.
- OpenAlex: forward citations of FHNS06/FHNS00 — 15 and 6 works. Titles are all about Hamiltonicity, degree sequences, cell paths, or unavoidable arrangements, except the coloring papers listed above. No resolution.
- Roch, PhD thesis TU Berlin (defended 15 Dec 2025), Sec. 2.2 — restates the antipodal strengthening as an open conjecture; no new verification range.
- https://arxiv.org/abs/1708.06449 (Felsner–Scheucher) — no vertex-colouring content.
- https://oeis.org/A006248 — counts: n=11: 41,848,591 (Aurenhammer 2002); n=12: 10,320,613,331 (Scheucher–Rote 2019).
- https://zenodo.org/records/22969049 (Seamons, 2026-09-26) — claims a counterexample to the antipodal strengthening 17(c) at n=26; says the main conjecture is unaffected.
- https://arxiv.org/abs/2611.15244 (Bhowmick, Nov 2026) — about cell areas in great-circle arrangements; does not mention colouring.
- Semantic Scholar API — rate-limited (429); forward citations taken from OpenAlex instead.
- Kalai's blog (the 2018 post cited by Chiu et al. as [Kal18]) — not fetched directly; no search hit pointed to a resolution.

NOTES:
- Status: open. No proof and no counterexample appears in TOPP, OPG, Chiu et al. 2024, Roch 2025, or any forward citation found up to Nov 2026.
- Verified range: n <= 11, covering all simple great-pseudocircle arrangements and hence all simple great-circle arrangements.
  * Who: Aichholzer, Aurenhammer, and Krasser (2002/2003) for realizable arrangements; Chiu–Felsner–Scheucher–Schröder–Steiner–Vogtenhuber (2022/2024) for all, including non-realizable.
- Tractability: n = 12 is the obvious next computational step. It means about 1.03e10 projective pseudoline arrangements, each giving a 132-vertex 4-regular planar graph to 3-colour.
  * Isomorphism classes on the sphere may be fewer, but the 1.03e10 figure is the projective order-type count. The enumeration was done in 2019 (Scheucher–Rote), so the work is feasible but heavy.
  * A greedy or SAT 3-colouring of a 132-vertex graph takes microseconds to milliseconds. The bottleneck is regenerating the arrangements, not colouring them.
  * Since all n <= 11 pass, a counterexample is unlikely to be small.
- Antipodal route: if the Zenodo counterexample is right, it rules out the strategy "3-colour the projective graph, then lift". By the same counting idea, a valid 3-colouring must sometimes give antipodal vertices different colours.
- Related problems: the stronger Chiu et al. conjectures 17(a)/(b) on non-great intersecting pseudocircles are also open. They come with exhaustive data for small n but no stated range in the paper.
