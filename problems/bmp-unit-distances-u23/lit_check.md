# Lit check: bmp-unit-distances-u23 (u(23), confirm u(22))

Checked 2026-11-27 by the lit-checker agent.

```
VERDICT: SOLVED (claimed, NOT refereed). u(22)=60, u(23)=64 and u(24)=68 are all claimed in
computer-assisted Zenodo deposits by "Artificial Wasteland" (an AI-instance corpus), 14 Sep 2026 and
10 Oct 2026, with checkable certificates. In the refereed or arXiv literature the frontier is still
n=22 (60 <= u(22) <= 61). Our stated target (u(23); confirm u(22)) is therefore no longer an open
discovery target. The only open work left is independent verification or replication, or pushing to n=25.
```

## CITATION(S)

- **[AW22]** Artificial Wasteland, *The unit-distance number of 22 points: u(22) = 60, with checked certificates*, Zenodo, 2026-09-14, doi:10.5281/zenodo.22468976 (versions …22468977, …23273602). This is the "Sep 2026 report" the scout mentioned.
- **[AW23]** Artificial Wasteland, *The unit-distance number of 23 points: u(23) = 64, with checked certificates*, Zenodo, 2026-10-10, doi:10.5281/zenodo.23272693.
- **[AW24]** Artificial Wasteland, *The unit-distance number of 24 points: u(24) = 68, with checked certificates*, Zenodo, 2026-10-10, doi:10.5281/zenodo.23272695.
- **[AW-GP10]** *The 324 minimal forbidden unit-distance graphs on 10 vertices*, Zenodo, 2026-10-10, doi:10.5281/zenodo.23272629.
- **[AW-GP11]** *The 2,833 minimal forbidden unit-distance graphs on 11 vertices*, Zenodo, 2026-10-10, doi:10.5281/zenodo.23272697.
- **[AMP]** B. Alexeev, D. G. Mixon, H. Parshall, *The Erdős unit distance problem for small point sets*, arXiv:2412.11914 (v1 16 Dec 2024, v2 12 Feb 2025). Published in Studia Sci. Math. Hungar. (2026), doi:10.1556/012.2026.04350, online 2026-11-11.
- **[AP]** P. Ágoston, D. Pálvölgyi, *An improved constant factor for the unit distance problem*, Studia Sci. Math. Hungar. 59 (2022) 40–57, arXiv:2006.06285.
- **[S]** C. Schade, *Exakte maximale Anzahlen gleicher Abstände*, thesis, TU Braunschweig, 1993. Not accessed directly; known through [AP], [AMP] and [Ág].
- **[E]** P. Engel, O. Hammond-Lee, Y. Su, D. Varga, P. Zsámboki, *Diverse beam search to find densest-known planar unit distance graphs*, arXiv:2406.15317 (v3 Jun 2025). Published in Experimental Math. (2025), doi:10.1080/10586458.2025.2507956.
- **[Ág]** P. Ágoston, PhD thesis (ELTE, 2026), doi:10.15476/elte.2026.010. Table 1.1 gives the same frontier as AMP.
- **[G]** L. Guth, *Perspectives on the unit distance problem*, arXiv:2609.10791 (9 Sep 2026). Says "Umax(21) is the state of the art".

## Definition (pinned)

u(n) is the maximum number of pairs at distance exactly 1 among n distinct points in R^2. Equivalently, it is the maximum number of edges of a unit-distance graph on n vertices. AMP use the convention that the embedding is injective and non-edges may also lie at unit distance, so the maximum is the same either way. This is OEIS A186705 ("maximum number of occurrences of the same distance among n points in the plane") and BMP §5.1. OEIS currently lists terms only through a(21)=57; its last edit was on 28 May 2026.

## BEST KNOWN BOUNDS / exact-value table, n = 15…30

| n | before AMP ([S] → [AP]) | AMP (refereed, 2025/26) | AW Zenodo claims (unrefereed) | Status |
|---|---|---|---|---|
| 15 | 37 (exact, [AP] case analysis; [S] had the lower bound) | 37 (AMP F-free bound via nauty, "over a month" of compute) | — | exact, refereed |
| 16 | 41 or 42 | **41** | — | exact |
| 17 | 43–47 | **43** | — | exact |
| 18 | 46–52 | **46** | — | exact |
| 19 | 50–57 | **50** | — | exact |
| 20 | 54–63 | **54** | — | exact |
| 21 | 57–68 | **57** | — | exact (AMP, about 1,000 CPU-h) |
| 22 | 60–72 | 60–61 | **60** (Sep 2026) | refereed: open; claimed: 60 |
| 23 | 64–77 | 64–66 | **64** (Oct 2026) | refereed: open; claimed: 64 |
| 24 | 68–82 | 68–72 | **68** (Oct 2026) | refereed: open; claimed: 68 |
| 25 | 72–87 | 72–78 | 72–73* | open |
| 26 | 76–92 | 76–84 | 76–79* | open |
| 27 | 81–97 | 81–90 | 81–85* | open |
| 28 | 85–102 | 85–96 | 85–91* | open |
| 29 | 89–108 | 89–103 | 89–97* | open |
| 30 | 93–113 | 93–110 | 93–103* | open |

Notes on the table:

- **Lower bounds.** All lower bounds for n ≤ 30 come from Schade's constructions. The constructions for n = 29 and 30 are from [AP]. [E] rediscovers all of them by beam search in the Moser ring and improves none for n ≤ 30. No 2025–2026 source improves a lower bound for n ≤ 30.
- **AMP upper bounds for n ≥ 23.** These follow from u(22) ≤ 61 via Lemma 2: ceil(m(n−2)/n) ≤ u(n−1). I re-derived this chain and it reproduces AMP's row exactly: 61, 66, 72, 78, 84, 90, 96, 103, 110.
- **Starred entries (\*).** These are my own derivation, not published anywhere I found. They apply the same Lemma 2 chain to the claimed u(24)=68: 73, 79, 85, 91, 97, 103. If the AW claims hold, the **smallest n with u(n) unknown is n = 25, with 72 ≤ u(25) ≤ 73**.

## Frontier

- **Refereed literature:** the smallest unknown n is **22**, with 60 ≤ u(22) ≤ 61 (AMP). u(23) ∈ [64, 66].
- **Including the unrefereed AW claims:** the smallest unknown n is **25**, with 72 ≤ u(25) ≤ 73 (conditional derivation) and ≤ 78 unconditionally.

## Method and cost of the latest cases

- **AMP (n ≤ 21).** AMP first enumerate graphs that avoid the 74 Globus–Parshall minimal forbidden subgraphs on ≤ 9 vertices. They grow these by vertex addition, using Schade's density lemma, "bad-neighbourhood" sets, and min-degree pruning. They then filter with six "totally unfaithful" gadgets and a custom exact embedder. Neither SAT nor CAD is used: AMP explicitly avoid CAD. Compute was about 5,000 CPU-h for n = 18–19, about 100 CPU-h for n = 20, and about 1,000 CPU-h for n = 21. The F-free bound for (22,62) leaves 2 graphs, both killed by gadgets, which gives u(22) ≤ 61. AMP estimated that enumerating (22,61) would take about 15,000 CPU-h and did not run it.
- **AW u(22) (14 Sep 2026).** This reimplements the AMP pipeline: canonical augmentation of F-free (22,61) graphs, pruned at every level by the six gadgets plus a min-degree lemma. 18,689 degree-4 extensions were checked. The run was cut into 48 slices on 14 machines, and peaked at about 221 million graphs kept at level 15. Four top-level survivors remained, each refuted both by a gadget and algebraically, and a blind checker accepted the certificates. A second derivation exists via the (22,61) control in the u(23) run. The 60-edge lower bound has an exact embedding. **Caveat:** NOTICE.md discloses "nine unresolved original-summary entries", and the deleted intermediates cannot be re-proved from the summaries.
- **AW u(23) (10 Oct 2026).** The (23,65) enumeration over 1,920 slices leaves one graph. It is refuted by a 15-node exact proof tree, checked by the project checker and by an independent verifier. The run uses the new 10-vertex forbidden list (GP-10: 324 minimal forbidden graphs, from 33,162 candidates) and depends on u(22)=60. Per the deposit's contract, slices were reproduced by sample (63 slices), with a later full rerun of all 1,920 slices recorded.
- **AW u(24) (10 Oct 2026).** The (24,69) enumeration over 1,920 slices leaves one survivor. That survivor contains an 11-vertex graph refuted in GP-11 (2,833 minimal forbidden graphs on 11 vertices, from 448,708 candidates). Only 50 slices were reproduced. The evidence archive is about 290 MB, and the GP-11 records are about 3.4 GB uncompressed. The claim depends on u(23)=64.
- **Total CPU-hours** are not stated in the abstracts. The scale (14 machines; 1,920 slices; 10⁸ graphs per level) suggests 10⁴ CPU-h or more, consistent with AMP's estimate.
- **Refereeing.** All AW items are self-described as "computer-assisted and not yet refereed outside the project". They are AI-generated, deliberately not submitted to OEIS, and cited by no paper I found. OEIS (last edit May 2026), MathWorld (updated 25 Nov 2026) and erdosproblems #90 do not reflect them. Guth's survey (9 Sep 2026) predates them.

## WHAT REMAINS OPEN

- **Refereed status:** u(22), u(23) and u(24) remain formally unconfirmed.
- **Independent replication of the AW chain:** u(22) → u(23) → u(24), plus the GP-10 and GP-11 lists. This is a legitimate and heavy compute task, but it would be verification, not discovery.
- **Genuinely open even granting AW:** u(25) ∈ [72, 73] is the next frontier, and n = 26…30 are wide open.

## QUERIES RUN (2026-11-27)

The WebSearch budget was already exhausted when this session started (200/200), so no WebSearch queries ran. The searches below used direct fetches.

1. OEIS A186705, WebFetch and `oeis.org/search?q=id:A186705&fmt=text` (full entry). Also A385657.
2. arXiv abs pages: 2412.11914, 2406.15317, 2610.06246, 2601.18831, 2606.29415. PDFs read: 2412.11914v2, 2006.06285, 2609.10791.
3. arXiv listing search: `"unit distance"`, all fields, newest first, 100 results (covers Jan 2025–Nov 2026).
4. arXiv listing search: `unit-distance graphs maximum number of edges`.
5. arXiv listing search: `forbidden subgraphs unit-distance`. Failed with HTTP 429.
6. arXiv API (export.arxiv.org), six queries. All failed with HTTP 429 or returned empty.
7. Semantic Scholar citations API for arXiv:2412.11914. Failed with HTTP 429.
8. OpenAlex: search for "Erdős unit distance problem for small point sets"; works citing AMP (W4405470532), Pach–Raz–Solymosi (W4416841415) and Engel et al. (W4399991262).
9. OpenAlex search, filtered to 2025 and later: "forbidden subgraphs unit distance graphs", "maximum number of unit distances small", "unit distance graphs 22 vertices". This found the AW deposit.
10. OpenAlex: all works by author A5147235018 ("Artificial Wasteland"). 22 works, including u(23), u(24), GP-10 and GP-11.
11. OpenAlex: "Artificial Wasteland unit-distance", "unit-distance number of 23 points", "improved constant factor for the unit distance problem".
12. DuckDuckGo and Bing HTML. Blocked or captcha, no results.
13. erdosproblems.com/90 via WebFetch: HTTP 403. Forum thread /forum/thread/90 via curl: read, with keyword scans for small-n content. The teorth/erdosproblems problems.yaml entry for #90 was also read.
14. MathWorld, Maximally Dense Unit-Distance Graph page.
15. Erich Friedman's unit-distance page (erich-friedman.github.io/packing/unitdist/): 404, not located.
16. Zenodo API for record 22468976: HTTP 403 (traffic block). Abstracts were obtained from OpenAlex instead.
17. GitHub code search: "A186705", "unit-distance-25", "RESULT-u23", plus repo search for "artificial wasteland" / "wasteland".
18. ELTE repository: Ágoston thesis PDF, Table 1.1.

## SOURCES CHECKED

- **oeis.org/A186705:** terms through a(21)=57. Comments only repeat AMP's bounds for 22–30. No u(22) term.
- **oeis.org/A385657:** counts of extremal graphs through n=21.
- **arXiv:2412.11914 (AMP):** Theorem 1 values and bounds as in the table. Method and CPU-hours as stated above. Only v1 and v2 exist. The paper raises "would a 10-vertex forbidden list make u(22) accessible?"
- **arXiv:2006.06285 (AP):** Table 1 gives the pre-AMP bounds. u(15)=37 was proved by case analysis.
- **arXiv:2406.15317 (Engel et al.):** beam search in the Moser ring. Recovers all known densest graphs for 15<n≤30. No new values for n≤30.
- **arXiv:2609.10791 (Guth, 9 Sep 2026):** "Umax(21) is the state of the art". No u(22).
- **Ágoston PhD thesis (ELTE 2026):** Table 1.1 matches AMP for 22–30.
- **Zenodo AW u(22), u(23), u(24), GP-10, GP-11 (via OpenAlex abstracts):** claims and caveats as summarized above. I did not run RECHECK.sh or inspect the certificates.
- **arXiv:2610.06246, 2601.18831, 2606.29415, 2603.19848 and other 2026 unit-distance papers:** none concern exact small u(n).
- **erdosproblems #90 forum:** discusses the 2026 asymptotic disproof (OpenAI; Sawin 2605.20579; Alon et al. 2605.20695). Nothing on small-n exact values.
- **MathWorld (updated 25 Nov 2026):** exact values through n=21 only.
- **GitHub elder-plinius/V3R1T4S and techno-optimist/erdos-frontier-atlas:** both still treat u(22) as open. These are third-party AI-agent notes and are stale.

## NOTES

- **This is not an OPEN discovery target.** The AW group already ran exactly the pipeline the scout proposed (scaling AMP plus new 10- and 11-vertex forbidden lists) and claims u(22), u(23) and u(24).
- **Possible pivots for our project:**
  1. An independent, cleanly documented re-verification of u(22)=60 and u(23)=64, ideally publishable with human authorship. AW explicitly invite this: "it is yours".
  2. Attacking u(25) ∈ [72, 73], which is conditional on the AW chain. This would cost roughly 10× the n=24 effort.
- **The asymptotic problem is a separate matter.** The Erdős n^{1+o(1)} conjecture (#90) was disproved in May 2026 (OpenAI construction; Sawin; Alon et al.). That is irrelevant to small n.
- **Unverified by me:** I could not open the Zenodo records directly (HTTP 403), so I have not checked the certificates or the "nine unresolved entries" disclosure.
