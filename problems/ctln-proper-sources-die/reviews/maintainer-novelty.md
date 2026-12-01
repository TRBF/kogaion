# Novelty re-check: ctln-proper-sources-die (external PR), as of 2026-12-01

VERDICT: AMBIGUOUS for the lab's purposes. In the refereed literature the question is still OPEN (confidence medium-high). But the PR's result is NOT NEW: two public GitHub repositories, both unrefereed and apparently AI-pipeline output, posted complete proofs of the same theorem 1-4 days before the PR, with the same proof architecture.
  - Refereed and arXiv literature: no proof found. Lienkaemper's thesis (2022) proves only special cases, and the Curto–Morrison domination theorems are about fixed points only. The claim is NOT a corollary of any published domination theorem, so it is not a KNOWN_RESULT in the literature sense.
  - Public priority: molinzhao27/conjectures, commit df5211b2, 2026-11-27T03:00Z, solutions/ctln_dynamics/ ("Proved OQ 13 (every proper source enters exact e^{-t} decay)"), with Lean file lean_proofs/Conjectures/CTLNDynamics.lean. Also IsaacZhangg/neuro-conjectures, commits 5deebcf7 and e9ed4b68, 2026-11-30T00:19Z and 00:32Z, results/ctln-proper-sources/ ("Proper sources always die in threshold-linear networks: proved for all graphs"), with Lean file lean/NeuroConjectures/CTLNProperSources.lean. The PR is dated 2026-12-01.
  - Net: the PR's proof is not novel. At best it is an independent third proof. Do not credit it as the first resolution. Its bibliography and lit_check.md cite neither repository.

CITATION(S):
- C. Lienkaemper, PhD thesis, arXiv:2209.07583 (2022), Ch. 10: Thm 10.1, Conj 10.2, Prop 10.2, Prop 10.5, Lemma 10.3.
- C. Curto, K. Morrison, arXiv:2301.12638 (Notices AMS 70(4) 2023), Open Question 13.
- K. Morrison, C. Curto, arXiv:1804.01487, Section 3.3.2, Conjecture 2.
- C. Curto, arXiv:2510.05098 (2025), Lemma 3.5, Cor 3.6, Thm 3.7, Lemma 3.8. These are fixed-point results only.
- Prior public (unrefereed) proofs:
  - https://github.com/molinzhao27/conjectures/tree/main/solutions/ctln_dynamics (2026-11-27)
  - https://github.com/IsaacZhangg/neuro-conjectures/tree/main/results/ctln-proper-sources (2026-11-30)

WHAT REMAINS OPEN: nothing in the stated claim, if any of the three proofs is correct. They are elementary. I sanity-read the molinzhao proof and its steps check out line by line: Step 3 gives d' >= delta x_k + eps x_j on E; Step 4 gives r' >= h + (r-1)(-D)/x_j. I did not formally verify any of them. Natural extensions that are still open:
- "dominated nodes die" dynamically. The IsaacZhangg Remark 3 says their proof does not extend to it.
- Exponential rate in general. The molinzhao proof actually gives exact e^{-t} decay after a finite time, which is stronger than the PR's statement.
- Lienkaemper's Conjecture 10.1 (no proper directed cycle implies no dynamic attractor).

BEST KNOWN BOUNDS/PARTIAL RESULTS (literature before the November 2026 GitHub claims):
- Thesis Prop 10.2: "If i is a proper source in G, and i -> j for all vertices j, then lim x_i(t) = 0." This is the special case where the source points to every vertex.
- Thesis Thm 10.1: "Let G be a graph in which every vertex is reachable from a source. Then there is a source j in G such that lim x_j(t) = 0." This says SOME source dies, not every source.
- Thesis Lemma 10.3: a source that is eventually the smallest neuron (x_1 <= x_k + eta for all k) dies.
- Thesis Thm 10.2: DAG CTLNs have no dynamic attractor.
- Thesis, verbatim: "We conjecture that proper sources die in general: Conjecture 10.2. Let j be a source in a graph G. Then lim_{t->inf} x_j(t) = 0." The word "proper" is missing from the displayed statement, as the PR correctly notes.
- Thesis Prop 10.5 (Strong domination), verbatim: "If k strongly dominates j, then for all eta > 0, there exists some T_eta >= 0 such that for all t >= T_eta, x_k(t) + eta > x_j(t)." Def 10.2 says strong domination in a CTLN is the same as graphical domination: (i) i->j implies i->k, (ii) k does not point to j, (iii) j->k. For a proper source j with j->k, condition (i) holds vacuously, so k strongly dominates j and Prop 10.5 applies directly. This is exactly the PR's Step 2 ("catch-up"). The PR's credit to Lienkaemper Prop 10.5 is accurate.
- Thesis Cor 9.1: liminf of total activity >= theta/(1+delta). This gives the non-strict form of the PR's Step 1.
- Curto 2510.05098 Lemma 3.5: if k input-dominates j, then -x_j + y_j <= -x_k + y_k pointwise on the orthant. This is the vector-field inequality behind Step 2. Cor 3.6 and Thm 3.7: a dominated j is in no fixed point and can be removed without changing FP. All of these are static fixed-point statements, with no dynamic conclusion.
- Curto–Morrison 2023, OQ13, verbatim: "although the sources Rule 4(i) guarantees that proper sources do not appear in any fixed point support of FP(G), this alone does not imply that the activity at such nodes converges to zero." The authors themselves rule out "corollary of the domination/sources rule". So the answer to Q3 is: NOT a corollary of a published theorem.

QUERIES RUN (all 2026-12-01):
1. local pdftotext + grep of arXiv:2209.07583, 2301.12638, 1804.01487, 2510.05098 for "proper source|source.*die|Conjecture 10|Proposition 10|Lemma 10|Theorem 10|Open Question|dominat"
2. WebSearch: "proper source" threshold-linear network activity converges to zero proof
3. WebSearch: CTLN "proper sources" die conjecture proved 2025
4. WebSearch: arXiv 2026 combinatorial threshold-linear networks Curto Morrison dynamics
5. WebSearch: "dominated node" threshold-linear network activity decays to zero dynamics theorem
6. WebSearch: Lienkaemper "proper sources" CTLN "Open Question 13" solved
7. WebSearch: "threshold-linear" "source" neuron "dies" Curto Morrison 2026 arXiv
8. Semantic Scholar API: forward citations of arXiv:2301.12638, 1804.01487, 2209.07583, 2510.05098
9. local grep of the full text of citers and recent CTLN papers 2506.06234, 2603.28873, 2606.00373, 2410.11012, 2606.07336, 2606.23874, 2511.05517, 2212.08211, 2607.21396 for "proper source|sources die|open question 13|conjecture 10.2|dominat.*converge"
10. arXiv export API: all:"proper source" AND all:threshold. Returned empty, possibly a rate limit or block, so treat this query as not run.
11. arXiv export API: abs:"threshold-linear" sorted by date. Returned empty, same caveat.
12. gh search code "proper source CTLN"; gh search code "proper source" "threshold-linear"; gh search code "proper sources die"; gh search repos "CTLN threshold-linear"; gh search repos "open problems claude conjectures" (created after 2026-10-01)
13. gh api commit history and file contents for molinzhao27/conjectures and IsaacZhangg/neuro-conjectures
14. WebFetch arXiv:2607.07779 and arXiv:2611.41786 (from search hits)
NOT done: Google Scholar (no direct access), zbMATH Open, Curto lab publications page, MathOverflow, the Tao/Kalai blogs, and checking the Lean files of the GitHub repos for statement fidelity.

SOURCES CHECKED:
- arXiv:2209.07583 (Lienkaemper thesis) Ch. 10: partial results only (Prop 10.2, Thm 10.1, Lemma 10.3). Conj 10.2 is left open. Prop 10.5 equals the PR's Step 2.
- arXiv:2301.12638: OQ13 verbatim; says the sources rule does not imply dynamic death.
- arXiv:1804.01487 Section 3.3.2: "Conjecture 2. Proper sources always die and are never active in an attractor of a network." Rules 2(a) and 2(b) are fixed-point only.
- arXiv:2510.05098 (Curto 2025): domination theorems are fixed-point only (Lemma 3.5, Cor 3.6, Thm 3.7, Lemma 3.8). Nothing on source dynamics.
- arXiv:2410.11012 (Londono Alvarez thesis): only a fixed-point source rule (around line 1163).
- arXiv:2506.06234 (Lienkaemper–Ocker 2025), 2603.28873, 2606.00373 (Zang–Curto), 2606.07336, 2606.23874, 2511.05517, 2607.21396 (Geneson), 2212.08211: no proper-source dynamics result.
- Semantic Scholar citers of all four key papers, reviewed by title: nothing relevant beyond the above.
- arXiv:2607.07779 (LLM formal-math survey) and arXiv:2611.41786 (Avram, threshold networks): no mention of CTLN or sources.
- github.com/molinzhao27/conjectures, solutions/ctln_dynamics/{solution.md,proof.tex,proof.pdf} (repo created 2026-11-26, commit 2026-11-27): full proof of OQ13 for delta>0, 0<eps<=1. Same architecture as the PR: (1) total-activity threshold via Gronwall; (2) trap {x_j <= m} with exact e^{-t} decay; (3) the out-neighbour catches up via d = x_k - x_j; (4) a contradiction from the growth of the ratio x_k/x_j. The PR uses log(x_j/x_k) + alpha x_j instead of the ratio blow-up. Lean file claimed, with zero sorry.
- github.com/IsaacZhangg/neuro-conjectures, results/ctln-proper-sources/ (2026-11-29/30): full proof of OQ13 via a more general TLN Theorem 2, giving an O(1/t) bound and exponential decay in one case. Lean proof marked as building. Its own NOVELTY.md judged the problem open on 2026-11-29.

NOTES:
- Statement fidelity: the PR's target (the proper-source version, eps<1 only) matches OQ13 and MC Conjecture 2, first clause. The PR correctly flags the missing "proper" in thesis Conj 10.2.
- Scope of the PR's corollary: the Corollary ("x_j = 0 on compact invariant sets") addresses the second clause of MC Conjecture 2 ("never active in an attractor"). That part is not in the Lean formalization.
- Lean caveat in the PR: "Trajectories are assumed (a hypothesis), not constructed". This is fine for the theorem but should be stated in any claim.
- The PR's lit_check.md is a self-described scout check. It missed both GitHub repos, which are findable with gh search code "proper source" and with plain web search (search 3 surfaced molinzhao27/conjectures). The PR should be required to cite them and to downgrade the claim from "answers OQ13" to "an independent proof of OQ13, after [molinzhao27, 2026-11-27] and [IsaacZhangg, 2026-11-30]", or the lab should decline it as non-novel.
- None of the three proofs is peer reviewed. The literature-level status (no refereed or arXiv resolution) is OPEN as of 2026-12-01. Caveats: the arXiv API returned nothing, and Google Scholar and zbMATH were not checked.
