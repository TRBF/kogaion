# Novelty re-check: Meunier s-stable Kneser (AimPL 8.1)
Date: 2026-11-27. Mode: novelty re-check of claimed items (1)-(3) in compute/report.md.

## VERDICTS PER ITEM

### (1a) chi(KG_3(15,4)) = 6 and chi(KG_3(16,4)) = 7: KNOWN INFORMALLY (not in the literature)
- Meunier, JCTA 2011, published version (author PDF via Wayback; the arXiv v1 does NOT have this) checked Conjecture 2 with r=2, s=3 by computer (lpsolve) for: k=2, n<=9; k=3, n<=11; k=4, n<=14. It also covers s=4 (k=2 n<=10, k=3 n<=13, k=4 n<=17) and some hypergraph cases. So (3,4,14) is Meunier's, and n=15,16,17 are NOT in his check. Jonsson's paraphrase "n <= 2k+5" is wrong or garbled. The real list is above.
- CPZ arXiv:2607.12912: SAT (CaDiCaL) only for s=3, k=3, 9<=n<=14.
- GitHub maximilianbehr/OpenTorus, examples/stable-kneser-chromatic (status audit dated 2026-08-17, commits 2026-08-19), reports "creation-time SAT computation (CaDiCaL ...; recompute, do not cite)". Listed as agreeing with n-3k+3: KG_3(14,4)=5, (15,4)=6, (16,4)=7, (17,5)=5, (18,5)=6, (20,6)=5, (21,6)=6, (23,7)=5, (24,7)=6, (26,8)=5, (29,9)=5, (19,5)=7. It states "KG_3(17,4) ... did not finish in 15 min".
- Conclusion: (3,4,15) and (3,4,16) have already been claimed publicly, but without certificates and in a non-citable form. Our DRAT-checked proofs are a certified version. Priority for these two belongs to neither us nor the literature. Do not present them as "first".
### (1b) chi(KG_3(17,4)) = 8: NEW (no prior claim found; OpenTorus explicitly failed on it)
### (1c) odd s>=5 instances ((5,3,17),(5,3,22),(7,3,23),(7,3,30),(9,3,29),(9,3,38),(11,3,35),(5,4,22/24/25),(5,5,27/29),(5,6,32/34),(7,4,30),(9,4,38),(11,4,46)): NEW
- Meunier's computer checks cover only s in {3,4} for graphs. CPZ covers only s=3. OpenTorus covers only s=3.
- No computations for s>=5 graphs were found anywhere.
- Caveat: whether each instance was actually open depends on Jonsson's unrefereed threshold. CPZ paraphrase it as n >= 2s(k-1)+2, and under that paraphrase (5,3,22) (threshold 22) and (7,3,30) (threshold 30) would already be "known". The lit_check residual list is derived from the literal Thm 1.3 / Cor 1.6. State which reading is used.
### (1d) n = sk+2 family, s in {5,...,13} odd, k in {3,...,6}: NEW
- n = sk+2 is not covered by Jonsson Thm 1.3, since (tn mod s)(k-1) < d fails. It is also not covered by CPZ (s=3 only), DMM (k=2) or Daneshpajouh-Osztenyi (vector s with s_k in {1,2}).
- For s=3, k=4 it is Meunier's (14,4). For s=3, k=5..9, n=3k+2 it is the OpenTorus informal list.

### (2) Star-removal lemma + counting c*h < |V|: KNOWN TECHNIQUE (CPZ Lemma 4.1); our general-s inductive version is ROUTINE
- CPZ Lemma 4.1 (s=3) is exactly this dichotomy:
  - Case 1: some colour class is a star at j. Remove it; the remaining sets contain KG(n-1,k) of (3,...,3,2)-stable sets, which has chi = n-1-3k+3 by Daneshpajouh-Osztenyi Thm (arXiv:1904.08219). Contradiction.
  - Case 2: all classes are non-stars. Then |V| < c * (HM bound). Contradiction.
- Our lemma replaces D-O by the inductive hypothesis at n-1 (order-preserving embedding Z_{n-1} -> Z_n \ {i}). That gives a version valid for every s, but conditional on the n-1 case, with chains started at n = sk or sk+1.
- This is a one-line modification. D-O only cover last gap s_k in {1,2}, which is why CPZ is restricted to s=3 there.
- The chaining-in-n use (sk -> sk+1 -> ... with exact h computed per n) is not in CPZ. CPZ use the lemma only for asymptotic n plus SAT. It is a natural combination, not a new idea.
- The quantity h_s(n,k) (max non-star intersecting family of s-stable k-sets) IS EXACTLY CPZ's "Hilton-Milner theorem for s-stable k-uniform families". CPZ pose it as open for general s, k.
### (3) h_s(sk+2,k) = C(k+1,2) - 1 (independent of s), and stabilisation for n = sk+e: NEW (conjecture/data); plausibly elementary
- Known HM-type results for s-stable sets:
  - CPZ Thm 1.10: k=3, n >= 4s+3: h = 3n - 10s + 2, tight, with extremal families F_s(X) and G_s(x,Y).
  - CPZ Thm 1.11: s=3, k>=4, n>=k^3: a non-tight bound.
  - Nothing else found: no HM for separated sets (Talbot 2003 / Borg-Feghali 2020 are EKR only), and the Holroyd-Talbot survey arXiv:2501.16144 has no HM for cycle powers.
  - Frankl-Liu-Wang-Yang (DAM 2024) "Non-trivial t-intersecting separated families" uses a different notion (transversal "separated"). Not relevant.
- n = sk+2 is far below CPZ's range (n >= 4s+3 for k=3), so the formula is not covered.
- Consistency check of our data against CPZ Thm 1.10: s=3, k=3, n=15,16 give 17 and 20, matching 3n-10s+2. It also matches at n=14 (14), s=5 n=19..22 (9, 12, 15, 18) and s=7 n=30 (22), all below CPZ's threshold. The formula fails at s=5 n=18 (7 vs 6) and n=17 (5 vs 3), as expected near sk.
- Remark: at n=sk+2 every vertex has gap-slack 2 (one gap s+2 or two gaps s+1). So the structure is rigid, and an elementary proof of C(k+1,2)-1 is likely. Treat it as NEW but probably ROUTINE once proved.
- The corollary "counting proves Meunier at n=sk+2 when 2s > k^2-k-4" (given Meunier's n=sk+1) would be a NEW theorem-level statement for infinitely many (s,k), once h is proved.

## Side finding
- Zenodo 10.5281/zenodo.24536119 (2026-11-25, AI-assisted, unrefereed), "Chromatic tightness of G-stable Kneser graphs for k=3".
  - It concerns the AHKS question chi = n-2k+2. It is not Meunier's target n-sk+s, so it is not relevant to the claims.
  - It uses the same "Hilton-Milner reduction" plus star-restricted colourings technique. That further supports item (2) being a standard technique.
- AimPL 8.1 status note is stale: it lists Lovasz, Schrijver, Jonsson and Chen only, with no remarks.

## QUERIES RUN (all 2026-11-27)
- curl arxiv.org/pdf/2607.12912 + pdftotext; grep hilton/milner/star/induct/SAT (read sections 1, 4, 5 and App. 2)
- WebSearch: Hilton-Milner theorem s-stable sets intersecting family non-trivial separated sets
- WebSearch: Daneshpajouh Osztenyi chromatic number stable Kneser graph vector s-stable
- arXiv API id_list=1904.08219,0912.4748,2003.08255 (abstracts)
- curl arxiv.org/pdf/0912.4748 (v1) + grep computer
- WebSearch: Meunier "The chromatic number of almost stable Kneser hypergraphs" pdf hal
- curl cermics.enpc.fr/~meuniefr/StableKneserHypergraphs.pdf (failed, empty); Wayback id_ copy (succeeded, 6 pp, published-version text with Conjecture 2 + computer list)
- Wayback Jonsson manuscript (stablekneser.pdf, snapshot 20250401) + read Thm 1.3, Cor 1.6, Section 2
- WebSearch: "stable Kneser" chromatic number SAT solver computation 3-stable k=4
- WebSearch: non-trivial intersecting families of separated sets cycle Hilton-Milner Talbot Kupavskii Frankl
- WebSearch: Meunier conjecture s-stable Kneser graph 2026 arXiv odd s new cases
- arXiv API: all:"stable Kneser" sorted by date (12 newest); abs:"Hilton-Milner" AND (stable OR separated OR cyclic)
- WebSearch: Hilton-Milner type theorem independent sets powers of cycles ... Holroyd Talbot non-trivial
- Semantic Scholar API: citations of arXiv:2607.12912 (none) and of arXiv:1904.08219 (only DMM)
- curl+grep arXiv 2501.16144 (Holroyd-Talbot survey) and 2503.15608 (strict EKR for complexes, HM Thm 1.5); arXiv 2511.18785 (HM for union of cliques)
- WebSearch (budget exhausted, not performed): "Hilton-Milner" "separated sets" OR cycle power
- zbMATH Open API: "Hilton-Milner separated sets" (no results / API error), "stable Kneser chromatic" (20 hits reviewed), "non-trivial intersecting separated" (1 hit: Frankl-Liu-Wang-Yang 2024)
- Crossref + OpenAlex for 10.1016/j.dam.2023.09.011 (abstract); ScienceDirect fetch 403
- arXiv API: ti:separated AND ti:intersecting; abs:separated AND abs:Hilton
- curl aimpl.org/albertson/8/
- gh search repos "stable kneser", "kneser chromatic SAT"; gh search code "stable Kneser"; read OpenTorus README + driver script + commit log
- arXiv API: Kaiser-Stehlik "Colouring quadrangulations of projective spaces"; au:Alishahi stable Kneser
- OpenAlex: CPZ cited_by (0); works search "stable Kneser" from 2026-07-01; "Chromatic Tightness of G-Stable Kneser Graphs"; arXiv API 2610.17884 abstract

## SOURCES CHECKED
- arXiv:2607.12912 (CPZ): Lemma 4.1 = star/non-star dichotomy plus counting (s=3, star case via D-O); HM Thm 1.10 (k=3, tight, n>=4s+3) and 1.11 (s=3, non-tight, n>=k^3); general s-stable HM stated as open; SAT only for s=3, k=3, n<=14.
- Meunier JCTA 2011 (Wayback copy of the author PDF): Conjecture 2 plus computer checks for (r=2, s=3): k=2 n<=9, k=3 n<=11, k=4 n<=14; s=4: k=2 n<=10, k=3 n<=13, k=4 n<=17.
- arXiv:0912.4748 v1: only hypergraph (r=s) checks; no Conjecture 2.
- Jonsson 2012 manuscript (Wayback): Thm 1.3 is a fractional averaging over n rotated sparse subsets S_g (n chi(SG^t_d) <= d chi(SG^s_n)). It is NOT a star-removal or HM argument.
- arXiv:1904.08219 (Daneshpajouh-Osztenyi): chi for vector-stable with s_k in {1,2}; gives the 3-stable off-by-one bound. Used in CPZ Case 1.
- arXiv:2003.08255 (DMM): k=2 only.
- arXiv:1310.5875 (Kaiser-Stehlik): projective quadrangulations / Schrijver graphs (s=2). Not relevant.
- arXiv:1302.5394, 1612.07462 (Alishahi et al.): hypergraph / circular chromatic. Not relevant to items 1-3 (abstracts only).
- arXiv:2501.16144 (Holroyd-Talbot survey): Talbot EKR for cycle powers; no HM for cycle powers.
- arXiv:2503.15608: HM-type Thm 1.5 for complexes shifted with respect to an initial set. Not applicable to the cyclic s-stable complex (no shiftedness).
- Frankl-Liu-Wang-Yang DAM 342 (2024): different "separated" notion. Not relevant.
- arXiv:2610.17884 (AHKS) and Zenodo 24536119: G-stable tightness (target n-2k+2). Same technique family; not Meunier.
- GitHub maximilianbehr/OpenTorus: informal SAT values for (3,4,15) and (3,4,16) plus s=3 k=5..9 instances; (3,4,17) failed. Not certified, "do not cite".
- GitHub elder-plinius/V3R1T4S: lists the problem as open; no results.
- aimpl.org/albertson/8: stale note, no remarks.
- NOT accessed: Google Scholar (no access), ScienceDirect full texts (403), P.-A. Chen JGT 2015 full text.

## NOTES
- Correct the lit_check: Meunier's published computer list for s=3, k=4 is n<=14 (and k=3 n<=11, plus s=4 cases). Jonsson's "n<=2k+5" is garbled.
- Any writeup must cite CPZ Lemma 4.1 as the origin of the star/non-star plus counting scheme, and OpenTorus for the informal (3,4,15/16) values.
