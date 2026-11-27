# Literature check: intersecting-triangulations-ekr (Kalai–Meagher conjecture)

Date of check: 2026-11-27

```
VERDICT: OPEN (confidence high). The full conjecture is open. Partial results: proved for polygons with N <= 7 vertices,
         checked by computer for N <= 9 (per OSSS), and proved for several restricted ("D-intersecting") versions.
         Smallest N not verified in the literature: N = 10 (C_8 = 1430 triangulations, conjectured maximum C_7 = 429).

CITATION(S):
  [K]    G. Kalai, "Intersecting family of triangulations", MathOverflow Q114646 (posted 2012-11-27, last edited 2024-11-28).
  [OSSS] J. A. Olarte, F. Santos, J. Spreer, C. Stump, "The EKR property for flag pure simplicial complexes without
         boundary", arXiv:1710.02518 (v2 Apr 2018; published 2020).
  [E]    D. Ellis, "Intersection problems in extremal combinatorics: theorems, techniques and questions old and new",
         arXiv:2107.06371 (2021), Section 5.4, Conjecture 5.20.
  [MPZZ] A. Molnar, C. Pohoata, M. Zheng, D. G. Zhu, "A Lovász–Kneser theorem for triangulations", arXiv:2510.27689 (Oct 2025).
  [MPZ]  A. Molnar, C. Pohoata, M. Zheng, "Kneser graphs of triangulations are Hamiltonian", arXiv:2604.21888 (Apr 2026).
  [LT]   I. Leader, T. S. Tan, "Some results on intersecting families of triangulations", arXiv:2610.39116 (29 Oct 2026).
  [CLL]  F. Chang, H. Liu, M. Liu, "A proof of Chvátal's conjecture via a sharp correlation inequality", arXiv:2609.19123 (Sep 2026).
         (Ellis–Filmus–Friedgut arXiv:2609.28404 gives another proof.) These are used by [LT] only for a special case.

WHAT REMAINS OPEN:
  - The full conjecture for every N >= 10: alpha(KG(T_N)) = C_{N-3}.
  - The uniqueness/strict-EKR version (Ellis's formulation: equality only for the ear-stars), N >= 10.
  - The ear-intersecting special case (every two triangulations share an ear). [LT] call this "the most interesting
    open problem apart from Kalai's conjecture".
  - Any upper bound better than a constant fraction of C_{N-2} for general intersecting families. Ellis (2021) says the
    trivial bound is about C_{N-2}/2, roughly twice the conjecture, and that he knows of no significant improvement.
    [LT] improve the bound only for ear-intersecting families.
  - The generalizations: Santos's flag-simplicial-polytope conjecture, OSSS Conj. 1.2–1.6 (pure flag complexes without
    boundary, flag pseudo-manifolds, generalized cluster complexes), in dimension >= 4.

BEST KNOWN BOUNDS / PARTIAL RESULTS (N = number of polygon vertices, T_N = C_{N-2} triangulations, conjectured max C_{N-3}):
  N=4  (2 triangulations, max 1):      trivial; also covered by OSSS Thm 1.7.
  N=5  (5, max 2):                     proved (OSSS Thm 1.7, dimension 1).
  N=6  (14, max 5):                    proved (OSSS Thm 1.7, dimension 2).
  N=7  (42, max 14):                   proved (OSSS Thm 1.7, dimension 3; the cluster complex of an N-gon has dimension N-4).
  N=8  (132, max 42):                  checked by computer only (OSSS: "computationally verified that for every n, m with
                                       n+m <= 8 and every irreducible root system of rank n-1, C(m,Phi) is pure-EKR";
                                       type A_{n-1}, m=1 is the (n+2)-gon, so this covers N <= 9). No code or data was
                                       published. OSSS add that the computations "suggest that the pure-EKR property ...
                                       might be strict".
  N=9  (429, max 132):                 checked by computer only (same OSSS sentence).
  N=10 (1430, max 429):                NOT VERIFIED in any source found. There is an unworked tracker issue
                                       (github.com/ndesmo/leaning issue #27) that targets exactly this case, with no results.
  All N, restricted versions:
   - OSSS Thm 1.10: if F is intersecting and every member contains a or b, where ab is an edge of the complex (two
     non-crossing diagonals), then |F| <= max(|star a|, |star b|) <= C_{N-3}.
   - LT Thm 1: if every two members share a diagonal from a fixed vertex, then |F| <= C_{N-3}.
   - LT Thm 5: the same holds for any fixed non-crossing set D of diagonals ("D-intersecting"). This follows from the
     2026 proof of Chvátal's/Kleitman's conjecture [CLL] together with LT Lemma 4 (monotone weighted cube).
   - LT Thm 2: if every two members share an ear from a fixed set of N-1 ears (all ears but one), then |F| <= C_{N-3}.
   - LT Thm 3: if every two members share an ear (ear-intersecting), then |F| <= T_{N-1}+T_{N-3} ~ (17/16) C_{N-3}.
   - Related but not implying the conjecture: chi(KG(T_N)) = N-2 [MPZZ]; KG(T_N) is Hamiltonian for N >= 5 [MPZ];
     KG(T_N) contains a clique of size floor(N/2) (zig-zag triangulations) [MPZZ]. MPZZ state the conjecture as their
     Conjecture 5.1 (Kalai–Meagher), alpha(KG(T_n)) = C_{n-3}, and say that the independence number is what motivated their work.

QUERIES RUN (2026-11-27):
  - Stack Exchange API: /questions/114646 (body), /answers, /comments, /linked [mathoverflow.net blocks WebFetch directly]
  - WebSearch: "intersecting families of triangulations convex polygon arXiv 2026"
  - WebSearch: "\"Lovász-Kneser theorem for triangulations\""
  - WebSearch: "Kalai Meagher conjecture intersecting triangulations computational verification"
  - WebSearch: "\"intersecting family of triangulations\" Kalai"
  - WebSearch: "Erdős–Ko–Rado triangulations polygon associahedron facets star independence number Kneser graph of triangulations"
  - WebSearch: "gilkalai.wordpress.com intersecting triangulations Meagher"
  - WebSearch: "OpenAI 700 mathematical papers intersecting triangulations Kalai conjecture" -> NOT RUN (session search budget exhausted)
  - Semantic Scholar API: forward citations of arXiv:1710.02518, 2510.27689, 2610.39116, 2604.21888
    (keyword search was rate-limited and failed)
  - arXiv listing search (WebFetch): "intersecting triangulations", "Kneser triangulations", "Erdős-Ko-Rado simplicial complex"
    (sorted newest first)
  - arXiv export API keyword queries: timed out / no response
  - Full-text reads (pdftotext): 2610.39116, 1710.02518, 2510.27689, 2604.21888, 2610.11426, 2107.06371, 2503.15608
  - gh/WebFetch: github.com/ndesmo/leaning/issues/27
  - WebFetch: Kalai blog posts 2026-02-03 ("Updates and plans V") and 2026-10-07 ("Sharing AI progress on mathematics")
  - WebFetch: arXiv abs 2609.19123

SOURCES CHECKED:
  - mathoverflow.net/q/114646 (via SE API): there is one answer (Robert Frost, 2017). It is only an observation that the
    ear diagonal maximizes the size of a single-diagonal star, not a proof. Comments: Grabowski suggests cluster mutation;
    Le Floch's counterexamples to Zaimi's polytope generalization; user35593 reformulates it as a clique problem;
    Santos states the flag-polytope conjecture; Stump points to OSSS. The question body (edited 2024-11-28) records
    Zaimi's conjecture, its refutation by Le Floch, Santos's conjecture and OSSS. Nobody reports a computation or a counterexample.
  - arXiv:1710.02518 (OSSS): proves the conjecture for dimension <= 3 (N <= 7) and Thm 1.10, and reports computer checks
    for N <= 9 (see above). Also shows that the 2-intersecting strict and 3-intersecting versions fail (heptagon, octagon examples).
  - arXiv:2107.06371 (Ellis survey, Sec 5.4): states the conjecture with "equality iff ear-star". He calls it "completely open"
    and says the trivial bound is about C_{n-2}/2.
  - arXiv:2510.27689 (MPZZ): chi(KG(T_n)) = n-2; Conjecture 5.1 is the Kalai–Meagher conjecture, stated as open.
  - arXiv:2604.21888 (MPZ): KG(T_n) is Hamiltonian; nothing on alpha.
  - arXiv:2610.11426 (Berendsohn–Cardinal–Iacono–Kozma, chromatic number of the associahedron): about the flip graph, not
    relevant to alpha(KG).
  - arXiv:2610.39116 (Leader–Tan, 29 Oct 2026): Theorems 1, 2, 3, 5 as above. Says the conjecture is open in full
    generality and that their compression methods cannot attack the full conjecture. No computations.
  - arXiv:2609.19123 (Chang–Liu–Liu): proves Chvátal's conjecture (and Kleitman's). It does NOT settle Kalai's
    conjecture, because the facet-weight cube for all diagonals is not monotone (LT explain this).
  - arXiv:2503.15608 (Bulavka–Woodroofe): about r-EKR for small r (Holroyd–Talbot type), cites OSSS. Not applicable,
    because the facets here have the full size N-3.
  - Semantic Scholar citing papers of OSSS: Civan–Deniz–Yetim 2024 (gated independence), Zhang–Li 2024 (k-wise
    L-intersecting families for complexes), Bulavka–Woodroofe, Ellis 2021, Wang 2021 (restricted intersecting families
    on simplicial complexes), Olarte–Santos–Spreer 2018 (Chvátal cases). None of them claims the triangulation case,
    judging by title and scope. The Zhang–Li and Wang full texts were NOT read.
  - Citing papers of MPZZ: only MPZ and Berendsohn et al. Citing papers of LT: none yet (posted 4 weeks ago).
  - gilkalai.wordpress.com 2026-02-03: "This conjecture is still open"; mentions MPZZ.
  - gilkalai.wordpress.com 2026-10-07 (OpenAI ~700 AI-generated math papers linked to Kalai's blog problems): the fetch
    summary found no mention of this problem. I could NOT check whether the OpenAI paper dump itself contains an
    attempt on this problem.
  - github.com/ndesmo/leaning/issues/27: open issue "compute the largest intersecting family for the 10-gon", no results.

NOTES:
  - Exact original statement [K]: T_n = triangulations of a convex n-gon by n-3 non-crossing diagonals (|T_n| = C_{n-2}).
    S ⊂ T_n with every two members sharing a diagonal (a common diagonal, not merely a common edge or triangle).
    Problem: show |S| <= |T_{n-1}| = C_{n-3}. Kalai states the bound only, with no extremal characterization.
    The extremal family (all triangulations containing a fixed EAR, i.e. a diagonal {i,i+2}) is made explicit in OSSS,
    Ellis and LT. A fixed non-ear diagonal d with k-gon and (n+2-k)-gon on its sides gives a star of size
    C_{k-2}C_{n-k}, which is strictly smaller. The "equality iff ear-star" (strict EKR) version is Ellis's strengthening.
  - Equivalent forms: independence number of the Kneser graph KG(T_n) is C_{n-3}; the associahedron's dual simplicial
    complex (cluster complex of type A_{n-3}) is pure-EKR.
  - The computer checks for N=8,9 are a single unsupported sentence in OSSS. N=9 (429 vertices) is small enough to
    re-check independently. N=10 means finding a maximum independent set in a 1430-vertex graph (or max clique in its
    complement) with dihedral symmetry of order 20. That looks feasible with a MIP or clique solver plus
    symmetry/clique-cover cuts, but it is not obviously trivial: lots of near-extremal families probably exist.
  - Constraint for any proof: fractional-chromatic or Hoffman-type arguments must give exactly C_{n-3}/C_{n-2} -> 1/4.
    Rotational averaging gives only about 1/2.
```
