# Literature check: Kourovka 20.21 (Verret), are A_4 and C_12 "compatible"?

Checked 2026-11-27.

```
VERDICT: OPEN (confidence high)

CITATION(S):
- Kourovka Notebook No. 21, arXiv:1401.0300v50 (2 Nov 2026), Problem 20.21 (G. Verret), submitted by M. Conder.
  Read from the arXiv source (21tkt.tex, l.12774-12778). No solution mark, no comment/answer block.
  Verret is listed in the author index only for 20.21.
- Z. Ding, G. Verret, "Some necessary conditions for compatibility of groups", arXiv:2501.08529,
  J. Group Theory (2025), doi:10.1515/jgth-2025-0013. Intro: "whether A_4 and C_12 are compatible
  remains an open question [Kourovka 20.21]".
- Z. Ding, G. Verret, "Some new compatible groups", arXiv:2509.17330 (Sep 2025), J. Algebra (2026),
  doi:10.1016/j.jalgebra.2026.02.016. Intro: "The smallest currently open case is whether A_4 and
  C_12 are compatible [Kourovka 20.21]". It also states the conjecture that two groups are compatible
  iff they have compatible NORMAL series.
- M. Giudici, S. P. Glasby, C. H. Li, G. Verret, "Arc-transitive digraphs with quasiprimitive local
  actions", JPAA 223 (2019) 1217-1226, arXiv:1610.06222. Origin of the notion: Cor. 3.5 says regular
  permutation groups L_-, L_+ are compatible iff some finite H has isomorphic normal subgroups with
  quotients L_-, L_+.
- G. Verret, answer on MSE q/4295186 (Nov 2021): "the smallest pair of which I cannot determine the
  status is A_4 and C_12. I believe they are not compatible, but cannot prove it. (I asked about it
  once on the Group Pub Forum, which did not resolve the issue.)"

WHAT REMAINS OPEN: the whole question, i.e. whether A_4 and C_12 are compatible. The expected
answer is NO. Under the Ding-Verret conjecture they are not compatible: A_4 and C_12 have compatible
SUBNORMAL series (C2,C2,C3 in both) but NOT compatible NORMAL series. The only normal series of A_4
are 1<V_4<A_4 and 1<A_4, and V_4 is never a section of C_12. So the problem is the smallest test case
of that conjecture.

BEST KNOWN BOUNDS/PARTIAL RESULTS:
- Necessary conditions: Sims' lemma (Quirin 1971, Lemma 4.1): compatible groups have a common
  nontrivial quotient. Consequences: compatible subnormal series (Ding-Verret 2025, Cor. 4.4), which
  rules out A_4 vs D_6 (MO q/425920, MSE q/4295186). For groups with no abelian composition factors,
  compatible normal series are also needed (Ding-Verret 2025, Thm 5.6), but this does not apply because
  A_4 and C_12 are solvable.
- Sufficient conditions: compatible normal series plus extra hypotheses (Ding-Verret 2025/26). Nilpotent
  groups of equal order are compatible, groups of equal squarefree order are compatible, and an
  elementary abelian p-group is compatible with every group of its order (GGLV 2019). None of these
  covers A_4 vs C_12.
- No published nonexistence proof and no published bound on the order of a witness. No reported
  computational search found (the papers mention no Magma/GAP search). Verret and Conder very likely
  did unpublished small-order searches.
- Our own sanity search (this lit-check; see Notes): no witness among groups of order 48d with
  d <= 19 except order 768. That is every order <= 912 that a witness could have, except 768.

QUERIES RUN (2026-11-27):
- WebSearch: "Verret isomorphic normal subgroups index 12 quotient C_12 A_4 Kourovka 20.21"
  -> NOT PERFORMED (session web-search budget exhausted)
- WebSearch: "isomorphic normal subgroups" "non-isomorphic quotients" ... -> NOT PERFORMED (same)
- arXiv e-print download 1401.0300 (latest = v50), grep "20.21", "Verret", "isomorphic normal subgroup"
- arXiv API: all:"isomorphic normal subgroups" -> 2501.08529, 2509.17330
- arXiv API: au:Verret (sorted by date, 100 results) -> full list scanned through Oct 2026
- arXiv API: all:"compatible groups"; au:"Ding Zhaochen"; abs:compatibility AND abs:"isomorphic normal
  subgroups"; all:"paired subconstituents"; abs:"compatibility problem" AND cat:math.GR
- arXiv title search: "Arc-transitive digraphs with quasiprimitive local actions" -> 1610.06222
- Semantic Scholar API: forward citations of arXiv:2501.08529, arXiv:2509.17330, arXiv:1610.06222,
  DOI:10.1016/j.jalgebra.2026.02.016, DOI:10.1515/jgth-2025-0013. One keyword search got HTTP 429.
- StackExchange API (MO and MSE): "isomorphic normal subgroups quotients", "compatible groups A4 C12",
  "isomorphic normal subgroups non-isomorphic quotients". Fetched answers and comments of MSE 4295186,
  MO 425920, MSE 5003077, MO 163306.
- WebFetch mathoverflow.net search -> blocked (tool cannot fetch MO), so used the SE API instead.
- Not accessed: Google Scholar, zbMATH, Group Pub Forum archive (Verret's post there not located).

SOURCES CHECKED:
- arxiv.org/abs/1401.0300 (v50 source): 20.21 is unsolved, attributed to Verret and submitted by Conder.
  No comments.
- arxiv.org/abs/2501.08529 (Ding-Verret, JGT 2025): calls 20.21 open. Its necessary conditions do not
  settle it. Cited only by 2509.17330.
- arxiv.org/abs/2509.17330 (Ding-Verret, J. Algebra 2026): "smallest currently open case". States the
  conjecture compatible <=> compatible normal series. No forward citations yet (S2).
- arxiv.org/abs/1610.06222 (GGLV, JPAA 2019): origin of the problem. Cited by the two Ding-Verret papers
  and 2012.13747 (Saxl graphs, unrelated).
- arXiv 2611.21555 (Ding, Nov 2026, regular subgroups of wreath products): API returned no abstract.
  The title suggests it is unrelated, but it was NOT verified.
- math.stackexchange.com/q/4295186: Verret answer (+8), A_4/C_12 is the smallest unknown case and he
  believes the answer is no. Also an answer (+27) giving the Sims-type subnormal-series proof.
- mathoverflow.net/q/425920: A_4 vs D_6 is impossible (minimal-counterexample argument, Agol).
  Does not touch C_12.
- math.stackexchange.com/q/5003077: irrelevant (automorphism-induced case).
- mathoverflow.net/q/163306: index-4 2-group example. Irrelevant to A_4/C_12.
- No AI-assisted claims found (did not search the web specifically; arXiv/SE show none).

NOTES:
- Terminology: the literature name is "compatible groups" / "compatibility problem". Search under
  that name, not "isomorphic normal subgroups".
- Structural reduction, useful for any search. Let D = K ∩ L. G/D is a subdirect product of A_4 x C_12.
  The only common quotients of A_4 and C_12 are 1 and C_3, so G/D ≅ A_4 x C_12 (order 144) or the
  fibre product over C_3, which is ≅ A_4 x C_4 (order 48). In both cases G has a normal D with
  G/D ->> A_4 x C_4, and |G| = 48|D|. In a minimal witness, Sims' argument forces KL to have index 3,
  so G/D ≅ A_4 x C_4 with K/D = 1 x C_4 and L/D = V_4 x 1. So K = D.C_4 ≅ L = D.V_4, inside a group
  with quotient A_4 x C_4.
- Sanity GAP search (compute/litcheck_search.g, output compute/litcheck_search.out). Over all SmallGroups
  of order 48d, d = 1..19, d != 16, it filtered by the abelianisation and took the kernels of all
  epimorphisms onto A_4 and onto C_12, comparing them by IdGroup. Zero witnesses. It hit the 40-minute
  timeout at order 960 (11394 groups). Orders 768 (1,090,235 groups), 960, 1152 (157,877) and 1536
  (408M groups, infeasible) are untested.
- Tractability: a brute-force SmallGroups sweep to 2000 is feasible except 1536 (and slow at 768/1152).
  But it is almost certainly not decisive. The experts expect NO, and both the subnormal-series test
  and abelian-quotient tests pass, so small witnesses are not ruled out by theory but also not
  expected. A "yes" would need a new construction (e.g. inverse-limit/wreath "mixed group" methods of
  2509.17330, which explicitly fail without compatible normal series). A "no" needs a new necessary
  condition for solvable groups, i.e. new theory. T should be low (~0.15-0.25). A computer sweep is only
  cheap evidence. A smarter search (fix D small, enumerate extensions of D by A_4 x C_4 via
  cohomology/ANUPQ for 2-parts) could push to |D| ~ 64-128 but still only gives evidence.
```
