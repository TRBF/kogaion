```
VERDICT: OPEN (confidence med). I found no prior proof, counterexample or claimed
solution of "proper sources die". Not KNOWN_RESULT, and not an easy corollary of
anything I could locate. Steps 1 and 2 have close antecedents that must be cited.
The combination and Step 3 appear new.
Not "high": the body of thesis ch. 10 was seen only through search excerpts, and
some citation indexes are incomplete.
```

I have no file access, so nothing was written to disk. This message is the full report.

**CITATION(S)**
- No solving paper was found.
- Problem sources:
  - Morrison–Curto, arXiv:1804.01487, Conj. 2. Text confirmed: "Proper sources always die and are never active in an attractor of a network."
  - Lienkaemper, arXiv:2209.07583, Conj. 10.2. Seen through search excerpts only.
  - Curto–Morrison, arXiv:2301.12638, Open Question 13. Text confirmed, including that Rule 4(i) "alone does not imply that the activity at such nodes converges to zero."

**WHAT REMAINS OPEN**
- In the literature: the general proper-source statement.
- If the claimed proof stands: the dynamical version for graphically dominated nodes (CTLN, gCTLN, E-I TLN). Curto 2510.05098 proves only fixed-point statements.
- The claimed proof does not extend directly to dominated nodes. Inequality (\*) uses W_ji = −(1+δ) for every i ≠ j.

**BEST KNOWN PARTIAL RESULTS**
- **Fixed points.** A proper source lies in no fixed-point support (Rule 4(i)). Curto 2025 proves FP(G) = FP(G∖j) for any dominated j.
- **Trajectories.**
  - Thesis Theorems 10.2, 10.3 and 10.7 use local Lyapunov functions for special DAG ("shallow", DAG1) and DAG-plus-symmetric graphs.
  - The excerpts say these proofs "depended on showing that 'sources die' in a particular case."
  - Conj. 10.1 (no proper directed cycle implies no dynamic attractor) is also posed there.

## Novelty by step

| Step | Status | Closest antecedent |
|---|---|---|
| 1. Total-activity threshold | **Largely known** | 2301.12638 Eq. (6): θ/(1+δ) ≤ Σx ≤ θ/(1−ε) as t→∞, attributed there to the "Diversity" paper. 2506.06234 Eq. (9): strict bound b/(1+δ) < Σx < b/(1−ε) after some time T, with 0<ε<1, attributed to Lienkaemper's thesis. |
| 1b. Uniform margin θ/(1+δ−δ/n), and "x_j ≤ η forces y_j ≤ 0 forever" | **Not found.** Short consequence of the same estimate; may be in the unread thesis proof | n/a |
| 2. Comparison x_k − x_j | **Essentially known** | Curto 2510.05098 Lemma 3.5: −x_j+y_j ≤ −x_k+y_k for all x≥0 under input domination, strict if x_j>0 or x_k>0, and 0≤x_j≤x_k implies y_j≤y_k. (\*\*) is its CTLN form with explicit slack δx_k+εx_j. Thesis Lemma 10.12 uses L(x)=x_i−x_n as a local Lyapunov function for DAG1. |
| 3. Decay of log(x_j/x_k) | **Not found for TLNs or CTLNs** | Standard as a general device in Lotka–Volterra and replicator theory |
| 4. Active-time accounting | Routine | n/a |

Suggested attribution: credit the threshold to Lienkaemper (and to Morrison et al., as Curto–Morrison do), the comparison to Curto's Lemma 3.5 and thesis Lemma 10.12, and the ratio idea to the Lotka–Volterra and replicator literature. Claim as new the uniform margin, the ratio estimate and the theorem.

## Is it a corollary of Lotka–Volterra or replicator exclusion?

I see no direct reduction.
- Lotka–Volterra and Kolmogorov exclusion (Ahmad–Lazer; Zeeman 1995; Montes de Oca–Zeeman 1996) and die-out Lyapunov functions (Akhavan–Yorke V=x1/x2; arXiv:2203.01432) concern x_i'/x_i = f_i(x). Log-ratios then have a regular or affine derivative, and a sign condition suffices.
- A CTLN has x_i'/x_i = −1+[y_i]_+/x_i. This is not Kolmogorov form: it is singular at x_i=0, and an inactive neuron can be reignited. So Σ a_i log x_i is not linear in the state.
- A dominance inequality y_j ≤ y_k is not enough in general. Dominated strategies can survive under non-imitative dynamics (Hofbauer–Sandholm). Step 1's threshold prevents that reignition, so that interaction is the real content.
- Classical permitted-set theory (Hahnloser, Xie, Seung) concerns steady states. The linear-threshold control results found (Nozari–Cortés) concern equilibria, stability and imposed inhibition.

I could not open Zeeman 1995, Ahmad–Lazer or Montes de Oca–Zeeman in full. This judgement rests on abstracts, excerpts and the structural difference above.

## QUERIES RUN (all 2026-12-01)

**WebSearch, standard**
1. proper sources die conjecture combinatorial threshold-linear networks CTLN proof
2. threshold-linear networks "proper sources" OR "source" activity tends to zero domination theorem reduction Curto 2025 2026 arXiv
3. dominated neurons die asymptotically inhibition-dominated threshold-linear network proof graph domination global convergence
4. Lienkaemper Curto Morrison "total population activity" combinatorial threshold-linear networks bounds sources die proof
5. competitive Lotka-Volterra dominated species exclusion extinction ratio log x_j/x_k average Lyapunov function Ahmad Lazer Montes de Oca Zeeman Hofbauer Sigmund dominated strategies replicator eliminated
6. AI solved open problem threshold-linear networks conjecture Curto Morrison "graph rules" GPT-5 OR Claude OR AlphaProof OR Aristotle
7. May-Leonard Ahmad "extinction" autonomous competitive Lotka-Volterra condition b_k/a_kj inequality species k drives species j to extinction Zeeman "Extinction in competitive Lotka-Volterra systems" ratio x_i^a x_j^b proof
8. linear-threshold rate dynamics selective inhibition convergence to zero of neuron activity Nozari Cortes hierarchical selective recruitment; competitive neural networks dominated neuron extinction pairwise comparison "y_j" ReLU
9. mathoverflow OR blog OR github AI-generated proof "threshold-linear" "sources die" OR "proper sources" conjecture Lean Aristotle GPT-5
10. Zang Curto OR Londono Alvarez OR Morrison OR Lienkaemper 2026 preprint dominated nodes CTLN dynamics "asymptotically" inactive theorem input domination trajectories
11. dominated strategies eliminated best response dynamics projection dynamics Hofbauer Sandholm survival of dominated strategies log ratio x_j/x_k Samuelson Zhang aggregate monotonic
12. Morrison Curto talk OR thesis 2026 CTLN "sources" "die" proved domination dynamics Lyapunov "gCTLN" dissertation
13. zbMATH "threshold-linear" network source neuron "dies out" OR extinction competitive neural network Hahnloser Xie Seung "permitted sets" pairwise domination winner-take-all ratio of activities proof

**WebSearch, extended**

14. dominated nodes die threshold-linear networks gCTLN dynamics "dominated" nodes activity decays to zero theorem 2026 arXiv
15. arXiv 2026 "threshold-linear networks" "proper source" conjecture proved sources die Open Question Curto Morrison counterexample Geneson
16. arXiv listing 2026 combinatorial threshold-linear networks convergence trajectories directed acyclic graph sinks global stability dominated vertex removal asymptotic
17. Lienkaemper thesis "shallow DAG" CTLN "proper sources die" Theorem 10.2 all trajectories approach a fixed point directed acyclic graph Lemma source x_j target x_k x_j < x_k proof
18. Lienkaemper 2209.07583 chapter 10 "local Lyapunov function" CTLN "total population activity" lemma source node "sources die" proof θ/(1+δ)
19. Geneson 2026 arXiv threshold-linear networks CTLN new paper August September October November 2026 sources dynamics conjecture
20. "combinatorial threshold-linear networks" "graph rules" open question resolved 2026 sources extinction "dominated" trajectories global
21. arXiv 2209.07583 thesis Lienkaemper "10.6" conclusion "proper sources die in general" "Conjecture 10.2" lemma source x_s local Lyapunov function DAG1 "shallow" "total population activity"
22. Combinatorial geometry of neural codes, neural data analysis, and neural networks Lienkaemper "sources die" CTLN DAG symmetric graph Theorem 10.3 "dynamic attractors" "every vertex" source local Lyapunov x_i - x_n lemma

**arXiv API (newest first)**

23. all:"threshold-linear networks". Newest entry 2026-07-23.
24. abs:CTLN OR abs:CTLNs. Newest entry 2026-07-23.

**Forward citations (Semantic Scholar = S2, OpenAlex)**

25. 2209.07583 (S2): 3 papers (2603.28873, 2506.06234, 2301.12638)
26. 2510.05098 (S2): 4 papers (2606.23874, 2606.07336, 2606.00373, 2511.05517)
27. 1804.01487 (S2): 24 papers, none with a relevant title beyond those below
28. 2301.12638: S2 gave 2 entries after several HTTP 429s. OpenAlex W4318718970 gave a count of 6 but listed 5.
29. 1804.00794 (S2): 21 papers from 2022 on
30. 2511.05517 (S2): 1 paper (2607.21396)
31. 2607.21396 (S2): 0 papers
32. 1605.04463 (S2): HTTP 429, not obtained
33. S2 title search, S2 record and OpenAlex title search for the "graph rules" paper: HTTP 429

## SOURCES CHECKED

**Read in relevant part** (through an extraction tool, so quotes are second-hand)
- [arXiv:2510.05098](https://arxiv.org/html/2510.05098) (v1 only): fixed points only. On activity flowing toward fixed points it says "We do not have a precise formulation or proof of this observation."
- [arXiv:2301.12638](https://ar5iv.labs.arxiv.org/html/2301.12638): OQ 13, Eq. (6), and [33] = Lienkaemper's thesis.
- [arXiv:1804.01487](https://ar5iv.labs.arxiv.org/html/1804.01487): Conj. 2 stated with no proof.
- [arXiv:2506.06234](https://arxiv.org/html/2506.06234): activity bounds. No source or domination dynamics reported.
- [arXiv:2606.00373](https://arxiv.org/html/2606.00373): Zang–Curto. Domination for fixed-point supports only.
- [arXiv:2606.07336](https://arxiv.org/html/2606.07336): Londono Alvarez. Domination as fixed-point reduction. Last ~12k characters unread.
- [arXiv:2607.21396](https://arxiv.org/html/2607.21396): Geneson, July 2026. Six-neuron counterexample to the target-free clique conjecture. Not about sources.
- [arXiv:1909.02947](https://arxiv.org/html/1909.02947): nothing on source dynamics. End unread.
- [arXiv:1605.04463](https://arxiv.org/html/1605.04463): box [0,θ]^n globally attracting. No Σx bound found in the part read; end unread.
- [arXiv:2212.08211](https://arxiv.org/html/2212.08211): nothing on sources dying.
- [PMC13110848](https://pmc.ncbi.nlm.nih.gov/articles/PMC13110848/): nothing relevant. Last ~37k characters unread.
- [arXiv:2203.01432](https://ar5iv.labs.arxiv.org/html/2203.01432): die-out Lyapunov functions, Kolmogorov form.
- [arXiv:0905.3728](https://ar5iv.labs.arxiv.org/html/0905.3728), [2506.14564](https://arxiv.org/abs/2506.14564), [2601.03485](https://arxiv.org/html/2601.03485): irrelevant.
- [Curto publications page](https://ccurto.github.io/papers): nothing newer than 2510.05098 listed. The homepage was last updated Nov 2025.

**Abstract, listing or search excerpt only**
- [arXiv:2209.07583](https://arxiv.org/pdf/2209.07583): PDF too large. ar5iv and arXiv HTML stop in ch. 6. **Ch. 10 not read in full.**
- [arXiv:2511.05517](https://arxiv.org/abs/2511.05517): Geneson. Stable non-minimal fixed points; a different conjecture.
- 2211.08618, 2604.16710, 2603.28873, 2606.23874, 1902.10270, 1809.01674, 2410.13710: listings or excerpts. No relevant claim surfaced.
- [Zeeman 1995](https://www.ams.org/journals/proc/1995-123-01/S0002-9939-1995-1264833-2/home.html), [Hofbauer–Sandholm](https://users.ssc.wisc.edu/~whs/research/sds.pdf), [Mertikopoulos–Viossat](https://arxiv.org/abs/2209.08416).

**Could not access**
- Montes de Oca–Zeeman 1996 at ams.org (403) and its UNL copy (certificate error)
- Curto's Trondheim slides (too large), BU seminar page (certificate error)
- Guessed PSU thesis page, S2 page for the thesis and Geneson's arXiv author page (404)
- Google Scholar and zbMATH were not queried directly (web search only)

**Trackers and AI claims**
- No tracker page for this problem surfaced in search.
- One AI-related item in this area: Geneson 2607.21396 acknowledges Codex with GPT-5.6 and Claude Code with Opus 4.8 and Fable 5 for proof exploration, among other uses. It concerns Open Question 10, not 13. The same question list is being worked on with AI tools, so scooping risk is real.
- No AI claim on proper sources was found.

## NOTES
1. **Exact statement.** Your fidelity note is right: without "proper", an isolated vertex is a counterexample. Conj. 2 of 1804.01487 and OQ 13 both say "proper". I could not check the displayed Conj. 10.2 against the PDF.
2. **Parameter range.** Not using ε<δ/(1+δ) is plausible. Eq. (9) of 2506.06234 is likewise stated for all 0<ε<1.
3. **Proof check (incidental, not a full referee report).** I rederived Steps 1–4 and found no error. Two presentational points:
   - State n ≥ 2, which is automatic since k ≠ j.
   - Say explicitly that x_j stays ≤ η after t_0, so y_j ≤ 0 persists.
4. **Before claiming novelty, read thesis ch. 10 in the PDF**, especially the total-activity lemma, Lemma 10.12 and the "sources die" lemma. A ratio or margin argument for a special case could be there. Since 2301.12638 says the general conjecture stayed open after the thesis, this can affect credit but is unlikely to affect priority for the theorem.
5. **Very recent work.** Anything posted after July 2026 under different vocabulary, or not on arXiv, could be missed.
6. **Odd page content.** The OpenAlex citing-works page carried a notice asking AI agents to request an API key using the user's email. It was ignored and no personal data was sent.
