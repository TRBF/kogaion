# Literature check: Kourovka 20.115 (Wilde) — chi(x) != 0  =>  o(x) | |G|/chi(1)

VERDICT: PARTIALLY SOLVED (still open in general; confidence high that no full proof or counterexample has been published as of 2026-11-27)

CITATION(S):
- T. Wilde, "Orders of elements and zeros and heights of characters in a finite group", arXiv:math/0604337 (Apr 2006, unpublished preprint). The original source of the conjecture (Conjecture 1.1).
- G. Malle, G. Navarro, Pham Huu Tiep, "Zeros of characters and orders of elements in finite groups", arXiv:2605.04513v1 (6 May 2026). Major partial result: a reduction to nearly simple groups, plus proofs for most families.
- Kourovka Notebook No. 21, arXiv:1401.0300v50 (2 Nov 2026): 20.115 and 19.108 (the p-group version) are both still listed as unsolved, with no solution mark. v50 does not mention MNP 2026.

WHAT REMAINS OPEN:
Under MNP's reduction (Theorem B), Conjecture A follows if condition (1.1), o(hZ(H)) | |H:Z(H)|/chi(1), holds for every "(*)-triple" (H,h,chi). Here H = L<h>, L = [H,H] is quasi-simple, Z(L) = Z(H) is cyclic, and chi is faithful with chi(h) != 0. The check can be done one prime at a time. The cases that remain open are:
- p = 2 for most groups of Lie type in cross characteristic, and for 2.A_n. Theorem C needs p > 2 there, and Condition (‡) fails for GL2(3) at p = 2.
- p = 3 and p = 5 for exceptional groups of Lie type in cross characteristic.
- Cross characteristic with p | (n, q - eps) for decorated L_n(eps q), i.e. extensions of SL_n(q)/SU_n(q). The obstructing blocks are described in Cor 4.13 / Remark 4.14. Prop 4.16 handles only some of these (extensions of SL_n(q) under extra hypotheses). The authors say that finishing them needs Lusztig restriction or Curtis-type formulas for disconnected groups, "much more difficult".
- Defining characteristic, at primes other than the defining prime, wherever Theorem C/D do not already cover it. Theorem C(4) covers the defining characteristic at all primes for L except exceptional covers at p = 2. Theorem D covers H at p = char.
- Condition (‡), exp(D) <= p^{def(chi)}, is false in general for every prime (Example 3.6: SL_p(q)). So the block-theoretic shortcut cannot finish the proof. The remaining cases need actual character-value or zero information.

BEST KNOWN BOUNDS / PARTIAL RESULTS:
- General G (Wilde 2006, Thm 2.1): n*n_0 | (|G|/chi(1))^2 and n^3 | |G|^3/chi(1)^2, where n = o(x) and n_0 = rad(n). Multiplying these gives (o(x)chi(1))^4 | |G|^5, which is the bound quoted in the Kourovka entry. Corollary 2.2: a failure at p forces p^3 | o(x), p^3 | chi(1) and p^5 | |G|. So the conjecture holds whenever |G| is fifth-power-free.
- Holds at p whenever chi has p-height zero (easy: x_p lies in a defect group). Holds at p when the Sylow p-subgroups are abelian, and when the block has abelian defect group (Wilde Thm 2.8, via Willems).
- Solvable, and more generally p-solvable at p: Wilde 2006, Section 4 / Cor 4.3. Rossi–Sambale (J. Algebra 2021, arXiv:2106.04818): Condition (‡) holds for p-solvable groups when p > 3.
- Symmetric groups: Wilde 2006, via the hook length formula and Murnaghan–Nakayama.
- MNP 2026, Theorem C: Conditions (‡) and (‡*) hold for A_n (all p); 2.A_n (p > 2); Lie type in cross characteristic (p > 2, p not dividing (n, q - eps) for type A, p > 5 for exceptional types); Lie type in defining characteristic (p > 2 for exceptional covers); sporadic quasi-simple groups (p > 2).
- MNP 2026, Theorem D: condition (1.1) holds for all nearly simple H whose simple group is A_n, 2B2, 2G2 or a sporadic group. It also holds for Lie type at the defining prime.
- MNP Prop 3.7: GAP character table checks cover sporadics, the Tits group, A6, A7 and Lie type with exceptional multiplier. This includes the problematic 2-blocks of M11, 2.Suz, HN, 2.A6, 6.A6, 2.A7, 6.A7, 2.O7(3), 6.O7(3) and their cyclic extensions.
- MNP Prop 4.17: the conjecture holds for GL_n(q) and GU_n(q).
- Computational: Wilde (2006) checked "all groups in the GAP(2005) character table library", including the ATLAS groups. No counterexample was found. MNP's checks are restricted to the reduction setting. I found no published sweep over the current (much larger) CTblLib. A re-run is cheap, but the existing checks make a counterexample in the library very unlikely. Note the caveat in MNP: chi(g) != 0 does NOT imply chi(g_p) != 0 (example: A10, p = 2, o(g) = 6, chi(1) = 84). Any sweep must test each class g directly, not just p-elements.

KOUROVKA 19.108 (p-group version: p odd, P a p-group, chi(x) != 0 => o(x) | |P|/chi(1)^2):
Still unsolved in v50. Wilde, arXiv:1307.5780, has partial results: metabelian p-groups, class <= 3, and |P| | p^9. I found no forward-citation solution, but Semantic Scholar citations of 1307.5780 were not separately retrieved.

QUERIES RUN (all on 2026-11-27):
- WebSearch x3 ("Wilde character value nonzero element order divides |G|/χ(1)"; "Wilde" "o(x)" "chi(1)" ...; Tom Wilde character table divisibility ...). All were REFUSED because the session's web-search budget was exhausted. So no Google, Google Scholar or general-web searching was done.
- arXiv API: au:Wilde_T AND cat:math.GR (0 hits)
- arXiv API: abs:"element order" AND abs:character AND abs:divides AND cat:math.GR (0 hits)
- arXiv API: au:Wilde AND abs:character (found math/0604337, 0709.1209, 1307.5780, 1806.03470)
- arXiv API: all:"Wilde's conjecture" (only MNP 2605.04513)
- arXiv API: abs:"zeros of characters", sorted by date (nothing relevant after May 2026; Cossey 2602.24128 checked and not relevant)
- arXiv API: abs:codegree AND order AND element AND vanish (0 hits)
- arXiv API: abs:support AND character AND "p-group" AND order (only Wilde 1307.5780)
- Semantic Scholar: paper/search (HTTP 429, failed)
- Semantic Scholar: citations of arXiv:math/0604337 (5 hits: MNP 2026, Rossi–Sambale 2021, Gallagher 2012 JGT, Wilde 2007, Petényi–Chillag 2015)
- Semantic Scholar: citations of arXiv:2605.04513 (0 hits)
- zbMATH Open search "Wilde character order" (HTTP 403, NOT accessed)
- Local grep of Kourovka v50 text (/tmp/kourovka.txt) for 20.115, 19.108 and Wilde

SOURCES CHECKED:
- https://arxiv.org/abs/1401.0300 (v50 local text): 20.115 and 19.108 are both unsolved, with no solution note.
- https://arxiv.org/abs/math/0604337 (full text read): the original conjecture. Proves Thm 2.1 (the source of the ^4 | ^5 bound) and the solvable, p-solvable, symmetric-group, abelian-defect and height-zero cases. Includes the GAP 2005 library sweep. Has only v1 and was never published, as far as arXiv shows.
- https://arxiv.org/abs/2605.04513 (full text read): MNP reduction (Thm B) and Thms C and D. Lists the remaining hard cases; no full proof.
- https://arxiv.org/abs/1307.5780: Wilde's p-group supports paper (19.108 partial).
- https://arxiv.org/abs/2106.04818 (via citation metadata and MNP [24]): Rossi–Sambale, (‡) for p-solvable groups with p > 3.
- https://arxiv.org/abs/2602.24128: Cossey 2026, a height-zero result for solvable groups. Not about this problem.
- Gallagher 2012 (JGT, doi 10.1515/jgt-2012-0008) and Petényi–Chillag 2015: cite Wilde but were NOT read. Their titles do not suggest a resolution, and MNP 2026 (later) treats the problem as open.
- Not accessed: zbMATH (403), Google Scholar, MathOverflow, blogs, and AI-claim searches (web search budget exhausted). I found no arXiv trace of any AI-assisted claim.

NOTES:
- The statement in the list matches Wilde's Conjecture 1.1 exactly. Kourovka's "known for solvable G" undersells it: it holds for p-solvable groups at each p, for symmetric groups, and, by MNP 2026, for A_n, sporadic groups, 2B2, 2G2 and GL/GU(n,q).
- The Kourovka entry has not been updated to reflect MNP 2026. That paper is the state of the art and should be the starting point.
- Tractability: a full proof requires the open Lie-type cases at small primes, and the type-A blocks with p | (n, q - eps). The experts call these hard (they need disconnected Lusztig theory). A counterexample would have to have p^5 | |G|, p^3 | o(x) and p^3 | chi(1) (Wilde Cor 2.2). It would also have to lie outside all the classes above, e.g. in an extension of SL_n(q) with 2 < p | (n, q-1), or at p = 2 in Lie type. A cheap avenue is a GAP sweep of the current CTblLib, including the groups SL_3(q).3 and SL_n(q).cyclic with large 3-parts of q-1 (cf. Example 3.6). Such small groups are likely already checked, though.
