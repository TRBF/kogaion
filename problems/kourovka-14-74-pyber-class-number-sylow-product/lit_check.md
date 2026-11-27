# Literature check: Kourovka 14.74 (Pyber), k(G) <= k(P_1)...k(P_s)

Date: 2026-11-27. Checker: literature-checker subagent.

```
VERDICT: OPEN (confidence med)
```

## CITATION(S)
- Kourovka Notebook No. 21, arXiv:1401.0300 (source e-print downloaded 2026-11-27, gzip dated 3 Nov 2026 = v50), file 21tkt.tex lines 7143-7146: 14.74 has no solution mark, no "Comment of 20xx" and no AI mark. The text is identical to statement.md.
- Partial results, none of which is cited in the Notebook:
  - B. Benesh, C. T. S. Van, "Bounds on the number of conjugacy classes of the symmetric and alternating groups", arXiv:1607.06456 (2016, 3 pp., arXiv only, no journal ref). Proves the inequality for all S_n and A_n, using GAP for n < 60000 and Hall's bound k(P) >= p^e + (p^2-1)m plus partition asymptotics above that. Their paper misnumbers the problem as "14.71". Semantic Scholar and OpenAlex both show 0 citations.
  - Yu. Yu. Ushakov, "Evaluation of the number of conjugacy classes for Lie type groups of rank 1", in Algebra and Model Theory 5, Novosibirsk STU (2005), 229-236, Zbl 1103.20011. The zbMATH summary gives upper estimates of k(G) for PSL_2(q), Sz(q) and Ree(q), "motivated by Pyber's problem 14.74". I could not get the full text, so I cannot confirm that it fully settles 14.74 for these families.

## RELATED PROBLEMS (from the same Notebook)
- 14.44 (Kazarin, Sangroniz): if G = AB with gcd(|A|,|B|) = 1, is k(G) <= k(A)k(B)? It is unmarked and has no comments, so still open (lines 6800-6809).
- Archive 11.43 (Kazarin): k(AB) <= k(A)k(B) is FALSE for general factorizations. Sangroniz (letter of 1998) gave D_60 = D_6 * D_10, with k = 18 > 3*4 = 12. The inequality is true if A or B is normal, by Gallagher, Math. Z. 118 (1970), k(G) <= k(N)k(G/N).
- 14.54 (Liebeck, Pyber): is k(G) <= |N| for some nilpotent N? Answered NO by S. Tertooy, arXiv:2606.21404 (June 2026), using PGL(2,q). That example does NOT affect 14.74. For odd q, k(PGL(2,q)) = q+2, while the Sylow product is at least q*k(D_{2^a}) >= 4q. Tertooy does not mention 14.74.

## WHAT REMAINS OPEN
- The general question. Solvable groups are not covered by any published result. Groups of Lie type of rank >= 2, sporadic groups and almost simple groups are not settled in print. Ushakov covers rank 1 (estimates only, unverified) and Benesh–Van covers A_n/S_n.

## BEST KNOWN BOUNDS / PARTIAL RESULTS (with easy observations from this check, not from the literature)
- Easy reductions (my own observations; standard, but I found none in print):
  (a) The property is closed under direct products.
  (b) If N is a normal Hall subgroup, Gallagher plus Schur–Zassenhaus give k(G) <= k(N)k(G/N), and the Sylows of N and of G/N are isomorphic to Sylows of G. So the inequality holds for every group with a Sylow tower (nilpotent, supersolvable, ...), and a minimal counterexample has no nontrivial normal Hall subgroup.
  (c) A positive answer to 14.44 implies 14.74 for all solvable groups: write G = P*H with H a Hall p'-subgroup and induct.
  (d) The k(GV) theorem gives k(VH) <= |V| = k(V) for coprime H acting on V, which is consistent with 14.74.
- The inequality is asymptotically sharp, with no constant-factor slack. For G = D_{2n} with n = 3*2^a, k(G) = 3*2^{a-1}+3 while the product is 3(2^{a-1}+3). For example D_192 gives 51 vs 57, and the ratio tends to 1.
- Simple groups appear to have enormous slack: Benesh–Van's argument, plus my sweep below where the minimum ratio is 12, for A5.

## QUICK COMPUTATIONAL SANITY CHECK (this session, GAP 4.16.1, scripts in /data/tmp/kour/sweep/)
- SmallGroups, non-nilpotent, all orders up to 383 completed. Order 384 was skipped. The run was killed by a 25-minute timeout somewhere after order 384, and the exact stopping order is unknown. No counterexample was found. The running minimum of prod/k was 2 (S3), 5/3 (C3:Q8), 1.4 (C24:C2), 1.222 (D96), 1.1176 (D192).
- All 82 nonabelian simple groups of order <= 5.5e6 (A5 ... PSU(3,8)) pass, with minimum ratio 12 (A5). The run was killed by timeout before the perfect-group part.
- This check is not exhaustive evidence. A full sweep to order 2000 (excluding 1024 and other huge counts) should still be run.

## QUERIES RUN (all 2026-11-27)
- WebSearch x2 ("Pyber question k(G) <= k(P_1)...", "\"number of conjugacy classes\" ... Kourovka 14.74"): REFUSED, because the session web-search budget (200) was exhausted. No general web or Google results were obtained.
- arXiv API: all:"conjugacy classes" AND Sylow AND Pyber gave 1 hit (1607.06456).
- arXiv API: abs:"Sylow subgroups" AND abs:"conjugacy classes" AND abs:product gave 0 hits.
- arXiv search UI: "Pyber conjugacy classes" (all fields) gave 7 hits (2609.22004, 2606.21404, 1901.09255, 1706.09572, 1607.06456, 1503.04046, 0812.2590).
- arXiv search UI: "\"k(AB)\" conjugacy classes" gave 0 hits.
- arXiv search UI: abstract "\"number of conjugacy classes\" Sylow product" gave 0 hits.
- arXiv search UI: "Sylow \"conjugacy classes\" Kourovka" gave 1 hit (2608.03003, Kourovka 21.88, commuting probability, which is irrelevant).
- zbMATH Open API: "Pyber conjugacy classes Sylow"; "number of conjugacy classes product Sylow subgroups"; "Pyber's problem 14.74" (found Ushakov 2005); "\"Pyber\" \"conjugacy classes\" \"Sylow subgroups\""; "Ushakov conjugacy classes"; "Benesh conjugacy classes"; "k(G) Sylow subgroups number of conjugacy classes upper bound". The queries "Kourovka 14.74", "k(AB) k(A)k(B)" and "Kazarin Sangroniz" returned non-JSON or errors.
- OpenAlex: the Benesh–Van title search (cited_by_count = 0); "Pyber inequality conjugacy classes Sylow"; "number of conjugacy classes coprime product subgroups k(G)"; "class number product of Sylow subgroups Pyber". Further OpenAlex queries were refused because the daily IP budget was exhausted.
- Semantic Scholar API: citations of arXiv:1607.06456 returned 0 citations. Keyword searches returned HTTP 429 (rate-limited), so they were NOT obtained.
- Google Scholar: blocked behind a verification page, NOT obtained.
- StackExchange API (MathOverflow and Math.SE): "Pyber conjugacy classes Sylow"; "number of conjugacy classes Sylow subgroups product"; "k(AB) k(A)k(B)"; "conjugacy classes product of subgroups coprime orders"; "k(G) product k(P) Sylow". No relevant threads.
- Kourovka 21 TeX: grep for 14.74, 14.44, Pyber, k(A)/k(B), k(P_.

## SOURCES CHECKED
- https://arxiv.org/abs/1401.0300 (e-print 21tkt.tex, Nov 2026): 14.74 open with no comment, 14.44 open, Archive 11.43 counterexample, 14.54 answered by Tertooy.
- https://arxiv.org/abs/1607.06456 (full PDF read): S_n and A_n satisfy the inequality, with references only to Apostol, GAP, Huppert, Kourovka 17th ed. and Scott. It contains no other partial results.
- zbMATH Zbl 1103.20011 (Ushakov 2005): rank-1 Lie type estimates motivated by 14.74. Full text not accessed.
- https://arxiv.org/abs/2606.21404 (Tertooy, full PDF grepped): concerns 14.54, with no mention of Sylow products or 14.74.
- https://arxiv.org/abs/1706.09572 (Sambale): k(GA) <= |G| for coprime A <= Aut(G). This is related to coprime-product bounds but is not 14.74 or 14.44.
- Liebeck–Pyber, J. Algebra 198 (1997) (zbMATH hit): k(G) <= n(G)^c, which is not 14.74. Not read in full.
- MathOverflow and Math.SE: nothing relevant.
- No AI-assisted claims about 14.74 were found, either in the Notebook (no AI mark) or in arXiv 2024-2026 searches. General web/blog/AI-news searches were impossible because the WebSearch budget was exhausted.

## NOTES
- Confidence is "med", not "high". The Notebook (Nov 2026) lists 14.74 as open with no comment, and the two known partial papers have essentially no forward citations (S2 and OpenAlex show 0 for Benesh–Van). However, Google Scholar "cited by", general web search and Semantic Scholar keyword search were all unavailable this session, and Ushakov (2005) was not read.
- Benesh–Van cite the problem as "14.71", so searches on "14.74" alone miss them.
- Tractability: a disproof would need a group with no Sylow tower (minimal counterexample: no normal Hall subgroup). If it is solvable, it would also disprove 14.44. Near-equality families exist (D_{3*2^a}, ratio tending to 1), so perturbations of dihedral, semidihedral or quaternion-by-odd groups lacking a Sylow tower (for example S4-like or SL(2,3)-like extensions) are the natural place to hunt. Simple and almost simple groups have huge slack and are very unlikely to give counterexamples.
