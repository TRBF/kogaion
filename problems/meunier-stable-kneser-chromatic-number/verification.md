# Verification report: Meunier s-stable Kneser, computational PARTIAL result
Verifier date: 2026-11-27. Code and outputs are in `verification_compute/`. I wrote my own enumerator, CNF encoder and CP-SAT model. I used ≤ 6 cores.

## Statement fidelity: MATCHES (instance-wise)
- Definition. AimPL 8.1 defines vertices as the k-subsets K ⊂ [n] with s ≤ |i−j| ≤ n−s for all i ≠ j in K, and edges as disjoint pairs. Meunier (arXiv:0912.4748, p.1) uses "s ≤ |i−j| ≤ n−s". CPZ (arXiv:2607.12912) uses min{j−i, n+i−j} ≥ s. Jonsson uses circular distance ≥ s in Z_n. These are all the same as the project's "cyclic distance ≥ s in Z_n". My enumerator (`vkg.py`) builds the sets by gap compositions. It asserts the literal 1-based |i−j| condition and agrees in count with brute force.
- Claimed value. χ = n−sk+s, which is the conjectured value. Every claimed instance has n > sk. The claims are per instance (s,k,n), not the general conjecture. The PARTIAL label is appropriate.
- Novelty. Nobody has found a reference covering s=3, k=4, n=15,16,17. CPZ Thm 1.5 needs n ≥ 112. Meunier's arXiv computations are for the r=3 HYPERGRAPH (n ≤ 14, k=4, r=3), not for graphs.
  - Side finding: Jonsson cites these computations as "(r,s)=(2,3) ... (n,k)=(14,4)". That looks like a mis-citation. So the graph case (3,4,14) may never have been checked in print. The project's run (and mine, `s3_k4_n14_c4`, DRAT VERIFIED) settles it anyway.
  - Odd s ≥ 5. I checked lit_check's derivation against Jonsson's Theorem 1.3, read from the manuscript. The condition (tn mod s)(k−1) < d is correctly derived.
  - Novelty does NOT depend on Jonsson's unrefereed theorem being correct. Jonsson can only shrink the open set, and every claimed instance is outside the set he covers.
  - Conversely, (5,4,25), (7,4,33) and the intermediate chain links are covered by Jonsson Thm 1.3, so they are "new" only if Jonsson is disregarded. The report and the summary should flag (5,4,25) as well as (7,4,33).
  - Residual: Meunier's published JCTA version was not accessed, so it may contain more computations. Low risk.

## Star-removal lemma: proved independently (CORRECT)
Let n−1 ≥ sk, assume χ(KG_s(n−1,k)) ≥ n−1−sk+s, and let φ be a proper c-colouring of KG_s(n,k), where c = n−sk+s−1. Suppose colour class j lies inside St(i). This includes the case where class j is empty.

Define g: {0..n−2} → Z_n∖{i} by g(x) = i+1+x (mod n). It is a bijection that preserves cyclic order. If A = {a_0 < … < a_{k−1}} is s-stable in Z_{n−1}, the internal gaps of g(A) are unchanged. The wrap gap changes from (n−1)−(a_{k−1}−a_0) to n−(a_{k−1}−a_0), so it grows by 1. Hence g(A) is s-stable in Z_n and avoids i. Because g is injective, disjointness is preserved, so g embeds KG_s(n−1,k) as an (induced) subgraph on the vertices avoiding i. No vertex avoiding i has colour j, so φ colours this copy with c−1 = n−1−sk+s−1 colours. That contradicts the hypothesis.

Base case: at n = sk every gap is exactly s, so the vertices are the s sets {a, a+s, …}, a = 0..s−1. They are pairwise disjoint, so KG_s(sk,k) = K_s with χ = s.

Counting step: colour classes are independent sets, i.e. intersecting families. By the lemma each class has no common element. So |V| ≤ c·h_s(n,k), and c·h < |V| is a contradiction. The `nostar` clauses ("for every colour j and element i, some vertex of colour j avoids i") encode exactly this lemma, and the clauses are valid even for empty classes. The `hall` variant is also valid by the same argument with r removed points, but no claim uses it.

## Symmetry breaking (encode.py): sound
- Clique fixing. The fixed vertices are pairwise disjoint, so in any proper colouring they get distinct colours, and permuting colours sends them to 0..q−1. `cnf_check.py` checks this disjointness.
- Value precedence on colours q..c−1 over the non-clique vertices. The auxiliary u[i,j] means exactly "colour j used among rest[0..i]". A colour j > q at position i requires u[i−1, j−1]. This is standard and compatible with clique fixing, because colours ≥ q are unused on the clique. It is also compatible with nostar, which is invariant under colour permutation.
- Empirical test (`test_sb.py`). I took 30 random proper colourings, each found on my SB-free CNF, for each of 8 (s,k,n,c) SAT cases, 2 of them with nostar. After canonicalisation, every one satisfies encode.py's CNF (`test_sb.txt`).
- The rotation symmetry breaking in hm_verify ("some member contains 0") is valid because rotation preserves stability, intersection and non-star-ness.

## Independent recomputation (my own code: vkg.py / solve.sh / hcp.py / hdrat.py)
Encoding: ALO + edge clauses only, with optionally the s "arithmetic" sets or ⌊n/k⌋ disjoint sets fixed. There is no precedence. I solved with CaDiCaL (binary DRAT → drat-trim) and cross-checked with kissat.

1. Upper bound. The colouring min(min K, t−1) with t = n−sk+s is proper for every instance below (`upper_proper=True`). It is SAT at c = χ for (3,4,15) and (3,4,16) as controls.
2. Direct UNSAT at c = n−sk+s−1, DRAT VERIFIED with my CNFs:
   - s=3, k=4: (3,4,15) with no symmetry breaking at all; (3,4,16); also (3,4,13) and (3,4,14).
   - (5,3,17) with no symmetry breaking.
   - (7,3,23): no symmetry breaking with cadical and kissat; DRAT VERIFIED with fixing.
   - (5,4,24) and (5,5,29), each also kissat UNSAT.
   - The whole n = sk+2 family, s ∈ {5,7,9,11,13} × k ∈ {3,4,5,6}, all 20 instances, all DRAT VERIFIED (`sk2_family.txt`). This includes (9,4,38), (11,4,46), (7,6,44) and (13,6,80).
3. Kept proofs re-checked (`recheck_kept.txt`), 56 runs, i.e. all non-s=2 `runs/*.drat.xz`. In each case I regenerated the CNF with encode.py, found it byte-identical to the stored CNF, and the drat-trim result was `s VERIFIED`. `cnf_check.py` returned OK on all of them except the 3 `hall` variants (not supported by the checker, and unused) and 2 cases with C(n,k) > 2e7 where the brute force was skipped: s9_k6_n56 and s13_k6_n80. My own CNFs independently cover those (item 2).
4. Lemma-based SAT with my own nostar CNF, DRAT VERIFIED: (5,5,28), (5,6,33), (5,6,34), (5,4,25).
5. Chains: exact h_s(n,k) by CP-SAT (`hcp_s5k3.txt`, `hcp_chains.txt`). Every link satisfies c·h < |V|:
   - s5k3, n=16..22: h = 0,5,7,9,12,15,18. This equals the project's exact values. The chain is also fully DRAT-certified with my own sequential-counter encoding (`hdrat_s5k3.txt`).
   - s7k3, n=22..30: h = 0,5,7,9,11,13,16,19,22. At n=30, c·h = 330 < 550.
   - s9k3, n=28..38: h = 0,5,7,9,11,13,15,17,20,23,26. At n=38, c·h = 494 < 988.
   - s5k4, n=21..25: h = 0,9,16,26,38. Tight links: 54 < 55, 112 < 115, 208 < 210, all DRAT re-certified with my encoding. At n=25, 342 < 350, so (5,4,25) also follows by counting. That last value comes from CP-SAT only: my DRAT run for h ≤ 38 was stopped after about 25 min.
   - s7k4, n=29..33: h = 0,9,16,26,38, with 418 < 462 at n=33.
   - s5k5 n=26 and s5k6 n=31: h = 0.
   - The project's threshold-mode certificates (h ≤ ⌊(N−1)/c⌋) are consistent with these exact values.
6. Cube for (3,4,17):
   - `cube_check.py` re-run: tree complete, 25 internal nodes, 31 UP-closed, 120 leaves.
   - Base CNF regenerated: byte-identical, and `cnf_check.py ... nostar` OK.
   - 14 leaves re-solved from the regenerated base plus the cube units, all UNSAT and DRAT VERIFIED (`leafcheck_n17*.txt`). That is 10 random leaves (seed 2026) plus the 4 hardest by recorded time, including leaf 0, the 288 s leaf.
   - Independent cross-check: kissat on MY CNF (nostar + 4 disjoint sets fixed, no precedence, no cube) returned UNSAT in 789 s (`run17.txt`). This check has no DRAT.
   - Lemma-free run: kissat on my CNF WITHOUT nostar (4 disjoint sets fixed only) returned UNSAT in 797 s (`run17b.txt`). This has no DRAT, but it shows (3,4,17) holds independently of the lemma.

## Issues found
1. results_summary.json vs report.md (MINOR, bookkeeping). The JSON omits (5,4,25), (9,4,38), (11,4,46) and the sk+2 family that the report claims. It lists (7,4,33), which the report omits. `chain_s7k3.txt` contains a spurious "CHAIN BROKEN at n=30" line, from a crashed first attempt, followed by a successful n=30 record (runs/hm_s7_k3_n30/result.json). None of this affects correctness.
2. Novelty labelling (MINOR). (5,4,25), (7,4,33) and the chain intermediates are covered by Jonsson Thm 1.3 (unrefereed), so they are not new if Jonsson is accepted. The lit-check open list uses Meunier "(14,4)" as a known graph result, but Meunier's arXiv computation is for r=3 hypergraphs. This only matters for marking things known, never for the claimed instances, and (3,4,14) is now settled by computation anyway.
3. Proof retention (MINOR). Most DRAT proofs, including all cube leaves and all hm certificates, were deleted after checking. The deletion is documented and the proofs can be regenerated, and I regenerated a sample. A third party must re-run to re-check them.
4. Dependency structure (NOT an error, but must be stated). These claims are conditional on lower-n cases through the star-removal lemma:
   - (3,4,17) on (3,4,16).
   - (5,3,22), (7,3,30) and (9,3,38) on their full chains.
   - (5,6,34) on n=31..33.
   - (5,4,25) on n=21..24.
   - (7,4,33) on n=29..32.
   Every link is now independently confirmed, and the lemma is correct.
5. Tooling caveat, not a flaw in the claims. drat-trim prefixes its output lines with "\r", so `grep '^s '` misses the verdict. The project's scripts use substring tests ("s VERIFIED" in stdout / grep -E 's (VERIFIED|...)'), which are correct, and "s NOT VERIFIED" does not match. I checked a negative control: a truncated proof gives NOT VERIFIED.

No FATAL or GAP issue found.

## Verdict per instance group
- s=3, k=4: n=15, n=16 (direct DRAT): CORRECT.
- (3,4,17) (lemma + cube, all checks above): CORRECT. The certified proof is conditional on (3,4,16), which is itself proved. A lemma-free kissat run also returns UNSAT.
- n = sk+2 family, s ∈ {5,7,9,11,13}, k ∈ {3..6}, including (5,3,17), (7,3,23), (9,3,29), (11,3,35), (5,4,22), (7,4,30), (9,4,38), (11,4,46), (5,5,27), (5,6,32): CORRECT.
- (5,4,24) and (5,5,29) (direct): CORRECT.
- Counting chains (5,3,22), (7,3,30), (9,3,38) and (7,4,33): CORRECT.
- Mixed or lemma chains (5,4,25) and (5,6,34): CORRECT.
- Novelty: genuine for the instances on the lit-check open list. It does not depend on Jonsson being right. (5,4,25) and (7,4,33) are not new if Jonsson's Thm 1.3 is accepted.

## Verdict: CORRECT (as a PARTIAL, instance-wise computational result)

## Confidence: high
- Every claimed instance group was reproduced with independent code: my own enumerator, encoding, CP-SAT model and solvers, plus DRAT re-checks.
- The lemma is short and I re-proved it.
- The SB soundness argument is standard and passed empirical testing.
- The remaining risks are bookkeeping and novelty, specifically the unaccessed published Meunier version.
