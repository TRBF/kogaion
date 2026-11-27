# Lit check: Erdős #195 (monotone APs in permutations of Z)

Checked on 2026-11-27 by the lit-checker agent.

```
VERDICT: OPEN (confidence high). The answer is 3 or 4 and nobody has decided which.
         The neighbouring problem #196 (the N version) was solved in Sep 2026. That method
         does not settle Z directly, and two AI-assisted projects (Nov 2026) report partial
         results and obstructions for Z.

CITATION(S):
  [DEGS77] Davis, Entringer, Graham, Simmons, "On permutations containing no long arithmetic
           progressions", Acta Arith. 34 (1977) 81-90.
  [Ge19]   J. Geneson, "Forbidden arithmetic progressions in permutations of subsets of the
           integers", Discrete Math. 342 (2019) 1489-1491, arXiv:1803.06334. (A list of Z with no
           monotone 6-AP, so k <= 5.)
  [Ad22]   S. Adenwalla, "Avoiding monotone arithmetic progressions in permutations of integers",
           arXiv:2211.04451 (v7 Jul 2024), Discrete Math. 347 (2024) 114183. (A list of Z with no
           monotone 5-AP, so k <= 4.)
  [Ge26]   J. Geneson, "Density bounds for permutations avoiding monotone arithmetic
           progressions", arXiv:2608.12604 (12 Aug 2026). (beta_Z(4)=1. Says explicitly that this
           gives no 4AP-free list of all of Z.)
  [Ho26]   B. S. Ho, "A 4AP-free permutation of the positive integers", arXiv:2609.12780
           (11 Sep 2026). Resolves #196. Lean: github.com/boonsuan/4ap.
  [KK26]   J. Kohlmeyer, L. Kruer, "Erdős 196: a permutation of the natural numbers with no
           monotone four-term AP" (9 Sep 2026, GitHub lkruer/conjectures; not on arXiv).
           Lean-formalised. Independent of Ho; this is the link on erdosproblems.com/196.
           Also coleski/erdos196 (independent, later, Lean).
  [Th26]   W. Thompson, "Avoiding four-term progressions from finitely many starts",
           arXiv:2609.13350 (11 Sep 2026). Partial result for Z. Last sentence: "The question of
           four-term avoidance on all of Z remains open."

PRECISE STATEMENT (pinned):
  erdosproblems.com/195 (fetched 2026-11-27): "What is the largest k such that in any
  permutation of Z there must exist a monotone k-term arithmetic progression x_1<...<x_k?"
  The meaning is fixed by [ErGr79, p.337] (quoted by Tao in the #196 forum thread,
  2025-09-03), by Adenwalla, and by the Formal Conjectures Lean statement:
   - a "permutation of Z" is a ONE-SIDED list a_0, a_1, a_2, ... of all of Z (a bijection
     N -> Z, order type omega). It is NOT a doubly infinite Z-indexed arrangement, which is a
     separate question (see NOTES);
   - "monotone k-AP" means indices i_1 < ... < i_k (positions in the list) such that
     a_{i_1},...,a_{i_k} is an increasing OR decreasing AP, in that order. So the values form
     an AP with nonzero difference d of either sign, and they occur in the list in AP order.
  Formal Conjectures (FormalConjectures/ErdosProblems/195.lean):
    erdos_195.answer = sSup {k | ∀ f : ℕ ≃ ℤ, HasMonotoneAP f k}  (category: research open).

STATUS:
  - erdosproblems.com/195: open. 0 comments, 0 proof claims. Page text: "Geneson [Ge19] proved
    k<=5. Adenwalla [Ad22] proved k<=4." No lower bound is stated on the page. Users
    "Terrez1000" and "VPendyala" are marked "currently working on". Forum posting is suspended.
  - teorth/erdosproblems data/problems.yaml (repo HEAD 2026-11-24): #195 state "open",
    last_update 2025-08-31, formal_status "unformalized" (answer not formalised).
  - #196: "disproved", last_update 2026-10-20. #194 (orderings of R): disproved for k=3 by
    Ardal-Brown-Jungić 2011.

WHAT REMAINS OPEN:
  Exactly one question: is k = 3 or k = 4?
   - k = 3 iff there is a bijection f : N -> Z (a list of Z) with no monotone 4-AP, i.e. no
     i<j<k<l with f(i)+f(k)=2f(j) and f(j)+f(l)=2f(k).
   - k = 4 iff every list of Z contains a monotone 4-AP.
  Either way the answer needs a proof covering ALL of Z. Partial avoidance (restricted
  differences, density-1 subsets, restricted starting values, restricted sign patterns) is
  already known; see below.

BEST KNOWN BOUNDS / PARTIAL RESULTS:
  Lower bound k >= 3 (every list of Z has a monotone 3-AP):
   - It follows from DEGS77 by restriction. The positive entries of a list of Z form a list of
     Z+, and DEGS77 proved every list of Z+ has a monotone 3-AP (noted in Adenwalla, Sec. 1).
   - Elementary direct proof (Thompson Sec. 1): let a be the first entry and b the first entry
     greater than a. Then 2b-a > b, so it comes after b, and a, b, 2b-a is an increasing 3-AP.
  Upper bound k <= 4: Adenwalla 2022 gives an explicit list of Z with no monotone 5-AP
   (P = 0, X_1, -1, X_2, X_3, ..., with blocks ±[8^{i-1}, 8^i) ordered by residues mod 8).
   This improves Geneson 2019 (no 6-AP, so k <= 5). DEGS77 originally had the 7-AP version
   for Z, as recalled in the literature; I did not verify this in DEGS77 directly.
  Partial results toward k = 3 (published or arXiv):
   - Geneson 2026: beta_Z(4) = alpha_Z(4) = 1 (Adenwalla had alpha_Z(4)=1). 4-permutable subsets
     of Z exist with lower density arbitrarily close to 1. Geneson states this gives no list of
     all of Z.
   - Thompson 2026: for every finite A ⊂ Z there is a list of Z with no monotone 4-AP whose
     first term lies in A. This does not pass to a limit.
  Partial results (GitHub, AI-assisted, Lean-checked, NOT peer-reviewed, Nov 2026):
   - Alex Lopez + Claude (Alex-lop/erdos-195-*, draft paper erdos-195-197-paper, 12-16 Nov 2026):
       * lists of Z with no monotone 4-AP of odd difference; of difference not ≡ 0 mod 4; of
         difference not ≡ 0 mod 2^t (a corollary of Ge26 Sec. 5);
       * one list with only finitely many monotone 4-APs for each 2-adic valuation of d;
       * a density-1 subset of Z with a 4AP-free list;
       * obstructions: every list of Z with "lag ratio" <= 9/2 has a monotone 4-AP (SAT-certified);
         lag ratio < 2 is impossible (Lean, for both Z and N);
       * "window" certificates rule out clean block layouts (Geneson-type, bases in
         (1+√2, 28/9) and (3.75, 16.55));
       * splicing Ho's list with its mirror image always fails (hand proof).
     The authors' own conclusion: "We do not have evidence for either answer."
   - Roma-Shem + Claude (Roma-Shem/erdos-195-partial-results, 26 Nov 2026):
       * Lean: a list of Z in which every monotone 4-AP has exactly two negative terms, of shape
         (−(2s+t), −s, t, 2t+s) up to reversal;
       * for any K, a list where in addition all four terms have |x| > K (this implies
         Thompson's theorem);
       * no 4AP-free list of Z or N has |f(i)| <= 2|f(j)| + K for all i<j;
       * an independent compilation check of the Kohlmeyer-Kruer #196 Lean proof.

DOES #196 SETTLE #195?  NO.
  - #196 proves: there is a bijection p : N0 -> N0 with no i<j<k<l and p(i), p(j), p(k), p(l)
    an AP (either sign). So the N analogue of the answer is 3.
  - The direction of implication goes the wrong way. A 4AP-free list of Z restricts to a
    4AP-free list of N, so k_Z = 3 implies k_N = 3, not the reverse.
  - Both N proofs (Ho; Kohlmeyer-Kruer) use nonnegativity at exactly the key step:
    c = 2b-a <= 2b and d = 2c-b <= 2c because a, b >= 0. Kohlmeyer-Kruer say so explicitly at
    the end of their Sec. 5. Ho's step (2) ("odd y <= 2x precedes even x") and his induction on
    the maximum entry also need N. In Z, an early term of large absolute value and opposite
    sign breaks these bounds.
  - The Lopez project reports that the natural Z adaptations (splicing Ho's list with its
    mirror image, homogeneous key orders, Thompson-style prefix certificates, residue-class
    block layouts) are all ruled out (hand or SAT, unrefereed). Roma-Shem's adaptation of
    Kohlmeyer-Kruer kills every sign pattern except two-negative 4-APs.

QUERIES RUN (2026-11-27):
  - curl erdosproblems.com/{194,195,196}, /forum/thread/{195,196}, /forum/thread/{195,196}/proof-claims,
    /latex/{195,196}, /history/{195,196}
  - curl teorth/erdosproblems data/problems.yaml (#194-196 entries); gh api commits on that file
  - gh api google-deepmind/formal-conjectures FormalConjectures/ErdosProblems/{195,196}.lean (+ commit log for 195)
  - gh api lkruer/conjectures (problems/, erdos-196 README, submission.md, paper/proof.pdf full text)
  - arXiv abs/pdf: 2211.04451 (Adenwalla, full text Secs. 1-2), 2609.12780 (Ho, full text),
    2608.12604 (Geneson 2026, abstract + intro), 2609.13350 (Thompson, full text), 2609.02939, 2610.38237,
    2605.29011, 2302.09662, 2609.18491 (abstracts)
  - Semantic Scholar API forward citations of: arXiv:2211.04451, arXiv:2609.12780, arXiv:2608.12604,
    arXiv:2609.13350, arXiv:1803.06334, DOI 10.4064/aa-34-1-81-90 (DEGS77; full list of 50 citers);
    arXiv:1004.1740 (rate-limited; no data)
  - Stack Exchange API (MathOverflow, Math.SE): "monotone arithmetic progression permutation",
    "permutation integers arithmetic progression avoid", "4AP-free permutation", title searches
    "arithmetic progression permutation", "progressions" -> nothing relevant on MO
  - OpenAlex search (2024+): "monotone arithmetic progressions permutation", "four-term arithmetic progression
    permutation integers", "4AP-free permutation" -> only Ho 2026 relevant
  - GitHub: gh search repos "erdos 195", "erdos195", "erdos-195", "monotone arithmetic progression integers";
    gh search code "erdos_195", "erdos 195"; repos coleski/erdos196, boonsuan/4ap, Alex-lop/*,
    Roma-Shem/erdos-195-partial-results, vibemathing/problem-um-ep-195-*
  - WebSearch: NOT AVAILABLE (session web-search budget exhausted). arXiv listing/full-text search
    returned HTTP 429 or was empty. Google Scholar and zbMATH were not checked. Coverage of
    non-arXiv journal articles from Oct-Nov 2026 therefore relies on Semantic Scholar citations.

SOURCES CHECKED:
  - https://www.erdosproblems.com/195 : open; k<=5 (Ge19), k<=4 (Ad22); 0 comments/claims.
  - https://www.erdosproblems.com/history/195 : the text is unchanged since the baseline revision.
  - https://www.erdosproblems.com/196 (+history, forum, proof-claims) : "This is false: there
    exists a permutation with no monotone 4-term AP", formalised (link to lkruer). Proof claim by
    Kruer & Kohlmeyer "(using GPT-6 Astra)", submitted 2026-09-14. Forum: Tao confirms the "indices
    increasing, values form inc/dec AP" reading from ErGr79 p.337. Adenwalla: Geneson 2026 alpha_N(3)>=2/3.
  - teorth/erdosproblems problems.yaml : 195 open (2025-08-31); 196 disproved (2026-10-20).
  - formal-conjectures 195.lean : bijection ℕ ≃ ℤ, research open. 196.lean: solved, credits Ho [Ho26]
    first, then Kruer-Kohlmeyer and coleski as independent.
  - lkruer/conjectures erdos-196/paper/proof.pdf : full construction for N. Nonnegativity is used
    in c<=2b and d<=2c. Z is not discussed.
  - arXiv:2609.12780 (Ho) : explicit computable 4AP-free list of N via the 2-adic order ◁ and
    recursive odd/even extension. Uses c<=2b and d<=2c. Z is not discussed.
  - arXiv:2211.04451 (Adenwalla) : list of Z with no 5-AP. States the 4-AP question for Z and for
    Z+ is open. Also notes the doubly infinite Z-indexed version is open (DEGS: doubly infinite
    arrangement of Z+ avoiding 4-APs; none avoids 3-APs).
  - arXiv:2608.12604 (Geneson 2026) : beta_Z(4)=1; "does not produce ... a four-progression-free
    omega-permutation of all of N or Z".
  - arXiv:2609.13350 (Thompson) : restricted-start avoidance for Z; "remains open"; lower bound 3
    via the first-greater-entry argument.
  - arXiv:2609.02939 (Kasel), 2605.29011, 2610.38237, 2609.18491 : related citers that do not
    address #195.
  - Alex-lop/erdos-195-197-paper README (draft, 12-16 Nov 2026) : extensive partial results and
    obstructions (above). AI-generated; no human review.
  - Roma-Shem/erdos-195-partial-results README (26 Nov 2026) : sign-pattern reduction (above).
    AI-generated; Lean-checked; no human review.
  - coleski/erdos196, boonsuan/4ap READMEs : N only.
  - MathOverflow / Math.SE : no relevant threads found.

NOTES:
  1. The statement is not ambiguous: it asks for one-sided lists (order type omega) of Z, with
     monotone meaning positions increasing and values forming an increasing or decreasing AP.
     Do NOT confuse it with the doubly infinite version (Z-indexed arrangements of Z). Adenwalla
     lists that version as open too, but it is not #195.
  2. The erdosproblems history page dates the #196 resolution text "2025-10-20". This is
     inconsistent: the repo was created 2026-09-14, and the page says "last edited 20 October
     2026". Treat 2025-10-20 as a history-page artefact. #196 was resolved in Sep 2026.
  3. Competition and crowding: at least two AI-assisted groups (Lopez, Roma-Shem) have worked on
     #195 hard during Nov 2026 (most recent push: 26 Nov 2026, the day before this check). Two
     site users are flagged "currently working on". Many obvious constructive routes are
     reported closed:
       - lag ratio <= 9/2 is impossible, so a solution must list far elements early, at unbounded
         ratios;
       - clean block or window layouts with a wide range of bases are excluded;
       - merging Ho's list with its mirror image fails.
     Any new attempt should start from the open sub-question Roma-Shem isolates: handle the
     two-negative pattern (−(2s+t), −s, t, 2t+s) on top of their Theorem A′ list. The other
     option is the "ragged / thin-window" layouts that the Lopez SAT searches could not test.
  4. Nothing on an impossibility proof (k=4) beyond the lag-ratio and window certificates. The
     Lopez obstructions need bounded lag or clean windows. A proof of k=4 would need a
     mechanism that works with unbounded lag; none is known.
  5. The GitHub partial results are unrefereed. Treat them as leads, not literature, but check
     them before claiming novelty for any partial result.
```
