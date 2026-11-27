# Novelty re-check: lattice-sensitivity-zd-colorings (attempt 01, uniform s(C) >= (d/2)^{1/4})
Date: 2026-11-27. Checker: literature-checker subagent (novelty re-check mode, Sec 6.2).

VERDICT: NEW (not found anywhere in the literature; confidence med-high), but it is a SHORT COMBINATION OF STANDARD
TOOLS (Nisan-Szegedy degree bound + Newton/finite-difference telescoping + Huang). It should be presented as
"an observation/corollary of Huang's theorem that, to our knowledge, has not been recorded", not as a deep new theorem.
Not an "easy corollary of a single cited theorem": no published theorem (Huang-type induced-subgraph results on
grids/products, m-ary/product-domain sensitivity theorems) has hypotheses that the Z^d colouring setup meets.

## Claim checked
Every 2-colouring C of Z^d with origin red and a blue point b_i e_i on every axis has s(C) >= (d/2)^{1/4}
(>= d^{1/4} via Tal), uniformly in the b_i. Method: corner function G(z)=C(sum z_i b_i e_i) has deg G >= sqrt(d/2);
prod(tau^{b_i}-1) = prod(tau-1) * prod(sum tau^t) telescopes a nonzero top corner coefficient to a nonzero unit
mixed difference on some unit cube x+{0,1}^S, |S| = deg G; restriction has full degree; Huang s >= sqrt(deg);
unit cube is an induced Q_|S| in Z^d. I re-read the proof: it is correct as written (Step 1 even holds with
s(G,0) = d directly; Steps 2-5 are routine). No hidden gap found.

## Findings, by requested item
(1) MO 31482 (StackExchange API, all 9 answers, all question comments, comments on answers 335247, 31824, 31855,
    70455, 69831, 33971): no post after 2019-07-03. Last relevant item: domotorp 2019-07-03 "the original problem
    has been solved that motivated this question - as far as I can tell this question is still open." No linked
    questions. MO site search ("sensitivity lattice coloring", "sensitivity conjecture", "Huang sensitivity",
    "sensitivity Z^d") returns nothing new on the lattice question.
(2) scottaaronson.blog/?p=4229: all 93 comments are on one page (cpage=1..8 return the same 93); grep for
    lattice / Z^d / Boppana / mathoverflow / "old MO": only hit is Huang's comment linking an unrelated MO question
    (331825, interlacing). No lattice discussion. Also checked Aaronson's "The Mathocalypse" (?p=10169, 352 comments,
    Oct 2026) - no lattice / Z^d / 31482 / Boppana mention. Aaronson's "Open Problems Related to Quantum Query
    Complexity" (scottaaronson.com/papers/open.pdf) - no lattice mention.
(3) Boppana 1207.1824: reverse reduction costs factor min-width k (Thm 5); lower bound depends on k. Semantic
    Scholar citations of 1207.1824 (8 papers, 2016-2019: Tal ICALP'16, read-k, k-uniform hypergraphs, sensitivity vs
    certificate, low-sensitivity from unambiguous certificates, a 2017 survey): all Boolean-only; none treats Z^d.
(4) HKP survey 1011.0354: Semantic Scholar citations (~85 papers incl. 2019-2026). Grepped full text of every
    plausibly relevant one: 2306.04110 (Zeng-Hou, products of paths), 1912.05406 (Karthikeyan-Sinha-Patil survey of
    Huang), 1912.01780 (Dong, Hamming graph), 2107.13816 (Tandya), 2401.07699, 1907.12357 (Mathews, Clifford),
    2009.00554 (Garcia-Marco-Knauer, bipartite Cayley): none mentions Aaronson's lattice question, Boppana, or Z^d
    colourings (only hits are "Boolean lattice" in the poset sense).
(5) Huang generalisations:
    - Zeng-Hou (JGT 107 (2024) 169-180, arXiv 2306.04110): f(P_m^k) = min max degree of an induced subgraph on
      alpha+1 vertices. Hypothesis is a vertex-COUNT (> independence number). A nontrivial colouring restricted to a
      box need not have either colour class exceeding alpha; hypotheses cannot be met. Not applicable.
    - Hong-Wu-Xia arXiv 2610.09483 (Oct 2026; Cartesian products with matched bridges, all products of paths):
      same alpha+1 count hypothesis; mentions Boolean functions only to convert to cube colourings. Not applicable.
    - Hong-Lai-Liu (Cartesian/semistrong products), Tikaradze (cycles), Alon-Zheng, Potechin-Tsang (abelian Cayley),
      Garcia-Marco-Knauer, Lehner-Verret: all of the "alpha(G)+1 vertices" type (known from the survey paragraph in
      2505.08951 Sec 1). Not applicable.
    - Closest in spirit: Asensio-Filmus-Garcia-Marco-Knauer, "Sensitivity and Hamming graphs" (arXiv 2505.08951,
      JGT 2026), Thm 1.2: f: A^n -> B, A,B finite subsets of R, s(f) >= sqrt(deg f/(|A|-1)); proof also restricts to a
      2-point-per-coordinate subcube with full degree and applies Huang. BUT sensitivity there is HAMMING sensitivity
      (any change of one coordinate), which is >= lattice/path sensitivity, so it gives no lower bound for the Z^d
      problem; and the subcube values {a_s,a_t} need not be adjacent - the telescoping-to-unit-steps step (the only
      new ingredient for Z^d) is exactly what is missing there. Same for Dafni-Filmus-Lifshitz-Lindzey-Vinyals
      ("Complexity measures on the symmetric group and beyond", 2010.07405, Cor 5.4 "all product domains") and
      Asensio-Garcia-Marco-Knauer 2409.16141 (m-ary sensitivity): Hamming-type sensitivity. Not applicable.
    - I found NO paper defining sensitivity of functions on a box prod[0,b_i] with PATH (+-1) adjacency and proving
      s >= sqrt(deg). Such a statement ("path-sensitivity >= sqrt(number of variables in a top Newton monomial)") is
      essentially Lemma L2 + Huang and appears unrecorded.
(6) Telescoping: prod(tau^b - 1) = prod(tau - 1) * prod(1 + ... + tau^{b-1}) is the standard finite-difference /
    Newton forward-difference calculus (a mixed difference over steps b_i is a sum of unit mixed differences). It is
    textbook; it should be cited as standard, not claimed as new. The NEW part is only its use to make Huang
    applicable uniformly in the min-width.
(7) arXiv API (2026-11-27): abs:sensitivity AND abs:lattice AND abs:coloring; abs:"sensitivity" AND
    abs:"integer lattice"; all:Aaronson AND all:sensitivity AND all:lattice; abs:"block sensitivity" AND abs:lattice;
    abs:"sensitivity conjecture" AND abs:lattice; abs:"sensitivity" AND abs:"Huang" AND abs:grid -> only Boppana
    1207.1824 is relevant. GitHub repo search ("sensitivity lattice Aaronson", "mathoverflow 31482"): 0 hits.
    google-deepmind/formal-conjectures tree: only Paper/StrongSensitivityConjecture.lean, no MO 31482 entry.
    openai/math repo (761 preprint dirs, Sept-Nov 2026): no lattice-sensitivity / Aaronson-lattice entry; but see
    IMPORTANT NOTE below.

## IMPORTANT NOTE (affects how the result and the problem should be framed)
OpenAI Math release, "A superquadratic separation between sensitivity and block sensitivity" (Sept 25, 2026,
github.com/openai/math/.../A-superquadratic-separation-between-sensitivity-and-block-sensitivity-September-25-2026,
listed as Lean-verified (openai/math lean/docs/132.md); highlighted by Aaronson in "The Mathocalypse" ?p=10169):
total Boolean F_m with bs(F_m,0) >= s(F_m)^alpha, alpha > 2 fixed, bs -> infinity.
Combined with Aaronson's reduction (Boppana 1207.1824 Sec 4: for every f there is a nontrivial colouring of Z^{bs(f)}
with s(C) <= s(f)), this gives nontrivial colourings with s(C) <= d^{1/alpha} = o(sqrt d).
=> Aaronson's example target "s(C) >= k sqrt(d)" is FALSE (conditional on that AI preprint, which is Lean-checked).
I found no source stating this consequence (not on MO, not in the Mathocalypse comments, not in Fortnow's TCS
selection page). Consequently the true exponent: d^{1/4} <= min s(C) <= d^{1/alpha}, and the lattice exponent is at
least as large as the Boolean bs-vs-s exponent (Aaronson's reduction), while attempt 01 shows it is at most 4 — the
lattice question's "polynomial" form is now settled by attempt 01 and its "sqrt d" form is refuted. The writeup
should state both, citing the OpenAI preprint for the second.

## Recommended framing / citations for the writeup
- Cite: Aaronson MO 31482; HKP 1011.0354 Sec 4.6; Boppana 1207.1824 (k-dependent bound; d^{1/4}/k folklore with Huang);
  Nisan-Szegedy 1994; Tal 2013; Huang 2019; Asensio-Filmus-Garcia-Marco-Knauer 2505.08951 (analogous subcube-restriction
  trick for Hamming sensitivity — must be cited as the closest prior technique); OpenAI superquadratic preprint.
- Claim: "first uniform polynomial lower bound for Aaronson's lattice question" — supported by the search; the
  argument itself is elementary.

QUERIES RUN (all 2026-11-27):
 1. StackExchange API: /questions/31482/answers (9), /questions/31482/comments, /answers/{335247;31824;31855;70455;69831;33971}/comments, /questions/31482/linked (0), /questions/31482 (last activity 2019-07-03).
 2. StackExchange API search/excerpts (mathoverflow): "sensitivity lattice coloring"; "sensitivity conjecture"; "Huang sensitivity"; "sensitivity Z^d".
 3. curl scottaaronson.blog/?p=4229&cpage=1..8 (93 comments) + grep lattice|Z^d|Boppana|mathoverflow.
 4. curl scottaaronson.blog/?p=10169&cpage=1..5 (352 comments) + grep lattice|Z^d|31482|Boppana.
 5. Semantic Scholar API: citations of arXiv:1207.1824; citations of arXiv:1011.0354.
 6. arXiv PDF full-text grep: 2306.04110, 1912.05406, 1912.01780, 2107.13816, 2401.07699, 1907.12357, 2009.00554, 2505.08951, 2010.07405, 2409.16141, 2610.09483, 1207.1824.
 7. arXiv API: six queries listed in (7) above.
 8. WebSearch: Aaronson lattice sensitivity "integer lattice" two-coloring Huang theorem corollary polynomial lower bound
 9. WebSearch: "sensitivity" "Z^d" coloring "nontrivial" Huang degree "unit cube" lattice variant sensitivity conjecture resolved
10. WebSearch: "lattice variant of the sensitivity conjecture"
11. WebSearch: sensitivity of functions on grid [m]^n degree Huang theorem generalization "finite differences" OR "mixed difference" non-Boolean domain
12. WebSearch: "sensitivity conjecture" "lattice" Aaronson question "still open" OR "remains open" 2020-2025
13. WebSearch: mathoverflow 31482 sensitivity lattice d^{1/4} Huang Nisan-Szegedy corner cube
14. WebSearch: Asensio Garcia-Marco Knauer m-ary sensitivity conjecture
15. WebSearch: sensitivity "Cartesian product of paths" Boolean function on grid degree "sensitivity theorem" Huang Newton basis
16. WebSearch: OpenAI superquadratic separation sensitivity block sensitivity 2026 verified Aaronson
17. GitHub API: repo search "sensitivity lattice Aaronson", "mathoverflow 31482"; openai/math preprints listing grep; google-deepmind/formal-conjectures tree grep.
18. WebFetch: mathcommunity.github.io/oai-math-revised (truncated; no lattice item seen); lance.fortnow.com/openai-math-tcs.htm (no lattice mention).
19. curl + grep: en.wikipedia.org/wiki/Sensitivity_theorem; terrytao.wordpress.com twisted-convolution post; scottaaronson.com/papers/open.pdf.

SOURCES CHECKED:
- mathoverflow.net/q/31482 (API): no post after 2019-07-03; domotorp: still open.
- scottaaronson.blog/?p=4229: no lattice discussion in 93 comments.
- scottaaronson.blog/?p=10169: lists the superquadratic separation; no lattice mention.
- scottaaronson.com/papers/open.pdf: no lattice mention.
- arXiv 1207.1824 (Boppana): Aaronson reduction s(C) <= s(f), d = bs(f); reverse reduction with factor k.
- arXiv 1011.0354 (HKP): question stated; reduction.
- arXiv 2505.08951 (Asensio-Filmus-GM-Knauer): Hamming-sensitivity analogue, same subcube-restriction idea, not applicable to path/lattice adjacency.
- arXiv 2010.07405 (Dafni et al.): product-domain sensitivity theorem, Hamming-type; not applicable.
- arXiv 2409.16141: m-ary sensitivity (Hamming); no lattice.
- arXiv 2306.04110 (Zeng-Hou), 2610.09483 (Hong-Wu-Xia): alpha+1 induced-subgraph results; hypotheses not met by colourings; no lattice mention.
- arXiv 1912.05406, 1912.01780, 2107.13816, 2401.07699, 1907.12357, 2009.00554: no mention.
- openai/math superquadratic preprint (paper.pdf read: abstract, Thm 1.1, Cor 4.3): bs >= s^alpha, alpha>2 -> refutes k sqrt(d) via Aaronson reduction.
- Wikipedia Sensitivity theorem, Tao 2019 post: no lattice mention.
- NOT ACCESSED: Google Scholar "cited by" (no access); Kalai's 2019 Huang post (fetch returned 162-byte redirect stub); Hong-Lai-Liu JGT paper full text (relied on 2505.08951's description); Meiburg 2026 spectral-sensitivity paper.
