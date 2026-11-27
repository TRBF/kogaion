# Computation report — Meunier's s-stable Kneser conjecture, small open cases (saved by orchestrator from computer-agent hand-back; see compute/results_summary.json)

Graph KG_s(n,k): k-subsets of Z_n with pairwise cyclic distance ≥ s; edges = disjoint pairs. Conjecture: χ = n − sk + s. Upper bound colouring min(min K, n−sk+s) verified on every instance. c := n−sk+s−1 colours refuted.

## Star-removal lemma (hand-proved)
If χ(KG_s(n−1,k)) = n−1−sk+s then in any proper c-colouring of KG_s(n,k) no colour class lies inside a star St(i). (Order-preserving bijection Z_{n−1} → Z_n∖{i} embeds KG_s(n−1,k) as induced subgraph of the sets avoiding i.) Tools: "nostar" SAT clauses; counting step: if c·h_s(n,k) < |V| (h = largest non-star intersecting family) then χ ≥ c+1 given the n−1 case. Chains start at n = sk (KG = K_s).

## Settled (all with DRAT proofs verified by drat-trim; cube runs re-checked by cube_check.py)
(3,4,15) χ=6 direct 0.26 s; (3,4,16) χ=7 direct 8.9 s; **(3,4,17) χ=8** SAT+nostar cube (120 leaves + 31 UP-closed, all DRAT); (5,3,17), (5,3,22) [counting chain 16..22, exact h = 0,5,7,9,12,15,18]; (7,3,23), (7,3,30) [chain]; (9,3,29), (9,3,38) [chain]; (11,3,35); (5,4,22), (5,4,24), (5,4,25); (5,5,27), (5,5,29); (5,6,32), (5,6,34) [mixed chain]; (7,4,30); (9,4,38); (11,4,46); and the whole n = sk+2 family for s ∈ {5,7,9,11,13}, k ∈ {3,4,5,6} (direct, < 3 s each).
Controls reproduced: Schrijver graphs, CPZ's s=3,k=3 n ≤ 14.

## Not settled
(3,4,18) [~100× cost growth per n; >100 CPU-h]; (5,4,26) [29/30 cube leaves done; counting fails: h=55 > 54]; hence (5,4,27),(5,4,32); (5,5,30/32); (11,3,46) [chain stopped at 45]; (7,4,34) [UNSAT in 194 s, DRAT check cut off] hence (7,4,37),(7,4,38).

## Data / conjectures
- α = star size in every computed case (EKR holds); χ_f = n/k (useless).
- Exact h_3(n,4) for n=13..17: 0, 9, 17, 29, 45; counting fails throughout s=3.
- **Conjecture:** h_s(sk+2, k) = C(k+1,2) − 1 independent of s (tested s=3..8, k=3..7); then counting proves Meunier at n=sk+2 whenever 2s > k²−k−4. Extremal families for k=3 are "triangle type".
- For n = sk+e, e=3,4, h appears to stabilise in s below C(k+e−1,k−1) = lim |V|/c ⇒ Meunier for fixed (k,e) and large s may follow by counting.
- (3,4,15) not vertex-critical for 5 colours (core keeps 55/75 vertices).

## Limitations
Lemma-dependent chains; threshold-mode h certificates bound h only; symmetry breaking (clique fixing, precedence, rotation) justified by hand; most DRAT proofs deleted after checking (regenerable); a racy cube run was discarded and rerun; open-instance list relies on lit-check derivation (Jonsson unrefereed).

## Files
kg.py, test_build.py, encode.py, cnf_check.py, run.sh, cube.py, cube_check.py, hm_verify.py, chain_cert.sh, mixed_chain.sh, alpha_hm.py, hm_table.py, satcheck.py, core.py, subtest.py, avoid_test.py; outputs control_output.txt, sat_summary.txt, upper_check.txt, alpha_hm_*.txt, hm_*.txt, hmv_s5k3.txt, chain_s*.txt, mchain_s*.txt, cube_*.out, runs/*.drat.xz, results_summary.json.
