# STATUS — regenerated 2026-12-04T21:58+00:00

## ⏳ FORMALIZATION DUE (§6.4)

- **behague-hypercube-connected-1-factorization-r-d** [PARTIAL] lean: missing — dispatch formalizer, or write lean/INFEASIBLE.md
- **kardos-strong-6-edge-colouring-truncated-cubic** [PARTIAL] lean: missing — dispatch formalizer, or write lean/INFEASIBLE.md
- **hahn-rainbow-connection-dirac-rc2** [PARTIAL] lean: missing — dispatch formalizer, or write lean/INFEASIBLE.md
- **ulyanov-bicritical-snarks-almost-group-connected** [PARTIAL] lean: none (Lean tier not installed on this machine) — dispatch formalizer, or write lean/INFEASIBLE.md
- **barat-non-nested-matching-ordered-ramsey** [PARTIAL] lean: missing — dispatch formalizer, or write lean/INFEASIBLE.md
- **meunier-stable-kneser-chromatic-number** [PARTIAL] lean: missing — dispatch formalizer, or write lean/INFEASIBLE.md
- **kourovka-21-130-sun-distinct-cyclic-sums** [PARTIAL] lean: missing — dispatch formalizer, or write lean/INFEASIBLE.md
- **kourovka-20-37-hooshmand-subset-factorization** [PARTIAL] lean: none — dispatch formalizer, or write lean/INFEASIBLE.md
- **intersecting-triangulations-ekr** [PARTIAL] lean: missing — dispatch formalizer, or write lean/INFEASIBLE.md
- **binary-determinant-spectrum** [PARTIAL] lean: missing — dispatch formalizer, or write lean/INFEASIBLE.md

## Unfinished work (re-dispatch before anything new; ORCHESTRATOR §6.5, §8)

| slug | status | h since last ledger line | verification report with verdict | action |
|---|---|---|---|---|
| horak-rosa-extended-petersen-class-1 | UNVERIFIED | 10.9 | none | no verdict on disk: dispatch verifier (§6.3); a verifier that returned without a report is DEAD, not a pass |
| kourovka-21-27-derangement-products | UNVERIFIED | 10.9 | verification.md | verdict on disk, ledger not updated: adjudicate and upsert |

## In flight

_none_

## Backlog

counts: untriaged CANDIDATE 123 (N>=4: 49), scored OPEN 4, workable OPEN 3, STALLED 5
VERIFY: kourovka-21-27-derangement-products UNVERIFIED for 167.3 h — dispatch a verifier unless one is already running (§6)
VERIFY: horak-rosa-extended-petersen-class-1 UNVERIFIED for 95.4 h — dispatch a verifier unless one is already running (§6)
FORMALIZE: 12 PARTIAL/INFORMAL without Lean or lean/INFEASIBLE.md — formalizer feasibility pass or honest INFEASIBLE.md (§6.4): barat-non-nested-matching-ordered-ramsey, behague-hypercube-connected-1-factorization-r-d, binary-determinant-spectrum, hahn-rainbow-connection-dirac-rc2, intersecting-triangulations-ekr, kardos-strong-6-edge-colouring-truncated-cubic, kourovka-20-37-hooshmand-subset-factorization, kourovka-21-130-sun-distinct-cyclic-sums, lattice-sensitivity-zd-colorings, meunier-stable-kneser-chromatic-number, rectangle-free-grid-5-coloring, ulyanov-bicritical-snarks-almost-group-connected
TRIAGE: 3 workable OPEN (< 5; T >= 0.15 with a counted target) — lit-check CANDIDATEs (§3), 49 untriaged with N>=4; run discovery (§2) only if lit-check cannot fill the queue

## Counts per status

| status | count |
|---|---|
| SOLVED_FORMAL | 2 |
| PARTIAL | 12 |
| UNVERIFIED | 2 |
| OPEN | 4 |
| CANDIDATE | 123 |
| PARKED | 13 |
| STALLED | 5 |
| ALREADY_SOLVED | 3 |
| AMBIGUOUS | 2 |
| SKIPPED | 10 |
| POLICY | 2 |

## Results (SOLVED_* / PARTIAL)

- **[SOLVED_FORMAL] kamatchi-arumugam-distance-antimagic** — DISPROVED (the general conjecture, exactly as stated): the Kamatchi-Arumugam conjecture that every twin-free graph is distance antimagic (JCMCC 84 (2013) Conj 3.1; AimPL 1.45) is FALSE. Explicit counterexamples: the subdivision S(K_n) for n >= 203 (order 20,706), via a weak-Sidon bound (Ruzsa 1993); a second, non-constructive route via subdivisions of G(N,p) + Axenovich-Caro-Yuster (arXiv:2102.02487) Lemma 2. Lean: S(K_60) (1830 vertices) is connected, twin-free and not distance antimagic, with a self-contained weak-Sidon bound, no Ruzsa assumed. Also verified as positive evidence: every twin-free graph of order <= 10 (10,014,882 graphs) and every twin-free tree of order <= 26 is distance antimagic (refereed record was order 8). The tree conjecture (KA Conj 3.2) remains open. Apparently also refutes Susanto et al. Conj 5.2 (not confirmed by a verifier). Novelty: NEW as a statement, but every ingredient is published, so a referee may call it an easy corollary. NEEDS HUMAN EXPERT REVIEW before any announcement. (verification: 6.1 fidelity: statement matches Kamatchi-Arumugam 2013 Conj 3.1 / AimPL 1.45 and is refuted as stated (tree version Conj 3.2 untouched); 6.2 novelty: NEW as a statement, all ingredients published (two lit-check rounds, novelty_check.md); 6.3: three independent adversarial verifiers CORRECT on the informal disproof (verification_disproof.md, _A, _B); the order <= 10 / trees <= 26 computation re-verified by an independent C checker (verify_indep/kv.c, verification.md); 6.4 LEAN COMPLETE: kamatchi_arumugam_conjecture_false in lean/DistanceAntimagic.lean (also lean/OpenProblems), 0 sorry, axioms propext/Classical.choice/Quot.sound, Lean statement FAITHFUL by a separate verifier (verification_lean.md). Reviewers are the same model family; human expert review recommended.; lean: yes) — `problems/kamatchi-arumugam-distance-antimagic/`
- **[SOLVED_FORMAL] ctln-proper-sources-die** — Independent reproof of a result first posted at https://github.com/molinzhao27/conjectures/tree/main/solutions/ctln_dynamics on 2026-11-27: Every proper source of a CTLN dies: x_j(t) -> 0 for a source node j with an outgoing edge (CTLN.proper_source_dies_legal); independent third proof, see novelty review (verification: shared ledger: Lean kernel build pass (leanprover/lean4:v4.37.0-rc1 / mathlib 31ce06eaadf4a200c0e1407c5f10953cf606b8f8; axioms ['Classical.choice', 'Quot.sound', 'propext']); fidelity pass; novelty independent_reproof; theorems: CTLN.proper_source_dies_legal; lean: yes) — `problems/ctln-proper-sources-die/`
- **[PARTIAL] behague-hypercube-connected-1-factorization-r-d** — r(d) = 3 for every 3 <= d <= 54 (previously known only for d = 3, 4, 6): there is a 1-factorization of Q_d in which every 3 perfect matchings have connected union. Certificates are 1-factorizations invariant under a subgroup ker L, lifted from 1-factorizations of Cayley graphs Cay(F_2^m, {L e_i}) on 32-256 vertices, checked via the standard voltage-graph covering criterion (components of the lifted union = sum over base components of 2^{(d-m)-rank of cycle voltages}). Also: a reduction of the full question (is r(d) bounded?) to well-mixed 1-factorizations of poly(d)-vertex Cayley bases; obstruction lemmas for product/doubling constructions. The general question remains open. (verification: 6.1 fidelity CORRECT (Behague Q5 as stated); 6.2 novelty: values and lift-based attack NEW, covering lemma = standard Gross-Tucker (attributed); 6.3: certificate verifier (independent reimplementation: explicit all-triples check d<=20, covering criterion d<=54, d=22 sampled) + two independent lemma verifiers CORRECT (~95%) + second solver independently reproduced d<=24; 6.4 Lean formalization in progress; lean: unset) — `problems/behague-hypercube-connected-1-factorization-r-d/`
- **[PARTIAL] kardos-strong-6-edge-colouring-truncated-cubic** — Kardos question (chi_s(T(G)) = 6 for every simple cubic G): verified for all 7,875,918 connected simple cubic G with n <= 22 and all bridged G with n <= 24 (previously: bases <= 4 vertices). Cut reductions for simple graphs (bridge lemma = standard; 2-edge-cut reduction via 12 boundary-state kinds, rung operator, w-gadget). Conditional on our 1-pole computation (k <= 19): a minimum counterexample to (C) is 3-edge-connected with >= 24 vertices or not 3-edge-connected with >= 42; to (B): 3-edge-connected >= 24 or P + bridge + Z5 with >= 26. Question open in both versions. (verification: 6.1 fidelity: reductions stated for simple G (PARTIAL by design); 6.2 novelty: computation NEW, ladder/rung analysis NEW, bridge lemma and gadget ROUTINE/KNOWN (credited); 6.3: one independent verifier recomputed every finite fact (state kinds, closure operator, witnesses, 1-poles k<=13) CORRECT ~90%; three computational pipelines agree on samples; 6.4 not attempted (certificates = colourings regenerable by tcol -a); lean: unset) — `problems/kardos-strong-6-edge-colouring-truncated-cubic/`
- **[PARTIAL] hahn-rainbow-connection-dirac-rc2** — Caro-Lev-Roditty-Tuza-Yuster Problem 4.3 / Hahn: every non-complete graph with delta >= ceil(n/2) has rc = 2 for all n <= 12 (exhaustive; n <= 11 independently re-verified by a second exact solver; n = 12 (495,369,039 graphs) by one pipeline with in-program certificate checks, 4.7% + all 6-regular graphs independently replicated); all n=13 graphs with degrees in {7,8}; ~205k structured graphs to n=32. Below the threshold (delta = ceil(n/2)-1, diameter 2) graphs with rc >= 3 exist for every n = 5..11 (counts 1,3,1,22,4,195,5; independently confirmed, DRAT for n=9..11), including n = 7 and 11, so extremal examples are not only the circulants C_{4k+1}^k. Question remains open. (verification: 6.1 fidelity MATCHES (arXiv:2411.10046 Problem 4.1 = CLRTY Problem 4.3; reduction to 2-path colouring condition verified); 6.2 novelty: lit-check found no exhaustive small-n search in print (BBF 2026 mention only small Cayley experiments); 6.3: independent exact solver confirms n<=11 exhaustively and all below-threshold examples (brute force n<=9, DRAT n=9..11); n=12 partially replicated; 6.4: not applicable beyond DRAT for the rc>=3 examples; lean: unset) — `problems/hahn-rainbow-connection-dirac-rc2/`
- **[PARTIAL] ulyanov-bicritical-snarks-almost-group-connected** — Ulyanov's Problem 7.1 (arXiv:2511.02892; still open, not solved) checked for every bicritical snark on at most 28 vertices and on the HoG bicritical lists for 30 and 32 vertices (all almost-Z2^2- and almost-Z4-connected), plus partial theorems and Kempe-cover counterexamples. (1) COMPUTED: every bicritical snark on n <= 28 vertices (1,2,1,2,0,111,33 graphs; complete lists) and every graph on the HoG bicritical lists for n = 30 (115) and 32 (13), plus 7 sampled at n = 34, is almost-Z2^2- and almost-Z4-connected (previously checked: Petersen, Blanusa only); all 3097 non-bicritical snarks n = 20..28 fail both. (2) Converse in general: a class-2 cubic graph that is almost-A-connected is bicritical (two-point lemma; KNOWN in substance, Macajova-Skoviera Thm 4). (3) NEW partial theorems: 3-supports and connected supports of size <= 4 admissible in bicritical snarks; Z4/Z2^2 shift lemma and conditional transfer; 7.1 <= (C1) (Catlin collapsibility minus R=empty; easy corollary of Lai 1999) and Z2^2 half <= (ND). (4) NEGATIVE: Kempe-cover conjecture KC fails for class-2 cubic graphs in general (n=20, and non-bicritical 28-vertex snarks) though it holds on all bicritical snarks n <= 36 tested; all-pairs GKC0 fails in 4 bicritical 26-vertex snarks. (verification: 6.1 fidelity MATCHES (V1); 6.2 novelty: computations and small-support/shift-lemma/ND results NEW, converse KNOWN in substance (Macajova-Skoviera), (C1)=>7.1 easy corollary of Catlin/Lai, L0.4 = Kochol 2022, HoG counts confirmed vs arXiv:2112.04335; 6.3 three independent adversarial verifiers found no substantive error (V1 own code: counts n<=28 and almost-connectivity of every bicritical snark n<=28 recomputed (n=28 completed 2026-12-02), non-bicritical counts n=20,22 match; V2 items 0-3 CORRECT, SAT on all class-2 cubic n<=16; V3 items 4-7 CORRECT, certificates reproduced); 6.4 NOT DONE: Lean tier absent on this machine. lean: none. Same-model reviewers; human expert review recommended.; lean: none (Lean tier not installed on this machine)) — `problems/ulyanov-bicritical-snarks-almost-group-connected/`
- **[PARTIAL] barat-non-nested-matching-ordered-ramsey** — Barat-Gyarfas-Toth Conjecture 2.5 (R(n) = 3n-1 for monochromatic non-nested n-matchings in 2-coloured ordered K_m) verified for n = 4, 5, 6, 7: R(4)=11, R(5)=14, R(6)=17, R(7)=20, each with an explicit lower-bound colouring of K_{3n-2} and a DRAT-certified UNSAT proof at K_{3n-1} (n=7 via an exhaustive 4-way case split). First public certified values beyond n=3 (a Hungarian group privately checked up to 5 or 6; n=7 new beyond any claim). Extremal colourings: Cockayne-Lorimer with the (n-1)^2 edges between the first n-1 and last n-1 vertices (which nest over the middle block) coloured freely -- a mild order-based relaxation, >= 2^{(n-1)^2} extremal colourings. R(8): only the general bound >= 23; upper bound unfinished. (verification: 6.1 fidelity MATCHES (BGT arXiv:2210.10135 definitions, Conj 2.5, Thms 2.9/2.10); 6.2 novelty: NEW as public certified values (med-high), n=7 new beyond any claim; 6.3: independent verifier -- own DP checker (cross-checked vs brute force) on all lower bounds, clause-by-clause validation of all 18 certificate CNFs against the definition, all 17 DRAT proofs re-run (VERIFIED), own complete formulas for n<=6 UNSAT in kissat with own DRAT; 6.4: DRAT proofs = formal certificates (Lean not attempted); lean: unset) — `problems/barat-non-nested-matching-ordered-ramsey/`
- **[PARTIAL] meunier-stable-kneser-chromatic-number** — (A) THEOREM (verified 3/3, conditional on Talbot 2003 Thm 3 uniqueness): for all s >= 3, k >= 2 with 2s > k^2-k-4, chi(KG_s(sk+2,k)) = s+2, i.e. Meunier's conjecture holds at n = sk+2 for this infinite family (all odd s >= 5 with k = 3; k = 4 for s >= 5; k = 5 for s >= 9; k = 6 for s >= 14; ...). Route: h_s(sk+2,k) = C(k+1,2)-1 exactly (upper bound = Talbot uniqueness; lower bound explicit), star-removal lemma + counting, base case n = sk+1 (Meunier). (B) 31 SAT instances incl. ~20 previously open ones settled with DRAT certificates incl. chi(KG_3(15,4)) = 6, chi(KG_3(16,4)) = 7, chi(KG_3(17,4)) = 8 (report.md). Bookkeeping (handled in writeup.tex): results_summary.json corrected to the 31-instance union with a corrections field; results_summary.json vs report.md mismatch; (5,4,25),(7,4,33) are covered by Jonsson and must be labelled so; spurious CHAIN BROKEN line in chain_s7k3.txt. (verification: 6.1 fidelity: MATCHES as the special case n = sk+2 of Meunier's conjecture (s-stable = Talbot (s-1)-separated checked; k=2 edge case consistent; boundary 2s > k^2-k-4 sharp, fails exactly at (4,4)); 6.2 novelty NEW (sk+2 family for odd s>=5 outside Chen-Parker-Zerbib and Jonsson ranges; (3,4,17) new; (3,4,15),(3,4,16) previously only uncertified SAT claims); 6.3: three independent adversarial verifiers CORRECT (V1 ~90%, V3 ~90%, V2 ~85%), each re-deriving the counting inequality, the star-removal embedding, the base case n = sk+1 and recomputing h_s(sk+2,k) = C(k+1,2)-1 by exact CP-SAT/ILP for 13+ (s,k) pairs; DRAT-instance verifier CORRECT (all ~20 instances reproduced with independent enumerator/CNF/solvers). CAVEAT: the theorem's upper bound rests on the uniqueness part of Talbot 2003 Thm 3 (J. London Math. Soc. 68); V2 found that the explicit set in Talbot's Lemma 12 is not always k-separated (1043 failures in the tested range) although a valid set always exists there, so Talbot's written proof has a defect while the statement is computationally supported up to k = 6 at n = sk+2. 6.4: DRAT certificates for the instances; Lean not attempted for the theorem (would require formalizing Talbot).; lean: unset) — `problems/meunier-stable-kneser-chromatic-number/`
- **[PARTIAL] kourovka-21-130-sun-distinct-cyclic-sums** — Sun conjecture (Kourovka 21.130) proved in new cases: (R1) all |A| <= 9 in every finite abelian group of odd order (exhaustive universal relation-pattern certificate up to S_n symmetry: 5,096 orbits at n=8, 212,775 at n=9; realisability lemma makes the certificate exact; n<=5 was known); (R2) all |A| <= 12 in every elementary abelian group Z_p^k, p odd (Combinatorial Nullstellensatz certificates); (R3) every arithmetic progression of every length in every odd-order abelian group (new range: even L with (m+1)/2 < L <= m-5). Extremal data: fewest good cycles at n=8 is Z_3^2 minus a point (6), at n=9 is Z_9 (180); hardest sets are near-cosets. Exhaustive group verification extended to |G| <= 39. Full conjecture open. (verification: 6.1 fidelity: verbatim Kourovka v50 = Sun Conj 3.3(i); 6.2 novelty NEW for R1 (n=6..9), R2, R3 middle range; 6.3: R1 n<=9 -- two fully independent enumerations (different closure algorithms and canonical encodings) agree on every orbit, |Aut| and good-cycle count; realisability lemma proved independently; group brute force over 16 groups; R2 -- all certificate coefficients independently recomputed; R3 -- independently re-implemented; 6.4 Lean: not attempted (R2 certificates and R3 orderings formalizable); lean: unset) — `problems/kourovka-21-130-sun-distinct-cyclic-sums/`
- **[PARTIAL] kourovka-20-37-hooshmand-subset-factorization** — PARTIAL: Kourovka 20.37 holds for every finite group all of whose nonabelian composition factors have order < 29120, i.e. for every factorization |G| = ab there are subsets A, B with |A| = a, |B| = b and G = AB. Previously known for composition factors of order <= 10000 (Bildanov-Goryachenko-Vasilev 2020, Thm 3). The six simple groups of order between 10000 and 29120 (L2(29), L2(31), A8, L3(4), L2(37), U4(2)) are settled by explicit certificates for every divisor not handled by a subgroup; A8 and U4(2) already follow from BGV Prop. 1(ii) and are credited so. Further certificates: all remaining divisors for L2(32), L2(41), L2(43), L2(47), U3(4), L2(53) and part of L2(49). Still open: Sz(8), L2(49) with a in {105, 120, 140, 210, 240}, M12 with a = 270 (claimed in the withdrawn arXiv:2006.06396, which also claimed L3(4)), and everything of order >= 29120. The full question remains open. (verification: 6.1 fidelity: verbatim Kourovka 20.37 (No. 21, arXiv:1401.0300v50); proved as a special case (bound on composition factors), PARTIAL by design; 6.2 novelty: NEW beyond the BGV 10000 bound (novelty_check.md; Hooshmand, MO 518284, Nov 2026, still calls it open); 6.3: one independent verifier with its own GAP code (verification_compute/V3_*, verification.md) rebuilt every group from generators and re-checked all 23 certificate files (|A| = a, |B| = b, |AB| = |G|), re-derived the list of simple groups of order < 29120 and the BGV reduction to simple groups; the earlier >5 MB result files were deleted and replaced by small certificates; 6.4: the certificates are explicit subsets and checkable by any CAS; Lean not attempted. Reviewers are the same model family; human expert review recommended.; lean: none) — `problems/kourovka-20-37-hooshmand-subset-factorization/`
- **[PARTIAL] intersecting-triangulations-ekr** — Kalai-Meagher conjecture holds for N = 10: every intersecting family of triangulations of a convex 10-gon has at most C_7 = 429 members, and the only maximum families are the 10 ear-stars (Ellis uniqueness version). Independently certified by two different exact pipelines (CP-SAT+RC2; fresh CaDiCaL encoding with DRAT proofs accepted by drat-trim). Previously known: N <= 9. N = 11 (alpha = 1430, uniqueness) is CLAIMED by a single RC2 run with no certificate; independent CaDiCaL runs in progress. (verification: 6.1 fidelity MATCHES; 6.2 novelty NEW (med-high: OSSS one-sentence computation covers N<=9 only, no data; no other source has small-N values); 6.3 independent reimplementation with DRAT certificates (drat-trim VERIFIED) for size bound and uniqueness at N<=10; HiGHS MIP agrees N<=9; 6.4: DRAT = formal certificate (Lean not attempted). N=11 uncertified.; lean: unset) — `problems/intersecting-triangulations-ekr/`
- **[PARTIAL] binary-determinant-spectrum** — Order-11 case settled (computer-assisted, maintainer verified, needs expert review): the |det| spectrum of 11x11 (0,1)-matrices (= normalized spectrum of 12x12 +-1 matrices) is exactly the Orrick-Solomon conjectured set [0,738] plus 73 values in [740,1458]; A013588(11)=739, A089472(11)=1623. Orders >= 13 remain open. External PR #2 by c-delort, merged 2026-12-02 after a full reproduction on the lab VM: identical candidate hashes (392,206 candidates, 7,455 non-conjectured), three independently written enumerators (PR, V2, maintainer) agree on the same 1,155 invariant classes at T=739, frame search 7,455 NONE, SAT 7,455 UNSAT, DRAT proofs 7,455/7,455 verified by drat-trim, 812 witnesses recomputed exactly. (verification: maintainer: proof review CORRECT WITH GAPS (minor wording only; reviews/maintainer-proof.md); novelty NEW, PARTIAL (reviews/maintainer-novelty.md; one prior public attempt, Siddhartha-Mahajan/spectrum_det May 2026, witnesses only, should be cited); reproduction REPRODUCED with no discrepancy (reviews/maintainer-reproduction.md, job script and log alongside). No Lean (lean: none; the enumeration's completeness rests on the written argument plus three implementations). Needs a human expert before it is announced or cited.; lean: unset) — `problems/binary-determinant-spectrum/`
- **[PARTIAL] rectangle-free-grid-5-coloring** — Explicit rectangle-free 5-colourings of the 11x36, 11x37, 11x38 and 12x36 grids, kernel-checked (decide); 5-colourability only, not the full OBS_5 question (verification: shared ledger: Lean kernel build pass (leanprover/lean4:v4.37.0-rc1 / mathlib 31ce06eaadf4a200c0e1407c5f10953cf606b8f8; axioms ['Classical.choice', 'Quot.sound', 'propext']); fidelity partial; novelty new; theorems: RectangleFreeGrid5.exists_rectangleFree_11x36, RectangleFreeGrid5.exists_rectangleFree_11x37, RectangleFreeGrid5.exists_rectangleFree_11x38, RectangleFreeGrid5.exists_rectangleFree_12x36; lean: partial) — `problems/rectangle-free-grid-5-coloring/`
- **[PARTIAL] lattice-sensitivity-zd-colorings** — Boppana arXiv:1207.1824 Conjecture 1 (Aaronson): every nontrivial 2-colouring of Z^d has a point of sensitivity at least (d/3)^(1/4); Lean statement LatticeSensitivity.lattice_sensitivity_lower_bound (verification: shared ledger: Lean kernel build pass (leanprover/lean4:v4.37.0-rc1 / mathlib 31ce06eaadf4a200c0e1407c5f10953cf606b8f8; axioms ['Classical.choice', 'Quot.sound', 'propext']); fidelity partial; novelty new; theorems: LatticeSensitivity.lattice_sensitivity_lower_bound; lean: partial) — `problems/lattice-sensitivity-zd-colorings/`

## Active queue (priority = N×T×(1+L/3))

| slug | status | N | T | L | route | lean_route | prio | round | target | title | next step |
|---|---|---|---|---|---|---|---|---|---|---|---|
| horak-rosa-extended-petersen-class-1 | UNVERIFIED | 2 | 0.35 |  |  |  | 0.7 |  |  | horak-rosa-extended-petersen-class-1 | computer then verifier: k = 2..9 Class 1 with certificates (compute/run2/certs); k = 10: 793/4654 orbits done. Finish k = 10 and 11 (solve.py 10 14 plain, verify_independent.py 10, same for 11; k = 11 certs ~31 MB -> gzip + .gitignore + regeneration note), then a fresh verifier (own graph builder + colouring checker over all certificates; re-prove the units/complement symmetry reduction) and a lit-checker in novelty mode. Then PARTIAL + writeup. Formalization (do first in the backlog; best candidate): formalizer kernel-checks the (2k+1)-edge-colouring certificates for k = 2..9 the way rectangle-free was done (define XP(2n,S) in Lean, state 'Class 1 for every k-subset S of {1..2k}, k = 2..9', prove by decide/kernel evaluation of the stored colourings; the symmetry reduction must be proved in Lean too, or else every S checked directly). Certificate volume: C(2k,k) subsets per k, 48620 at k = 9; if the kernel cannot handle it, record lean: partial with the range reached. |
| gyarfas-3-colour-6-chromatic-monochromatic-p3 | OPEN | 3 | 0.2 |  |  | none | 0.6 |  | no counterexample on n <= 16 (no 6-chromatic graph on <= 16 vertices decomposes into three P3-free classes): decompositi | gyarfas-3-colour-6-chromatic-monochromatic-P3 | computer: round paused; no counterexample n <= 10 exhaustive, SAT (CaDiCaL, no proof logs, conditional on Kostochka-Yancey) UNSAT n = 8..13. Resume per compute/report.md: decomposition test on the complete chi>=6 lists for n = 11, 12 (minutes), geng n = 13 (~2 CPU-h), SAT n = 14..16 with DRAT logging. This completes the one allowed computation round; then a verifier on the SAT encoding + DRAT logs before any status change. |
| kourovka-14-74-pyber-class-number-sylow-product | OPEN | 3 | 0.2 |  |  | none | 0.6 |  | k(G) <= k(P_1)...k(P_s) for every group in the SmallGroups library of order <= 2000 excluding 1024 (~4.2e8 groups, ~4.1e | kourovka-14-74-pyber-class-number-sylow-product | computer: interrupted 2026-11-27, never resumed (GAP SmallGroups sweep <= 2000 excl. 1024 + perfect groups + CTblLib simple groups; compute/sg reached order 640). Check problems/<slug>/compute/ before re-dispatching; one computation round, record minimal ratios and the range reached. |
| kourovka-15-29-mann-p-group-iso-aut | OPEN | 3 | 0.1 |  |  | none | 0.3 |  | no non-trivial p-group other than D_8 with Aut(G) isomorphic to G among orders 2^7 (2,328 groups), 2^8 (56,092 groups: 3 | kourovka-15-29-mann-p-group-iso-aut | computer: interrupted 2026-11-27, never resumed (GAP Aut(G)=G scan; orders 128/256 done, 3^7 done, 5^7 partial per compute/summary_*.txt). Check problems/<slug>/compute/ before re-dispatching; one computation round completes the target, then record the range reached. |
| kourovka-21-27-derangement-products | UNVERIFIED | 3 | 0.1 |  |  |  | 0.3 |  |  | kourovka-21-27-derangement-products | verifier: novelty check DONE (PARTIALLY KNOWN; see ledger note: S10(2) only 10/12 maximal classes, O8+(3) not new, ClassicalMaximals bug already fixed upstream in v1.2, rerun odd-q phase-3 groups under v1.2; the VM's GAP has ClassicalMaximals 1.2 installed in tools/gap/pkg/ClassicalMaximals-1.2, the laptop still has 1.1). The verifier DIED mid-run on 2026-11-30 (network error); no verification.md was written. Partial scripts/outputs are committed under verification_compute/ (own formula check formula_check.g, brute force small_bruteforce.g, AtlasRep maxes atlas_maxes*.g/.out, ClassicalMaximals audit cm_audit*.g/.out and cm_orders_v11.out, O8-(3) missing-class probe o8m3_missing.g, L_n(q) P1 lnq_p1.g) and may be reused only after reading them. RE-DISPATCH a fresh verifier with: (a) prove or refute the reduction to maximal stabilisers (is a derangement on G/K a derangement on G/H for H <= K?); (b) derive the class-structure-constant formula N(g) independently; (c) OWN GAP recomputation on a sample incl. U4(2), L4(4) P1, 2F4(2)' (delta = 89/325 action), L3(2), A5, A6, L2(11), M11, and >= 2 BF Remark 3.17 cases (L4(3) P1, L5(2) P1); brute force (no character theory) for \|G\| <= ~20000; (d) check 'G = {1} u C^2 for a single derangement class' on the Remark 3.17 cases; (e) confirm the S10(2) 10/12 defect and rerun odd-q phase-3 groups (esp. O8-(3)) under ClassicalMaximals 1.2; (f) statement fidelity. Report to verification.md. Then PARTIAL with the corrected claim (drop O8+(3), reword the ClassicalMaximals bug as 'independently hit, already fixed upstream in v1.2 / PR #181', BF Conjecture numbering 8/11) + writeup. |
| kourovka-20-21-verret-normal-subgroups-index-12 | OPEN | 2 | 0.15 |  |  | none | 0.3 |  | no witness (G with normal K iso L of index 12, G/K iso C_12, G/L iso A_4) among groups of order 48d with 48d <= 2000 (d  | kourovka-20-21-verret-normal-subgroups-index-12 |  |

## Parked (lit-checked, not dispatched — §4)

| slug | N | T | reason (note) |
|---|---|---|---|
| kourovka-20-50-lytkina-involutions-xy4 | 3 | 0.12 | parked 2026-12-04 (§4): T=0.12; computational route (2-quotients with (uv)^4 relators) gives a quotient / lower bound only, finiteness needs theory |
| hoffman-singleton-decomposition-k50 | 3 | 0.12 | parked 2026-12-04 (§4): T=0.12; symmetric searches likely duplicate unpublished Macaj/Wilsch work; new contribution would need a spectral/algebraic obstruction  |
| avoidability-index-6-pattern | 3 | 0.08 | parked 2026-12-04 (§4): T=0.08; candidate generation + SAT for 5-unavoidability finite but possibly huge; statement fix: index-4 pattern is abwbcxcaybazac |
| great-circle-arrangement-3-colorability | 3 | 0.08 | parked 2026-12-04 (§4): T=0.08; next case n=12 = 1.03e10 arrangements, enumeration not downloadable at our disk budget; proof needs new ideas |
| guy-c8-distinct-subset-sums-a11 | 4 | 0.04 | parked 2026-12-04 (§4): T=0.04; settling a(11) needs ~100-1000x Dyson n=10 effort or much stronger pruning; infeasible without a new idea |
| kourovka-20-52-machale-order-minus-classes | 2 | 0.08 | parked 2026-12-04 (§4): T=0.08; open j=14 (r(G)=2^18, \|G\|<=442368), 34, 64, >120 need GAP-scale group constructions |
| kourovka-20-115-wilde-character-zero-order | 3 | 0.05 | parked 2026-12-04 (§4): T=0.05; active expert work (MNT 2026); a GAP sweep of the current CTblLib is cheap but unlikely to find anything |
| covering-system-moduli-p-minus-1 | 3 | 0.05 | parked 2026-12-04 (§4): T=0.05; both directions wide open; search space already exhausted far beyond our compute |
| factor-difference-sets-intersection | 3 | 0.05 | parked 2026-12-04 (§4): T=0.05; only tractable target is k=5 (6x5 all-square-sums grid), a hard Diophantine search; general answer likely NO but unprovable unco |
| johnson-wickes-six-permutations-shatter-triples | 2 | 0.05 | parked 2026-12-04 (§4): T=0.05; experts actively closing the 0.43% gap; small-n computation useless for the limit |
| kourovka-20-51-machale-odd-order-class-number | 2 | 0.05 | parked 2026-12-04 (§4): T=0.05; full proof out of reach by known families |
| kobon-triangles-k18 | 3 | 0.03 | parked 2026-12-04 (§4): T=0.03; side option only: independently check Srirangam certificates |
| triangle-into-n-congruent-triangles | 3 | 0.03 | parked 2026-12-04 (§4): T=0.03; scout target N=19 is dead; active competition; low novelty |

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
| salia-double-hall-cycle-covering-a | STALLED | salia-double-hall-cycle-covering-A | Computation round: \|A\|=8 not decided (1/19 root cases complete, no counterexample; Hamiltonian-path case killed after 150 nodes). n<=6 independently confirmed b |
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
