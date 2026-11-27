# Literature check: avoidability-index-6-pattern (MO 93997)

Date of check: 2026-11-27. Checker: literature-checker subagent.

```
VERDICT: OPEN (confidence high)
```

## CITATION(S)
- Problem source: M. Sapir, MathOverflow Q93997 "Avoidable words" (2012-04-14). It has no answers (StackExchange API, checked 2026-11-27). Sapir reports that Currie said in 2012 that nothing new was known.
- J. Currie, "Open problems in pattern avoidance", Amer. Math. Monthly 100 (1993); Currie, WORDS 2003 / "Pattern avoidance: themes and variations", TCS 339 (2005). The question is recorded as Question 1.1.03.3 in J. Néraud, "Ten Conferences WORDS: Open Problems and Conjectures", arXiv:1705.04055 (2017). The same section also lists 1.1.03.1: "Is it decidable, given p and k, whether p is k-avoidable?" That question is also open.
- Currie's Fields Institute slides (cs.uwaterloo.ca/~shallit/Fields/curriep.pdf, ~2012-13) ask: "Is there a pattern which is 6-avoidable but not 5-avoidable? Is there, for each k>=1, a pattern which is (k+1)-avoidable but not k-avoidable?"
- R. J. Clark, "Avoidable formulas in combinatorics on words", PhD thesis, UCLA 2001 (lirmm.fr/~ochem/morphisms/clark_thesis.pdf), Sec. 4.5 "Index 6?". Also Clark, IJAC 16(2) (2006) 351-367.
- Currie–Mol–Rampersad, IJAC 27(5) (2017), arXiv:1611.03535 (2016). They write: "At the time of writing it is unknown whether any patterns of avoidability index strictly greater than 5 exist."
- P. Ochem, "A family of formulas with reversal of arbitrarily high avoidability index", TCS 2021, arXiv:2103.07693. This settles the question for formulas WITH REVERSAL only. It says nothing about ordinary patterns.
- "The Lyapin's notebook: unsolved problems in semigroup theory", arXiv:2604.04763 (April 2026). Problem 2.5 (Mel'nichuk) asks to determine m(u), the avoidability index of a non-blocking word, as a function of c(u). It is still listed as unsolved in 2026.

## WHAT REMAINS OPEN
The whole problem. No pattern (equivalently, no formula without reversal) is known with avoidability index >= 6. It is also not proved that every avoidable pattern has index <= 5, or <= C for any constant C. The upper bounds grow linearly in the number of variables.

## BEST KNOWN BOUNDS / PARTIAL RESULTS
- Index realized so far: 2 (xxx), 3 (xx), 4 (Baker–McNulty–Taylor 1989: abwbcxcaybazac, from the locked formula ab.ba.ac.ca.bc in some ordering), and 5 (Clark 2001/2006).
  - Clark's formula is rho = ab.ba.ac.bc.cda.dcd, and the corresponding pattern is abubawacxbcycdazdcd.
  - Clark's Table 4.1 lists 11 confirmed index-5 formulas on 4 to 6 variables, for example cb.ca.ba.bd.ed.ec.dc.de.afb.faf.
  - Clark defines "5-special" formulas. All of them are avoided by the D0L system Psi = 01/02/3204/31/3234, so they are 5-avoidable. Clark conjectures that every minimally 5-special formula has index exactly 5.
  - NOTE: the MO post, and therefore our statement.md, gives the BMT pattern as "abwbcxcayba". That string is truncated. Currie's slides give abwbcxcaybazac (14 letters).
- Upper bounds on the index of an avoidable pattern with k variables:
  - Bean–Ehrenfeucht–McNulty and Zimin: exponential.
  - Sapir: quadratic.
  - Baker–McNulty–Taylor: 9k+20.
  - Mel'nichuk 1985: 3*floor(k/2)+3 (as quoted by Sapir).
  - Mel'nichuk 1988: k+5 (as quoted by Currie's slides; the reference is obscure).
  - Mel'nichuk, arXiv:1801.07458, and McNulty, EJC 25(2) P2.22 (2018): the set of all avoidable patterns on <= n letters is simultaneously avoidable on 2(n+2) letters.
- Structural restrictions on any index-6 candidate:
  - Every avoidable formula on <= 3 variables has index <= 4 (Cassaigne, Ochem, Clark; also Gamard–Ochem–Richomme–Séébold 2018). So a candidate formula needs >= 4 variables, and probably >= 5 (Clark's guess).
  - Every locked formula has index <= 4, because it is avoided by the fixed point of 01/21/03/23.
  - Every 5-special formula has index <= 5.
  - Every doubled pattern has index <= 3 (Ochem 2016). So a candidate must have isolated variables, i.e. be a formula with >= 2 fragments.
  - Every avoidable formula whose fragments are all of the form XY or XYX is 4-avoidable (Ochem–Rosenfeld, EJC 2021). So a candidate needs a fragment like XYZ, as Clark's cda.
  - Every circular formula has index <= 3 (Gamard et al. 2018).
  - Ochem–Pinlou (EJC 21(2) 2014, arXiv:1301.1873): a pattern with k variables and length >= 2^k is 3-avoidable. So candidates are short relative to their number of variables.
  - Avoidable binary formulas and binary patterns have index <= 3 (Ochem–Rosenfeld EJC 2017; Roth; Cassaigne).
- One sub-family where index >= 6 is not ruled out: palindrome patterns. Their maximum index is known only to lie between 4 and 16 (Mikhailova 2013; Ochem–Rosenfeld 2020/2021). Those authors conjecture 4, so this family is not a promising place to find index 6.
- Formulas with reversal (a different notion): Ochem 2021 shows the index is unbounded. Currie–Mol–Rampersad found index 5 and bounds up to 7. This does not transfer to ordinary patterns.

## COMPUTATIONAL INVESTIGATIONS OF INDEX-6 CANDIDATES
- Clark's thesis Sec. 4.5 is the only explicit account I found.
  - Clark: "despite our best efforts, we have yet to find a formula having an index higher than 5".
  - He proposes two plans. (1) Build the 5-avoidance basis, drop the locked and 5-special formulas, and keep candidates with small fragments and an adjacency graph with few (but >= 2) components. He estimates fewer than a million candidates. (2) Mimic how rho was found. Any index-6 formula must divide R, the word avoiding all 5-special and locked formulas (apparently the fixed point of Psi). So enumerate small morphisms phi with |phi(x)| <= k into a prefix of R, form the formula {W : phi(W) is a factor of the prefix}, and simplify.
  - He warns: "lurking in the background is the combinatorial explosion encountered in verifying a formula over five letters is 5-unavoidable ... the discovery of index 6, if it exists, may be computationally out of reach."
- Clark proved rho is 4-unavoidable by backtracking. He used a reduction: rho divides xyxy and xxyxx, so any 4-ary word avoiding rho can be taken squarefree.
- I found no published SAT/CSP attack on index 6. Ehlers–Manea–Nowotka–Reshadi (arXiv:1906.00715) give a generic MiniZinc/CSP modelling of pattern avoidance but do not attack index 6.
- I found no AI-assisted claim, from 2023 to 2026, about this problem (DDG and arXiv checks).

## WHAT A PROOF WOULD LOOK LIKE COMPUTATIONALLY
- Showing a formula is not 5-avoidable means showing the tree of 5-ary words avoiding it is finite. By König's lemma that tree is finite exactly when the formula is 5-unavoidable, so a backtracking search terminates and gives a finite certificate. This direction is semi-decidable, but the tree may be enormous.
- Showing 6-avoidability means exhibiting an infinite word and proving it avoids the formula. The standard tool is a (morphic image of a) D0L fixed point plus Cassaigne's algorithm or Ochem's generator/checker for whether a morphic word avoids a formula. Whether "p is k-avoidable" is decidable is itself open (WORDS Q1.1.03.1).
- So the realistic plan: search for 5-variable formulas that are not locked, not 5-special, not XY/XYX-only and not doubled. Filter them by showing they are unavoidable on 5 letters by backtracking with symmetry and squarefreeness-type reductions, possibly using SAT for bounded-length non-existence. Then certify the survivors on 6 letters with a morphism. The bottleneck is the 5-letter unavoidability check, as Clark said.

## TRACTABILITY ASSESSMENT
- Low to medium. The problem has been open about 30 years (Currie 1993). The record of 5 has stood since 2001.
- The negative half has a finite certificate, but Clark judged it possibly out of reach. Modern SAT solvers plus symmetry breaking could change that.
- A full proof that every pattern has index <= 5 would need new theory. It is considered unlikely (Sapir: "hard to believe").

## QUERIES RUN (all 2026-11-27)
1. WebSearch: `pattern avoidability index 6 "6-avoidable" "5-unavoidable"`. Refused, because the session's web-search budget was exhausted. All later queries went through other channels.
2. arXiv API phrase searches, sorted by date: abs:"avoidability index"; abs:"avoidable formulas"; abs:"avoidability" AND abs:"formula"; abs:"avoidable patterns"; abs:"avoidability of formulas"; abs:"5-avoidable"; abs:avoidability AND abs:words; ti:"avoidable words".
3. arXiv API author searches: au:Ochem; au:Rosenfeld AND cat:math.CO; au:Rampersad AND cat:math.CO; au:Currie AND cat:math.CO; au:Mol; au:Shur. Titles from 2020 to 2026 were screened.
4. arXiv API title lookups: "Half-flips are 5-avoidable"; "4-tangrams are 4-avoidable"; "Words avoiding the morphic images of most of their factors".
5. arXiv web search: "Lyapin notebook".
6. StackExchange API: question 93997 with its body, answers and comments.
7. OpenAlex: search "5-avoidable 4-unavoidable pattern"; cites:W2117075377 (forward citations of Clark 2006); title.search "avoidability", "avoidable patterns", "avoidable formulas" from 2019 on; DOI 10.37236/9593.
8. Semantic Scholar API: citations of DOI 10.1142/s0218196706002950 (Clark 2006) and DOI 10.1016/j.tcs.2021.10.013 (Ochem 2021); citations of McNulty 2018. Some calls were rate-limited (429).
9. DuckDuckGo HTML search:
   - '"avoidability index" pattern 6 open'
   - '"6-avoidable but not 5-avoidable"'
   - '"pattern of index 6" avoidable'
   - '"avoidability index 6" pattern words'
   - 'Erdos AI solves avoidable pattern index 6 Zimin'
   - '"avoidable pattern" "index 5" Clark largest known avoidability index'
   - '"every avoidable pattern is 5-avoidable"'
   - 'Ochem Pinlou "entropy compression" ...'
   - 'Currie "Pattern avoidance: themes and variations" open problem index'
   - '"avoidance basis" formulas 4 variables index 5 Ochem'
   - 'mathoverflow 93997 avoidable words 6-avoidable'
   - Lyapin and McNulty queries, which were rate-limited.
10. zbMATH Open API: "avoidability index" (all years); avoidable formula* 2019-2026; "4-unavoidable" 2019-2026; "5-avoidable" 2019-2026.
11. EJC site search: "Melnichuk".

## SOURCES CHECKED
- mathoverflow.net/q/93997 (via SE API): 0 answers. Comments say Currie reported "nothing new has been proved lately" (2012). The upper-bound discussion is in the question's update.
- arXiv:1705.04055 (Néraud, WORDS open problems): Q1.1.03.3 "Is there a pattern that is 6-avoidable but not 5-avoidable?"; Q1.1.03.1 decidability of k-avoidability is also open.
- Clark thesis PDF (lirmm): Ch. 4 gives rho and Table 4.1 (11 index-5 formulas), the 5-special definition, the Psi morphism, and Sec. 4.5 "Index 6?" with the search plans and the warning about combinatorial explosion.
- Currie Fields slides (curriep.pdf): restate the 6-vs-5 question and the general (k+1)-vs-k question; quote the Mel'nichuk 1988 bound alpha+5.
- arXiv:1611.03535 (Currie–Mol–Rampersad 2016/IJAC 2017): "unknown whether any patterns of avoidability index strictly greater than 5 exist".
- arXiv:2103.07693 (Ochem 2021): unbounded index for formulas with reversal only.
- arXiv:1610.04439 (Gamard–Ochem–Richomme–Séébold): circular formulas and the 3-avoidance basis, all indices <= 4.
- arXiv:2005.05505 / EJC 2021 (Ochem–Rosenfeld): XY/XYX formulas are 4-avoidable; palindrome patterns have index between 4 and 16.
- arXiv:1301.1873 (Ochem–Pinlou): length >= 2^k gives index <= 3; length >= 3*2^(k-1) gives index 2.
- arXiv:1801.07458 (Mel'nichuk) and EJC 25(2) P2.22 (McNulty 2018): simultaneous avoidance of all avoidable patterns on <= n letters with 2(n+2) letters. Upper bounds only.
- arXiv:2604.04763 (Lyapin's notebook, 2026): Mel'nichuk's problem on m(u) is still listed as unsolved.
- arXiv:1906.00715 (Ehlers et al., CSP modelling): generic tool, no index-6 result.
- Forward citations of Clark 2006 (OpenAlex: 7; Semantic Scholar: 10): partial-word indices, grasshopper avoidance, tower bounds, a survey chapter, McNulty 2018, square-free extensions. None claims index 6.
- Forward citations of Ochem 2021 (Semantic Scholar): 2 doubled-patterns-with-reversal papers. Not relevant.
- Recent Ochem/Rosenfeld arXiv papers (2022-2026: half-flips, tangrams, imaged factors, additive cubes): none touches index 6 for patterns.
- zbMATH "avoidability index" list through 2021: nothing beyond the above.
- Ochem's morphisms page (lirmm.fr/~ochem/morphisms/): lists his paper pages and generator/checker code. Nothing on index 6.
- NOT ACCESSED: the MathOverflow HTML page (WebFetch blocked; the SE API was used instead); Google Scholar (not attempted, web-search budget exhausted); the full text of Currie 2005 (the core.ac.uk link returned HTML, not the PDF). The Lothaire chapter was not read directly.

## NOTES
- Statement fidelity: the MO and statement.md index-4 pattern "abwbcxcayba" is truncated. The correct BMT pattern is abwbcxcaybazac (Currie's slides). Clark's pattern abubawacxbcycdazdcd corresponds to the formula ab.ba.ac.bc.cda.dcd. Clark's thesis writes the pattern as abebafacgbchcdaidcd, the same up to renaming.
- Working with formulas is equivalent. Each formula f has an associated pattern with lambda(p) = lambda(f) (Cassaigne). So searching formulas suffices.
- Clark's conjecture that all minimally 5-special formulas have index exactly 5 also appears to be open. It is a possible side target.
