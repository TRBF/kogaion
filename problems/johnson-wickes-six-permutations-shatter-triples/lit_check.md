# Lit check: johnson-wickes-six-permutations-shatter-triples

VERDICT: PARTIALLY SOLVED. The limit is now pinned to [0.49568, 0.5], following Černá–Kielak–Volec (EUROCOMB'25) and a 2026 Zenodo note. The exact limit and the exact values of f(n) are still formally open. As a target for us this is effectively closed, because flag-algebra specialists are actively working on the last 0.43% gap. Confidence: med-high. I verified the CKV construction data independently. I have NOT seen the CKV flag-algebra upper bound of 1/2 first-hand; I have it only as quoted in the Zenodo note.

## Exact statement (pinned from the BCC30 source, arXiv:2409.07216, Problem 14 "Permutations shattering many triples")
- Presented by Robert Johnson; originators J. Robert Johnson and Belinda Wickes.
- "A family P of permutations from S_n *shatters* a k-set X ⊂ [n] if the elements of X appear in each of the k! possible orders in permutations from P."
- **Problem: "What is the largest number of triples from [n] which can be shattered by a family of 6 permutations?"**
- f(n) is this maximum. f(n)/C(n,3) is non-increasing (by an averaging argument), and BCC30 states 17/42 ≤ lim f(n)/C(n,3) ≤ 47/60.
- In the source paper's notation (Johnson–Wickes, "Shattering k-sets with permutations", Order 41 (2024) 419–436, arXiv:2112.01946) this is F_3(n,6) = f(n)/C(n,3). It is the first case of their Question "what is lim_n F_k(n,m)?", stated there as "What is lim F_3(n,6)?".

## CITATION(S)
- J. R. Johnson, B. Wickes, Shattering k-sets with permutations, Order 41 (2024) 419–436, doi:10.1007/s11083-023-09637-7, arXiv:2112.01946. This is the source and gives 17/42 ≤ c ≤ 11/14, sharpened by rounding to 47/60 for n ≥ 10.
- P. Cameron (ed.), Problems from BCC30, arXiv:2409.07216, Problem 14.
- **D. Černá, B. Kielak, J. Volec, "On shattering triples with six permutations", Proc. EUROCOMB'25 (Budapest, Rényi Institute, 2025), pp. 245–249.** As cited by Carptopus, this gives **482/975 ≤ c ≤ 1/2**. The upper bound uses flag algebras. The lower bound iterates a 26-point template of 6 permutations that shatters 1446 of the C(26,3) = 2600 triples (their Table 2).
- Carptopus (pseudonymous, written with OpenAI Codex help), "Weighted Recursive Constructions for Shattering Triples with Six Permutations", Zenodo doi:10.5281/zenodo.22187969 (v0.1-beta, 31 Aug 2026). It proves a weighted-blow-up version of the recursion and applies it to the CKV template to get **c ≥ 1288385/2599242 ≈ 0.495677**. Status: "internally verified candidate proof; external review pending". It explicitly does not prove c = 1/2 and states that "the authors of [CKV] continue to work on this problem."

## Known values / BEST KNOWN BOUNDS
- f(3) = 1 and f(4) = 4: a perfect family exists (Levenshtein; the Q_3(4) example is in JW).
- f(5) = 8 (JW appendix, case analysis by hand). So no 6 permutations of [5] shatter all 10 triples, i.e. PSCA/SCA with 6 rows of strength 3 exists only for n ≤ 4.
- f(8): JW claim 6 permutations of [8] that shatter 34 triples. **My own recount of their listed family (reading each permutation as a sequence) gives 36, not 34.** Either they have a typo or they meant a different convention. With rank-map reading the count is 0, so the sequence reading is right. The JW upper bound is f(8) ≤ 44.
- f(26) ≥ 1446 (CKV template; **I verified the count 1446 independently**, and uniform recursion gives exactly 6·1446/(26·675) = 482/975).
- No published values found for f(6), f(7), f(9), … beyond the bounds implied by monotonicity: f(n) ≤ ⌊0.8·C(n,3)⌋, with rounding giving f(8) ≤ 44 and f(10) ≤ 94. The CKV abstract might contain more small values; I could not access it.
- Limit c = lim f(n)/C(n,3):
  - JW (2023): 17/42 ≈ 0.405 ≤ c ≤ 11/14, and 47/60 ≈ 0.783 by rounding.
  - CKV (EUROCOMB'25): 482/975 ≈ 0.4944 ≤ c ≤ **1/2** (flag algebras).
  - Carptopus (2026): c ≥ 1288385/2599242 ≈ 0.49568 (not refereed).
  - **Current window: [0.49568, 0.5].** The natural conjecture is c = 1/2.
- OEIS: I found no sequence for f(n). JSON keyword search for "shatter permutations triples" etc. returned nothing relevant.

## WHAT REMAINS OPEN
- Whether c = 1/2. That would need a sequence of constructions approaching 1/2, or a better flag-algebra bound.
- Exact f(n) for n ≥ 6. These are presumably easy by SAT/ILP for n = 6, 7, 8, but are low-value now that the flag-algebra bound beats every finite-n bound.
- The general Question lim F_k(n,m) for other (k,m).

## Relation to other named quantities (the "different name" question)
- f(n) = C(n,3) is exactly the existence of a 3-sequence covering array with 6 rows, which is also a perfect SCA with λ=1 (Chee–Colbourn–Horsley–Zhou, SIAM J. DM 2013; Yuster, DCC 2020; Gentle–Wanless; Na–Jedwab–Li, "Growth of the PSCA number"/"polynomial construction"). That only covers n ≤ 4.
- The maximisation version ("max number of 3-sets fully covered by m rows") is NOT studied under the SCA name as far as I found. The SCA literature minimises the number of rows needed to cover everything.
- Spencer 1971 / Füredi 1996 / Radhakrishnan 2003 / Tarui 2008 ("completely 3-scrambling permutations") ask for the minimum family size, which is Θ(log n). That is a different question.
- The Leader-60 collection §14 (arXiv:2310.18163, Belinda Wickes) is the **partial** shattering problem f_k(n,t) (min size to t-shatter all k-sets), NOT this fractional problem. statement.md wrongly lists it as a second source for this problem. That partial problem was largely answered by Girão–Michel–Tamitegama, "Small families of partially shattering permutations", arXiv:2407.05773, Combinatorica 2026 (they found a Θ(√log n) regime).

## QUERIES RUN (2026-11-27)
- WebSearch: 3 queries attempted ("Shattering k-sets with permutations" Johnson Wickes; six permutations maximum triples shattered; "sequence covering array" maximum triples covered). All were refused because the session's WebSearch budget was exhausted. I switched to APIs.
- arXiv e-print downloads (worked): 2409.07216, 2112.01946, 2407.05773, 2310.18163. I grepped the full LaTeX of each.
- arXiv API / arXiv listing search: HTTP 429 rate-limited, so **not accessible**.
- Semantic Scholar API: forward citations of arXiv:2112.01946, arXiv:2409.07216 and DOI 10.1007/s11083-023-09637-7 (worked). Keyword search returned 429.
- OpenAlex: works citing W4381378819 (the JW Order paper). Relevance searches: "shattering triples permutations", "fractional shattering permutations", "sequence covering arrays", "perfect sequence covering arrays", "scrambling permutations", "permutations shatter k-sets", "On shattering triples with six permutations", "Černá Kielak Volec", "Kielak Volec permutations", "Volec shattering triples", "Volec six permutations triples", "Kielak permutations triples shattered". Date-sorted variants returned noise. Author work lists: Jan Volec (A5082781996), Bartłomiej Kielak (A5068575695), Daniela Černá candidates.
- Crossref: bibliographic query "On shattering triples with six permutations Volec".
- OEIS JSON search: "shatter permutations triples", "shattered triples permutations", "sequence covering array", "scrambling permutations".
- WebFetch: zenodo.org/records/22187969 (worked); arxiv.org/search (429); google.com (consent wall); eurocomb2025.renyi.hu (DNS failure); eurocomb25.renyi.hu (JS app, no proceedings visible).
- GitHub (gh api + raw): Carptopus/MathExplore-Notes, research/six-permutation-weighted-shattering (tex, README, verification script).
- Volec homepage (kmlinux.fjfi.cvut.cz/~volecjan/): its papers page returns 404.
- DuckDuckGo, Bing, scholar.archive.org and dblp via curl: blocked or empty.

## SOURCES CHECKED
- arXiv:2409.07216 (BCC30): exact problem text above; bounds 17/42 and 47/60; only the JW paper is cited.
- arXiv:2112.01946 / Order 41 (2024) (JW): defines F_k(n,m); f(5)=8 by hand; 8-point family (claimed 34, I recount 36); open Question "lim F_3(n,6)?".
- arXiv:2310.18163 (Leader-60) §14: about partial t-shattering, not this problem.
- arXiv:2407.05773 (Girão–Michel–Tamitegama; Combinatorica 2026): partial shattering only; does not touch F_3(n,6).
- Semantic Scholar citers of BCC30 (2610.30185, 2606.12194, 2510.18761, 2505.03497): titles concern other BCC30 problems. I did not open them.
- OpenAlex citers of the JW Order paper: BCC30, GMT, Leader-60, and an Oxford thesis "Problems on colourings and reconstruction" (2025), which I did not open (the title suggests it is unrelated). OpenAlex does NOT index the CKV EUROCOMB'25 abstract.
- Zenodo 10.5281/zenodo.22187969 + GitHub source: cites CKV EUROCOMB'25 pp. 245–249 with 482/975 ≤ c ≤ 1/2; weighted bound 0.495677; the 26-point template is given explicitly. I recomputed the 1446 shattered triples with my own code (I did not run their script).
- CKV EUROCOMB'25 extended abstract itself: **NOT ACCESSED** (proceedings site is a JS app; not indexed in OpenAlex or Crossref). The 1/2 upper bound is second-hand.
- SCA literature (titles/metadata via OpenAlex): Chee–Colbourn–Horsley–Zhou 2013; Yuster 2019/20 PSCA; "On Perfect Sequence Covering Arrays" 2022; Na–Jedwab–Li 2022/2023; "Sequence Covering and Packing Arrays" (2024 thesis, TMU). None addresses the fixed-6-rows maximisation.

## NOTES
- The statement in statement.md matches BCC30. However, (i) the Leader-60 attribution is for a different (partial-shattering) problem, and (ii) the "no follow-up found" status is wrong: CKV (EUROCOMB'25) and Carptopus (Zenodo 2026) exist.
- The tractability idea in statement.md (compute f(n0) exactly for n0 ≈ 8–9 to improve the upper bound) is obsolete. To beat 1/2 that way you would need f(n0)/C(n0,3) < 1/2 for some small n0, and since f(26)/C(26,3) = 1446/2600 ≈ 0.556 > 1/2, that cannot happen for n0 ≤ 26. Finite-n upper bounds therefore cannot compete with flag algebras.
- The only remaining angles are: (a) better finite templates or weighted recursions to push the lower bound toward 1/2, which a computational local search could attempt and the experts are working on too; (b) proving c = 1/2 exactly. Both are crowded and the gap is tiny.
- Recommendation: drop, or deprioritise heavily (N stays at about 2, T falls to about 0.1). If anyone pursues it, first obtain the CKV extended abstract and any full arXiv version, since it may already contain small exact values and a conjectured extremal structure.
