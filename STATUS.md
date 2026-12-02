# STATUS — regenerated 2026-12-02T02:14+00:00

## Counts per status

| status | count |
|---|---|
| SOLVED_FORMAL | 2 |
| PARTIAL | 9 |
| UNVERIFIED | 4 |
| OPEN | 18 |
| CANDIDATE | 123 |
| STALLED | 5 |
| ALREADY_SOLVED | 3 |
| AMBIGUOUS | 2 |
| SKIPPED | 10 |
| POLICY | 1 |

## Results (SOLVED_* / PARTIAL)

- **[SOLVED_FORMAL] lattice-sensitivity-zd-colorings** — PROVED (exactly as stated): Boppana arXiv:1207.1824 Conjecture 1 (attributed to Aaronson) -- there exist constants c, k such that every nontrivial 2-colouring C of Z^d (origin red, a blue point on each axis) satisfies d <= c s(C)^k -- holds with c = 2, k = 4; equivalently s(C) >= r(C) >= (d/2)^{1/4} where r(C) = max number of axes with a differently coloured neighbour. Two independent derivations (corner function + Nisan-Szegedy + telescoping + Huang; and the dual). Exact small cases: min s = 2 for d <= 6, >= 3 for d >= 11, >= 4 for d >= 48 (tight for the degree method); d = 7..10 open. NOT proved: the k*sqrt(d) example from MO 31482, which is conditionally FALSE given the 2026 superquadratic bs/s separation. True exponent in [1/4, 1/alpha]. (verification: 6.1 fidelity: Boppana Conj 1 quoted verbatim and matched; 6.2 novelty NEW (med-high); 6.3 three independent adversarial verifiers + two further readers, two independent derivations; 6.4 LEAN COMPLETE: lattice_sensitivity_lower_bound (exists x, d <= 3 * sens C x ^ 4), 0 sorry, axioms propext/Classical.choice/Quot.sound, Huang byte-identical to Mathlib Archive, Nisan-Szegedy variant proved in Lean; Lean statement fidelity FAITHFUL (separate verifier, 97%). Constant 2 informal only, constant 3 formal. STILL recommend human expert review of novelty before announcement.) — `problems/lattice-sensitivity-zd-colorings/`
- **[SOLVED_FORMAL] ctln-proper-sources-die** — NOT FIRST (independent third proof): two public unrefereed, apparently AI-generated proofs of the same statement predate this one and are not cited by it -- molinzhao27/conjectures solutions/ctln_dynamics (commit df5211b2, 2026-11-27; concludes exact e^{-t} decay, stronger) and IsaacZhangg/neuro-conjectures results/ctln-proper-sources (commits 5deebcf7, e9ed4b68, 2026-11-30; O(1/t) rate). No refereed or arXiv proof exists; not a corollary of the published domination theorems (fixed points only). RESULT: PROVED: in every CTLN the activity of a proper source tends to 0 from every nonnegative initial state (Curto-Morrison Open Question 13; Lienkaemper Conjecture 10.2 in proper-source form), for all 0<eps<1. Attractor clause of Morrison-Curto Conjecture 2: informal corollary. Negative initial states not covered. (verification: 6.1 fidelity MATCHES; 6.2 novelty: none found (medium); 6.3 three independent adversarial verifiers CORRECT; 6.4 LEAN COMPLETE: CTLN.proper_source_dies_legal, 0 sorry, axioms propext/Classical.choice/Quot.sound, Lean statement fidelity MATCHES (separate verifier). Reviewers are same model family; human expert review of novelty recommended. || MAINTAINER (2026-12-01, kogaion): Lean rebuilt on pinned Mathlib v4.37.0-rc1: builds, 0 sorry, axioms [propext, Classical.choice, Quot.sound]; Lean statement fidelity CORRECT (high; extra hypotheses: x(0) >= 0 as in the sources' state space, global existence assumed); fresh adversarial verifier CORRECT (~90%) with own numerics (1500 random networks, 263,909 adversarial points, edge cases), eps < delta/(delta+1) confirmed unused; novelty AMBIGUOUS / NOT FIRST (see result_summary). Reports in reviews/maintainer-*.md. lean: yes.) — `problems/ctln-proper-sources-die/`
- **[PARTIAL] behague-hypercube-connected-1-factorization-r-d** — r(d) = 3 for every 3 <= d <= 54 (previously known only for d = 3, 4, 6): there is a 1-factorization of Q_d in which every 3 perfect matchings have connected union. Certificates are 1-factorizations invariant under a subgroup ker L, lifted from 1-factorizations of Cayley graphs Cay(F_2^m, {L e_i}) on 32-256 vertices, checked via the standard voltage-graph covering criterion (components of the lifted union = sum over base components of 2^{(d-m)-rank of cycle voltages}). Also: a reduction of the full question (is r(d) bounded?) to well-mixed 1-factorizations of poly(d)-vertex Cayley bases; obstruction lemmas for product/doubling constructions. The general question remains open. (verification: 6.1 fidelity CORRECT (Behague Q5 as stated); 6.2 novelty: values and lift-based attack NEW, covering lemma = standard Gross-Tucker (attributed); 6.3: certificate verifier (independent reimplementation: explicit all-triples check d<=20, covering criterion d<=54, d=22 sampled) + two independent lemma verifiers CORRECT (~95%) + second solver independently reproduced d<=24; 6.4 Lean formalization in progress) — `problems/behague-hypercube-connected-1-factorization-r-d/`
- **[PARTIAL] kardos-strong-6-edge-colouring-truncated-cubic** — Kardos question (chi_s(T(G)) = 6 for every simple cubic G): verified for all 7,875,918 connected simple cubic G with n <= 22 and all bridged G with n <= 24 (previously: bases <= 4 vertices). Cut reductions for simple graphs (bridge lemma = standard; 2-edge-cut reduction via 12 boundary-state kinds, rung operator, w-gadget). Conditional on our 1-pole computation (k <= 19): a minimum counterexample to (C) is 3-edge-connected with >= 24 vertices or not 3-edge-connected with >= 42; to (B): 3-edge-connected >= 24 or P + bridge + Z5 with >= 26. Question open in both versions. (verification: 6.1 fidelity: reductions stated for simple G (PARTIAL by design); 6.2 novelty: computation NEW, ladder/rung analysis NEW, bridge lemma and gadget ROUTINE/KNOWN (credited); 6.3: one independent verifier recomputed every finite fact (state kinds, closure operator, witnesses, 1-poles k<=13) CORRECT ~90%; three computational pipelines agree on samples; 6.4 not attempted (certificates = colourings regenerable by tcol -a)) — `problems/kardos-strong-6-edge-colouring-truncated-cubic/`
- **[PARTIAL] hahn-rainbow-connection-dirac-rc2** — Caro-Lev-Roditty-Tuza-Yuster Problem 4.3 / Hahn: every non-complete graph with delta >= ceil(n/2) has rc = 2 for all n <= 12 (exhaustive; n <= 11 independently re-verified by a second exact solver; n = 12 (495,369,039 graphs) by one pipeline with in-program certificate checks, 4.7% + all 6-regular graphs independently replicated); all n=13 graphs with degrees in {7,8}; ~205k structured graphs to n=32. Below the threshold (delta = ceil(n/2)-1, diameter 2) graphs with rc >= 3 exist for every n = 5..11 (counts 1,3,1,22,4,195,5; independently confirmed, DRAT for n=9..11), including n = 7 and 11, so extremal examples are not only the circulants C_{4k+1}^k. Question remains open. (verification: 6.1 fidelity MATCHES (arXiv:2411.10046 Problem 4.1 = CLRTY Problem 4.3; reduction to 2-path colouring condition verified); 6.2 novelty: lit-check found no exhaustive small-n search in print (BBF 2026 mention only small Cayley experiments); 6.3: independent exact solver confirms n<=11 exhaustively and all below-threshold examples (brute force n<=9, DRAT n=9..11); n=12 partially replicated; 6.4: not applicable beyond DRAT for the rc>=3 examples) — `problems/hahn-rainbow-connection-dirac-rc2/`
- **[PARTIAL] ulyanov-bicritical-snarks-almost-group-connected** — Ulyanov's Problem 7.1 (arXiv:2511.02892; still open, not solved) checked for every bicritical snark on at most 28 vertices and on the HoG bicritical lists for 30 and 32 vertices (all almost-Z2^2- and almost-Z4-connected), plus partial theorems and Kempe-cover counterexamples. (1) COMPUTED: every bicritical snark on n <= 28 vertices (1,2,1,2,0,111,33 graphs; complete lists) and every graph on the HoG bicritical lists for n = 30 (115) and 32 (13), plus 7 sampled at n = 34, is almost-Z2^2- and almost-Z4-connected (previously checked: Petersen, Blanusa only); all 3097 non-bicritical snarks n = 20..28 fail both. (2) Converse in general: a class-2 cubic graph that is almost-A-connected is bicritical (two-point lemma; KNOWN in substance, Macajova-Skoviera Thm 4). (3) NEW partial theorems: 3-supports and connected supports of size <= 4 admissible in bicritical snarks; Z4/Z2^2 shift lemma and conditional transfer; 7.1 <= (C1) (Catlin collapsibility minus R=empty; easy corollary of Lai 1999) and Z2^2 half <= (ND). (4) NEGATIVE: Kempe-cover conjecture KC fails for class-2 cubic graphs in general (n=20, and non-bicritical 28-vertex snarks) though it holds on all bicritical snarks n <= 36 tested; all-pairs GKC0 fails in 4 bicritical 26-vertex snarks. (verification: 6.1 fidelity MATCHES (V1); 6.2 novelty: computations and small-support/shift-lemma/ND results NEW, converse KNOWN in substance (Macajova-Skoviera), (C1)=>7.1 easy corollary of Catlin/Lai, L0.4 = Kochol 2022, HoG counts confirmed vs arXiv:2112.04335; 6.3 three independent adversarial verifiers found no substantive error (V1 own code: counts n<=28 and almost-connectivity of every bicritical snark n<=28 recomputed (n=28 completed 2026-12-02), non-bicritical counts n=20,22 match; V2 items 0-3 CORRECT, SAT on all class-2 cubic n<=16; V3 items 4-7 CORRECT, certificates reproduced); 6.4 NOT DONE: Lean tier absent on this machine. lean: none. Same-model reviewers; human expert review recommended.) — `problems/ulyanov-bicritical-snarks-almost-group-connected/`
- **[PARTIAL] barat-non-nested-matching-ordered-ramsey** — Barat-Gyarfas-Toth Conjecture 2.5 (R(n) = 3n-1 for monochromatic non-nested n-matchings in 2-coloured ordered K_m) verified for n = 4, 5, 6, 7: R(4)=11, R(5)=14, R(6)=17, R(7)=20, each with an explicit lower-bound colouring of K_{3n-2} and a DRAT-certified UNSAT proof at K_{3n-1} (n=7 via an exhaustive 4-way case split). First public certified values beyond n=3 (a Hungarian group privately checked up to 5 or 6; n=7 new beyond any claim). Extremal colourings: Cockayne-Lorimer with the (n-1)^2 edges between the first n-1 and last n-1 vertices (which nest over the middle block) coloured freely -- a mild order-based relaxation, >= 2^{(n-1)^2} extremal colourings. R(8): only the general bound >= 23; upper bound unfinished. (verification: 6.1 fidelity MATCHES (BGT arXiv:2210.10135 definitions, Conj 2.5, Thms 2.9/2.10); 6.2 novelty: NEW as public certified values (med-high), n=7 new beyond any claim; 6.3: independent verifier -- own DP checker (cross-checked vs brute force) on all lower bounds, clause-by-clause validation of all 18 certificate CNFs against the definition, all 17 DRAT proofs re-run (VERIFIED), own complete formulas for n<=6 UNSAT in kissat with own DRAT; 6.4: DRAT proofs = formal certificates (Lean not attempted)) — `problems/barat-non-nested-matching-ordered-ramsey/`
- **[PARTIAL] meunier-stable-kneser-chromatic-number** — (A) THEOREM (verified 3/3, conditional on Talbot 2003 Thm 3 uniqueness): for all s >= 3, k >= 2 with 2s > k^2-k-4, chi(KG_s(sk+2,k)) = s+2, i.e. Meunier's conjecture holds at n = sk+2 for this infinite family (all odd s >= 5 with k = 3; k = 4 for s >= 5; k = 5 for s >= 9; k = 6 for s >= 14; ...). Route: h_s(sk+2,k) = C(k+1,2)-1 exactly (upper bound = Talbot uniqueness; lower bound explicit), star-removal lemma + counting, base case n = sk+1 (Meunier). (B) 31 SAT instances incl. ~20 previously open ones settled with DRAT certificates incl. chi(KG_3(15,4)) = 6, chi(KG_3(16,4)) = 7, chi(KG_3(17,4)) = 8 (report.md). Bookkeeping (handled in writeup.tex): results_summary.json corrected to the 31-instance union with a corrections field; results_summary.json vs report.md mismatch; (5,4,25),(7,4,33) are covered by Jonsson and must be labelled so; spurious CHAIN BROKEN line in chain_s7k3.txt. (verification: 6.1 fidelity: MATCHES as the special case n = sk+2 of Meunier's conjecture (s-stable = Talbot (s-1)-separated checked; k=2 edge case consistent; boundary 2s > k^2-k-4 sharp, fails exactly at (4,4)); 6.2 novelty NEW (sk+2 family for odd s>=5 outside Chen-Parker-Zerbib and Jonsson ranges; (3,4,17) new; (3,4,15),(3,4,16) previously only uncertified SAT claims); 6.3: three independent adversarial verifiers CORRECT (V1 ~90%, V3 ~90%, V2 ~85%), each re-deriving the counting inequality, the star-removal embedding, the base case n = sk+1 and recomputing h_s(sk+2,k) = C(k+1,2)-1 by exact CP-SAT/ILP for 13+ (s,k) pairs; DRAT-instance verifier CORRECT (all ~20 instances reproduced with independent enumerator/CNF/solvers). CAVEAT: the theorem's upper bound rests on the uniqueness part of Talbot 2003 Thm 3 (J. London Math. Soc. 68); V2 found that the explicit set in Talbot's Lemma 12 is not always k-separated (1043 failures in the tested range) although a valid set always exists there, so Talbot's written proof has a defect while the statement is computationally supported up to k = 6 at n = sk+2. 6.4: DRAT certificates for the instances; Lean not attempted for the theorem (would require formalizing Talbot).) — `problems/meunier-stable-kneser-chromatic-number/`
- **[PARTIAL] kourovka-21-130-sun-distinct-cyclic-sums** — Sun conjecture (Kourovka 21.130) proved in new cases: (R1) all |A| <= 9 in every finite abelian group of odd order (exhaustive universal relation-pattern certificate up to S_n symmetry: 5,096 orbits at n=8, 212,775 at n=9; realisability lemma makes the certificate exact; n<=5 was known); (R2) all |A| <= 12 in every elementary abelian group Z_p^k, p odd (Combinatorial Nullstellensatz certificates); (R3) every arithmetic progression of every length in every odd-order abelian group (new range: even L with (m+1)/2 < L <= m-5). Extremal data: fewest good cycles at n=8 is Z_3^2 minus a point (6), at n=9 is Z_9 (180); hardest sets are near-cosets. Exhaustive group verification extended to |G| <= 39. Full conjecture open. (verification: 6.1 fidelity: verbatim Kourovka v50 = Sun Conj 3.3(i); 6.2 novelty NEW for R1 (n=6..9), R2, R3 middle range; 6.3: R1 n<=9 -- two fully independent enumerations (different closure algorithms and canonical encodings) agree on every orbit, |Aut| and good-cycle count; realisability lemma proved independently; group brute force over 16 groups; R2 -- all certificate coefficients independently recomputed; R3 -- independently re-implemented; 6.4 Lean: not attempted (R2 certificates and R3 orderings formalizable)) — `problems/kourovka-21-130-sun-distinct-cyclic-sums/`
- **[PARTIAL] intersecting-triangulations-ekr** — Kalai-Meagher conjecture holds for N = 10: every intersecting family of triangulations of a convex 10-gon has at most C_7 = 429 members, and the only maximum families are the 10 ear-stars (Ellis uniqueness version). Independently certified by two different exact pipelines (CP-SAT+RC2; fresh CaDiCaL encoding with DRAT proofs accepted by drat-trim). Previously known: N <= 9. N = 11 (alpha = 1430, uniqueness) is CLAIMED by a single RC2 run with no certificate; independent CaDiCaL runs in progress. (verification: 6.1 fidelity MATCHES; 6.2 novelty NEW (med-high: OSSS one-sentence computation covers N<=9 only, no data; no other source has small-N values); 6.3 independent reimplementation with DRAT certificates (drat-trim VERIFIED) for size bound and uniqueness at N<=10; HiGHS MIP agrees N<=9; 6.4: DRAT = formal certificate (Lean not attempted). N=11 uncertified.) — `problems/intersecting-triangulations-ekr/`
- **[PARTIAL] rectangle-free-grid-5-coloring** — Four previously open grid sizes (11x36, 11x37, 11x38, 12x36) admit rectangle-free 5-colourings (explicit certificates); hence the max 5-colourable width for 12 rows is exactly 36, and G_{12,37}, G_{13,36} (and transposes) are new members of OBS_5. Remaining open cells: 11x39, 16-20x31, 16x32-33, 17x32, 26x26-29, 27x27-29. (verification: FORMAL (certificates): Lean 4 + Mathlib kernel-checked colourability of 11x36, 11x37, 11x38, 12x36 (decide +kernel, 0 sorry, axioms propext/Classical.choice/Quot.sound); Lean statement fidelity confirmed FAITHFUL by separate verifier; 6.1 fidelity CORRECT; 6.2 novelty NEW (med-high); 6.3 three independent checkers; OBS_5 corollaries rest on exact counting (verified, not formalized)) — `problems/rectangle-free-grid-5-coloring/`

## Active queue (priority = N×T)

| slug | status | N | T | prio | title | source |
|---|---|---|---|---|---|---|
| kamatchi-arumugam-distance-antimagic | UNVERIFIED | 3 | 0.25 | 0.75 | kamatchi-arumugam-distance-antimagic | AIM workshop problem list (AimPL graph structure/labelings), |
| kourovka-20-37-hooshmand-subset-factorization | UNVERIFIED | 3 | 0.25 | 0.75 | kourovka-20-37-hooshmand-subset-factorization | Kourovka 20.37 (M. H. Hooshmand) |
| horak-rosa-extended-petersen-class-1 | UNVERIFIED | 2 | 0.35 | 0.7 | horak-rosa-extended-petersen-class-1 | arXiv workshop open problem session (Cycles and Colourings 2 |
| gyarfas-3-colour-6-chromatic-monochromatic-p3 | OPEN | 3 | 0.2 | 0.6 | gyarfas-3-colour-6-chromatic-monochromatic-P3 | AIM workshop problem list (AimPL Graph Ramsey Theory), Probl |
| kourovka-14-74-pyber-class-number-sylow-product | OPEN | 3 | 0.2 | 0.6 | kourovka-14-74-pyber-class-number-sylow-product | Kourovka 14.74 (L. Pyber) |
| kourovka-20-50-lytkina-involutions-xy4 | OPEN | 3 | 0.12 | 0.36 | kourovka-20-50-lytkina-involutions-xy4 | Kourovka 20.50 (D. V. Lytkina) |
| hoffman-singleton-decomposition-k50 | OPEN | 3 | 0.12 | 0.36 | hoffman-singleton-decomposition-K50 | West's graph theory open problems; MO answer |
| kourovka-15-29-mann-p-group-iso-aut | OPEN | 3 | 0.1 | 0.3 | kourovka-15-29-mann-p-group-iso-aut | Kourovka 15.29 (Ya. G. Berkovich) |
| kourovka-21-27-derangement-products | UNVERIFIED | 3 | 0.1 | 0.3 | kourovka-21-27-derangement-products | Kourovka 21.27 (T. C. Burness) |
| kourovka-20-21-verret-normal-subgroups-index-12 | OPEN | 2 | 0.15 | 0.3 | kourovka-20-21-verret-normal-subgroups-index-12 | Kourovka 20.21 (M. Conder) |
| avoidability-index-6-pattern | OPEN | 3 | 0.08 | 0.24 | avoidability-index-6-pattern | MO question 93997; WORDS open problems list |
| great-circle-arrangement-3-colorability | OPEN | 3 | 0.08 | 0.24 | great-circle-arrangement-3-colorability | TOPP Problem 44; Open Problem Garden |
| guy-c8-distinct-subset-sums-a11 | OPEN | 4 | 0.04 | 0.16 | guy-c8-distinct-subset-sums-a11 | Guy UPINT C8 / OEIS A276661 |
| kourovka-20-52-machale-order-minus-classes | OPEN | 2 | 0.08 | 0.16 | kourovka-20-52-machale-order-minus-classes | Kourovka 20.52 (D. MacHale) |
| binary-determinant-spectrum | OPEN | 2 | 0.08 | 0.16 | binary-determinant-spectrum | MO answer (big-list); Orrick–Solomon determinant spectrum |
| kourovka-20-115-wilde-character-zero-order | OPEN | 3 | 0.05 | 0.15 | kourovka-20-115-wilde-character-zero-order | Kourovka 20.115 (T. Wilde) |
| covering-system-moduli-p-minus-1 | OPEN | 3 | 0.05 | 0.15 | covering-system-moduli-p-minus-1 | erdosproblems.com #273 |
| factor-difference-sets-intersection | OPEN | 3 | 0.05 | 0.15 | factor-difference-sets-intersection | erdosproblems.com #885 |
| johnson-wickes-six-permutations-shatter-triples | OPEN | 2 | 0.05 | 0.1 | johnson-wickes-six-permutations-shatter-triples | BCC30 problem session (arXiv), Problem 30.14 |
| kourovka-20-51-machale-odd-order-class-number | OPEN | 2 | 0.05 | 0.1 | kourovka-20-51-machale-odd-order-class-number | Kourovka 20.51 (D. MacHale) |
| kobon-triangles-k18 | OPEN | 3 | 0.03 | 0.09 | kobon-triangles-k18 | Kobon triangle problem (recreational geometry; Friedman/Pegg |
| triangle-into-n-congruent-triangles | OPEN | 3 | 0.03 | 0.09 | triangle-into-n-congruent-triangles | erdosproblems.com #634 |

## Other (stalled / rejected / already solved / candidates / skipped)

| slug | status | title | note |
|---|---|---|---|
| agrawal-conjecture-counterexample | CANDIDATE | agrawal-conjecture-counterexample | discovered by scout |
| barbeau-prime-reciprocal-product | CANDIDATE | barbeau-prime-reciprocal-product | discovered by scout |
| berge-fulkerson | CANDIDATE | berge-fulkerson | discovered by scout |
| binomial-least-prime-factor-exceptions | CANDIDATE | binomial-least-prime-factor-exceptions | discovered by scout |
| bmp-erdos-integral-8-points-general-position | CANDIDATE | bmp-erdos-integral-8-points-general-position | discovered by scout |
| bmp-erdos-szekeres-es7 | CANDIDATE | bmp-erdos-szekeres-es7 | discovered by scout |
| bmp-halving-lines-h28 | CANDIDATE | bmp-halving-lines-h28 | discovered by scout |
| bmp-rectilinear-crossing-number-k28 | CANDIDATE | bmp-rectilinear-crossing-number-k28 | discovered by scout |
| bmp-thrackle-13-vertices | CANDIDATE | bmp-thrackle-13-vertices | discovered by scout |
| calbet-two-families-intersection-two | CANDIDATE | calbet-two-families-intersection-two | discovered by scout |
| cambie-list-packing-exceeds-choosability-plus-one | CANDIDATE | cambie-list-packing-exceeds-choosability-plus-one | discovered by scout |
| cambie-planar-bipartite-cubic-3-lists-two-disjoint-colourings | CANDIDATE | cambie-planar-bipartite-cubic-3-lists-two-disjoint-colourings | discovered by scout |
| casas-alvero | CANDIDATE | casas-alvero | discovered by scout |
| central-binomial-coprime-105 | CANDIDATE | central-binomial-coprime-105 | discovered by scout |
| convex-polygon-vertex-distinct-distances | CANDIDATE | convex-polygon-vertex-distinct-distances | discovered by scout |
| conway-99-graph | CANDIDATE | conway-99-graph | discovered by scout |
| conway-thrackle-conjecture | CANDIDATE | conway-thrackle-conjecture | discovered by scout |
| dag-equal-linear-extensions-cequalsp | CANDIDATE | dag-equal-linear-extensions-cequalsp | discovered by scout |
| distance-multiplicities-1-to-n-1-general-position | CANDIDATE | distance-multiplicities-1-to-n-1-general-position | discovered by scout |
| dniester-1-126-slinko-min-dim-nonspecial-jordan | CANDIDATE | dniester-1-126-slinko-min-dim-nonspecial-jordan | discovered by scout |
| dniester-2-54-kostrikin-orthogonal-decomposition-sl6 | CANDIDATE | dniester-2-54-kostrikin-orthogonal-decomposition-sl6 | discovered by scout |
| dniester-2-91-slinko-min-dim-nilpotent-exceptional-jordan | CANDIDATE | dniester-2-91-slinko-min-dim-nilpotent-exceptional-jordan | discovered by scout |
| earth-moon-biplanar-chromatic | CANDIDATE | earth-moon-biplanar-chromatic | discovered by scout |
| edge-coloring-complete-geometric-graphs | CANDIDATE | edge-coloring-complete-geometric-graphs | discovered by scout |
| edge-unfolding-polycubes | CANDIDATE | edge-unfolding-polycubes | discovered by scout |
| erdos-clique-building-game-blue-wins | CANDIDATE | erdos-clique-building-game-blue-wins | discovered by scout |
| erdos-faber-lovasz-small-n | CANDIDATE | erdos-faber-lovasz-small-n | discovered by scout |
| erdos-furedi-loebl-sos-trees-small-n | CANDIDATE | erdos-furedi-loebl-sos-trees-small-n | discovered by scout |
| erdos-gyarfas-power-of-two-cycle | CANDIDATE | erdos-gyarfas-power-of-two-cycle | discovered by scout |
| erdos-hypercube-c4-free-half | CANDIDATE | erdos-hypercube-c4-free-half | discovered by scout |
| erdos-min-diameter-equilateral-triangle | CANDIDATE | erdos-min-diameter-equilateral-triangle | discovered by scout |
| erdos-nesetril-strong-chromatic-index | CANDIDATE | erdos-nesetril-strong-chromatic-index | discovered by scout |
| erdos-rousseau-sparse-halves-triangle | CANDIDATE | erdos-rousseau-sparse-halves-triangle | discovered by scout |
| erdos-selfridge-tau-max | CANDIDATE | erdos-selfridge-tau-max | discovered by scout |
| erdos-straus-consecutive-product-divisibility | CANDIDATE | erdos-straus-consecutive-product-divisibility | discovered by scout |
| erdos-szekeres-es7 | CANDIDATE | erdos-szekeres-es7 | discovered by scout |
| graceful-tree | CANDIDATE | graceful-tree | discovered by scout |
| graham-folkman-graph-under-100-vertices | CANDIDATE | graham-folkman-graph-under-100-vertices | discovered by scout |
| green-16-ruzsa-x-3y-2z-2w | CANDIDATE | green-16-ruzsa-x+3y=2z+2w | discovered by scout |
| green-20-ellenberg-isosceles-free-grid | CANDIDATE | green-20-ellenberg-isosceles-free-grid | discovered by scout |
| green-21-rado-three-variable-sharp-constant | CANDIDATE | green-21-rado-three-variable-sharp-constant | discovered by scout |
| green-24-affine-copies-013 | CANDIDATE | green-24-affine-copies-013 | discovered by scout |
| green-27-no-unique-sums-zp | CANDIDATE | green-27-no-unique-sums-zp | discovered by scout |
| green-28-unfair-01-uniform-sum | CANDIDATE | green-28-unfair-01-uniform-sum | discovered by scout |
| green-33-additive-basis-zq-sqrt2 | CANDIDATE | green-33-additive-basis-zq-sqrt2 | discovered by scout |
| green-35-autoconvolution-cinfty | CANDIDATE | green-35-autoconvolution-cinfty | discovered by scout |
| green-40-linear-covering-codes-f2 | CANDIDATE | green-40-linear-covering-codes-f2 | discovered by scout |
| green-61-erdos-newman-squares | CANDIDATE | green-61-erdos-newman-squares | discovered by scout |
| green-68-four-on-a-line-fp2 | CANDIDATE | green-68-four-on-a-line-fp2 | discovered by scout |
| green-70-big-line-big-clique-next-case | CANDIDATE | green-70-big-line-big-clique-next-case | discovered by scout |
| green-72-no-three-in-line-2n | CANDIDATE | green-72-no-three-in-line-2n | discovered by scout |
| green-75-kupitz-perles-balanced-line | CANDIDATE | green-75-kupitz-perles-balanced-line | discovered by scout |
| guy-d21-perfect-triangle | CANDIDATE | guy-d21-perfect-triangle | discovered by scout |
| haxell-cycles-plus-k4s-4-colourable | CANDIDATE | haxell-cycles-plus-K4s-4-colourable | discovered by scout |
| heesch-number-7 | CANDIDATE | heesch-number-7 | discovered by scout |
| herzog-schonheim-nonsolvable | CANDIDATE | herzog-schonheim-nonsolvable | discovered by scout |
| independence-sequence-trees-unimodal | CANDIDATE | independence-sequence-trees-unimodal | discovered by scout |
| intersecting-ap-families | CANDIDATE | intersecting-ap-families | discovered by scout |
| johnson-graph-j2k-k-chromatic | CANDIDATE | johnson-graph-J2k-k-chromatic | discovered by scout |
| kobon-triangles-18-lines | CANDIDATE | kobon-triangles-18-lines | discovered by scout |
| kourovka-12-55-mann-number-of-p-groups-monotone | CANDIDATE | kourovka-12-55-mann-number-of-p-groups-monotone | discovered by scout |
| kourovka-14-44-kazarin-sangroniz-class-number-coprime-product | CANDIDATE | kourovka-14-44-kazarin-sangroniz-class-number-coprime-product | discovered by scout |
| kourovka-15-99-number-of-groups-of-order-n-surjective | CANDIDATE | kourovka-15-99-number-of-groups-of-order-n-surjective | discovered by scout |
| kourovka-16-3-arad-distinct-class-sizes | CANDIDATE | kourovka-16-3-arad-distinct-class-sizes | discovered by scout |
| kourovka-16-4-arad-product-of-classes-simple | CANDIDATE | kourovka-16-4-arad-product-of-classes-simple | discovered by scout |
| kourovka-18-117-shumyatsky-coprime-commutators | CANDIDATE | kourovka-18-117-shumyatsky-coprime-commutators | discovered by scout |
| kourovka-18-56-cutolo-2-groups-core-index | CANDIDATE | kourovka-18-56-cutolo-2-groups-core-index | discovered by scout |
| kourovka-19-108-wilde-p-group-character-zero | CANDIDATE | kourovka-19-108-wilde-p-group-character-zero | discovered by scout |
| kourovka-20-113-vaughan-lee-schur-multiplier-exponent | CANDIDATE | kourovka-20-113-vaughan-lee-schur-multiplier-exponent | discovered by scout |
| kourovka-20-49-lucchini-2-generated-exponent | CANDIDATE | kourovka-20-49-lucchini-2-generated-exponent | discovered by scout |
| kourovka-20-78-qian-codegree-element-order | CANDIDATE | kourovka-20-78-qian-codegree-element-order | discovered by scout |
| kourovka-20-99-sun-disjoint-cosets-gcd | CANDIDATE | kourovka-20-99-sun-disjoint-cosets-gcd | discovered by scout |
| kourovka-21-109-qian-derived-length-codegrees | CANDIDATE | kourovka-21-109-qian-derived-length-codegrees | discovered by scout |
| kourovka-21-25-sylow-2-generation-simple | CANDIDATE | kourovka-21-25-sylow-2-generation-simple | discovered by scout |
| kourovka-21-89-partitions-divide-factorial | CANDIDATE | kourovka-21-89-partitions-divide-factorial | discovered by scout |
| kourovka-21-93-herzog-schonheim | CANDIDATE | kourovka-21-93-herzog-schonheim | discovered by scout |
| kourovka-4-13-berkovich-noninner-automorphism | CANDIDATE | kourovka-4-13-berkovich-noninner-automorphism | discovered by scout |
| kusner-l1-equilateral-dim7 | CANDIDATE | kusner-l1-equilateral-dim7 | discovered by scout |
| leader-long-antipodal-geodesic-one-colour-change | CANDIDATE | leader-long-antipodal-geodesic-one-colour-change | discovered by scout |
| lonely-runner-16 | CANDIDATE | lonely-runner-16 | discovered by scout |
| luzar-sotak-finitely-many-non-2-homogeneous-bridgeless-cubic | CANDIDATE | luzar-sotak-finitely-many-non-2-homogeneous-bridgeless-cubic | discovered by scout |
| lyapin-5-1-power-semigroups-finite-tamura | CANDIDATE | lyapin-5-1-power-semigroups-finite-tamura | discovered by scout |
| mattiolo-5-edge-connected-5-regular-class-2 | CANDIDATE | mattiolo-5-edge-connected-5-regular-class-2 | discovered by scout |
| mattiolo-poorly-matchable-5-edge-connected-5-graph | CANDIDATE | mattiolo-poorly-matchable-5-edge-connected-5-graph | discovered by scout |
| meir-moser-reciprocal-rectangles | CANDIDATE | meir-moser-reciprocal-rectangles | discovered by scout |
| monochromatic-empty-triangles | CANDIDATE | monochromatic-empty-triangles | discovered by scout |
| most-circular-partition-of-square | CANDIDATE | most-circular-partition-of-square | discovered by scout |
| murty-simon-diameter-2-critical | CANDIDATE | murty-simon-diameter-2-critical | discovered by scout |
| nc0-3-permutation-complexity | CANDIDATE | nc0-3-permutation-complexity | discovered by scout |
| odd-covering-system | CANDIDATE | odd-covering-system | discovered by scout |
| odd-distinct-covering-system | CANDIDATE | odd-distinct-covering-system | discovered by scout |
| one-third-two-thirds-conjecture | CANDIDATE | one-third-two-thirds-conjecture | discovered by scout |
| partition-n-two-sets-avoid-monotone-3ap | CANDIDATE | partition-N-two-sets-avoid-monotone-3ap | discovered by scout |
| perfect-1-factorization-k64 | CANDIDATE | perfect-1-factorization-K64 | discovered by scout |
| pierce-expansion-length | CANDIDATE | pierce-expansion-length | discovered by scout |
| pierce-expansion-length-shallit | CANDIDATE | pierce-expansion-length-shallit | discovered by scout |
| pointed-pseudotriangulations-vs-triangulations | CANDIDATE | pointed-pseudotriangulations-vs-triangulations | discovered by scout |
| product-of-linear-polynomials-nlogn | CANDIDATE | product-of-linear-polynomials-nlogn | discovered by scout |
| quartic-rationally-derived-polynomial | CANDIDATE | quartic-rationally-derived-polynomial | discovered by scout |
| rajnik-half-flow-pair-conjecture | CANDIDATE | rajnik-half-flow-pair-conjecture | discovered by scout |
| ramsey-c4-star | CANDIDATE | ramsey-c4-star | discovered by scout |
| randomized-vs-quantum-query-gap-total-functions | CANDIDATE | randomized-vs-quantum-query-gap-total-functions | discovered by scout |
| rectangling-a-rectangle-rational | CANDIDATE | rectangling-a-rectangle-rational | discovered by scout |
| reflexivity-of-point-sets | CANDIDATE | reflexivity-of-point-sets | discovered by scout |
| regular-pentagon-faced-sphere-polyhedra | CANDIDATE | regular-pentagon-faced-sphere-polyhedra | discovered by scout |
| rolling-die-labeled-board-complexity | CANDIDATE | rolling-die-labeled-board-complexity | discovered by scout |
| sets-distinct-subset-sums | CANDIDATE | sets-distinct-subset-sums | discovered by scout |
| seymour-second-neighbourhood | CANDIDATE | seymour-second-neighbourhood | discovered by scout |
| shannon-capacity-c7 | CANDIDATE | shannon-capacity-C7 | discovered by scout |
| sidon-with-one-exception | CANDIDATE | sidon-with-one-exception | discovered by scout |
| sierpinski-2k3l-covering | CANDIDATE | sierpinski-2k3l-covering | discovered by scout |
| simplexity-of-cube | CANDIDATE | simplexity-of-cube | discovered by scout |
| star-chromatic-index-subcubic | CANDIDATE | star-chromatic-index-subcubic | discovered by scout |
| strong-edge-colouring-delta-4 | CANDIDATE | strong-edge-colouring-delta-4 | discovered by scout |
| szemeredi-distinct-distances-no-three-collinear | CANDIDATE | szemeredi-distinct-distances-no-three-collinear | discovered by scout |
| szymanski-hypercube-routing-n5 | CANDIDATE | szymanski-hypercube-routing-n5 | discovered by scout |
| three-longest-paths-common-vertex | CANDIDATE | three-longest-paths-common-vertex | discovered by scout |
| triangle-free-5n-bipartite-n2 | CANDIDATE | triangle-free-5n-bipartite-n2 | discovered by scout |
| tuza-type-a-order-complexity | CANDIDATE | tuza-type-A-order-complexity | discovered by scout |
| unfair-01-polynomial-conjecture | CANDIDATE | unfair-01-polynomial-conjecture | discovered by scout |
| union-closed-sets | CANDIDATE | union-closed-sets | discovered by scout |
| vertex-pi-floodlights | CANDIDATE | vertex-pi-floodlights | discovered by scout |
| word-representable-rep-number-above-half-n | CANDIDATE | word-representable-rep-number-above-half-n | discovered by scout |
| graham-3-coloring-plane-avoid-triangle | STALLED | graham-3-coloring-plane-avoid-triangle | Computation: no 4-chromatic T-copy hypergraph found (up to ~11k points). Residue-colouring lemma gives necessary conditions on any counterexample (coordinate fi |
| luzar-sotak-2-homogeneous-cubic-four-colours | STALLED | luzar-sotak-2-homogeneous-cubic-four-colours | Round complete (computer + 2 solvers). Partials (UNVERIFIED, recorded): exhaustive truth of 5.1 for n<=20 and exactly 6 bridgeless cubic graphs without 2-homog  |
| monotone-ap-permutations-of-z | STALLED | monotone-ap-permutations-of-Z | Round 1 complete (2 solvers + computer): no progress on k in {3,4}. Partials: no finite-window certificate can exist (2-adic order 3AP-free on finite sets); bou |
| rainbow-multiples-coloring-n-smooth | STALLED | rainbow-multiples-coloring-n-smooth | n=195 undecided after computation. Finite-interval SAT cannot decide (known-NO cases 205/211 are SAT at same N). Periodic single-prime-quotient colourings exclu |
| salia-double-hall-cycle-covering-a | STALLED | salia-double-hall-cycle-covering-A | Computation round: |A|=8 not decided (1/19 root cases complete, no counterexample; Hamiltonian-path case killed after 150 nodes). n<=6 independently confirmed b |
| minimum-circles-small-n | ALREADY_SOLVED | minimum-circles-small-n | lit-check done: already solved. |
| propp-benzel-t103-n-2n-3-formula | ALREADY_SOLVED | propp-benzel-T103-n-2n-3-formula | lit-check done: already solved. Open siblings: Propp Problems 1, 14-20; T_103(a,2a-d) for d>=5. |
| propp-benzel-type-013-existence | ALREADY_SOLVED | propp-benzel-type-013-existence | lit-check done: already solved. Open remainder: counting type-013 tilings. |
| bmp-unit-distances-u23 | AMBIGUOUS | bmp-unit-distances-u23 | lit-check done. Compute far beyond this machine (AMP: ~5000 CPU-h for n=18-19). Demoted. |
| cfg-heilbronn-square-n10 | AMBIGUOUS | cfg-heilbronn-square-n10 | lit-check done. Effectively claimed by another group; demoted. Scout had conflated Sudermann-Merx MINLP (no Lean) with the separate Lean n=9 proof. |
| behague-tournament-inversion-dijoin-constant | SKIPPED | behague-tournament-inversion-dijoin-constant | scout flagged as apparently solved: ANSWERED NEGATIVELY (Oct 2026): no such constant c. |
| deb-higher-order-stirling-cycle-log-concave | SKIPPED | deb-higher-order-stirling-cycle-log-concave | scout flagged as apparently solved: SOLVED (claimed) Oct 2026, arXiv:2610.09362. |
| dimitrov-square-patterns-wilf-equivalence | SKIPPED | dimitrov-square-patterns-wilf-equivalence | scout flagged as apparently solved: SOLVED (claimed) Oct 2025, arXiv:2510.18761. Not to be pursued. |
| dudek-rodl-size-ramsey-k13-minus-edge | SKIPPED | dudek-rodl-size-ramsey-K13-minus-edge | scout flagged as apparently solved: n=4 case SOLVED (McKay 2016). General question open but n>=5 is out of reach (r_3(5,5) unknown). |
| flag-barnette-conjecture | SKIPPED | FLAG-barnette-conjecture | scout flagged as apparently solved: LIKELY SOLVED: OpenAI-announced proof (2026) with human exposition and strengthening by Li, arXiv 2610.30490 (Oct 2026). Wik |
| flag-brouwer-conjecture | SKIPPED | FLAG-brouwer-conjecture | scout flagged as apparently solved: LIKELY SOLVED: arXiv 2607.17293 (2026) states the conjecture 'has been confirmed by Kothari and Tudose (2026)'. Wikipedia ar |
| flag-gamma-theta-eternal-domination | SKIPPED | FLAG-gamma-theta-eternal-domination | scout flagged as apparently solved: DISPROVED 2026 per the dedicated Wikipedia article (complement of the 243-vertex Berlekamp–van Lint–Seidel graph); list page |
| flag-imbalance-conjecture | SKIPPED | FLAG-imbalance-conjecture | scout flagged as apparently solved: SOLVED: 'A Proof of the Imbalance Conjecture', arXiv 2608.09191 (Aug 2026, Schreib & Yavari, Lean 4 formalization). Wikipedi |
| flag-sister-beiter-corrected | SKIPPED | FLAG-sister-beiter-corrected | scout flagged as apparently solved: LIKELY SOLVED: 2023 preprint claims proof of M(p) <= 2p/3 and lim M(p)/p = 2/3 (per Wikipedia). |
| flag-three-chromatic-0-2-graphs | SKIPPED | FLAG-three-chromatic-0-2-graphs | scout flagged as apparently solved: SOLVED (negative): C. Williamson, 'Finite Three-Colourable (0,2)-Graphs Are Bipartite', arXiv 2607.10125 (July 2026). |
| _policy | POLICY | budget/abandonment policy | 2026-11-27: per-problem cap 2 solving rounds (~1.5M subagent tokens) unless a verified new lemma emerges; stall on shared obstruction or critic no-direction; ve |
