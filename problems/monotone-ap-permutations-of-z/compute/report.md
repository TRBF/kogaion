# Computation report — Erdős #195 (saved by orchestrator from computer-agent hand-back)

**Bottom line:** nothing bears on whether k = 3 or 4.

- **Plain windows are useless:** every finite set of integers has an ordering with no monotone 3-AP (2-adic/binary order: x before y iff bit ν₂(y−x) of x is 0). Checked [−m,m] for m<60 and m=100..600, all [−a,b] a,b<40. Any finite obstruction must encode order type ω (every integer at a finite position).
- **Bounded-lag lists are impossible** (LAG(n,λ): ordering of [−n,n], no monotone 4-AP, y before x ⇒ |y| ≤ λ|x|; by König, UNSAT at one n ⇒ no lag-≤λ list of ℤ). Certified UNSAT (CaDiCaL DRUP, own checker, kissat+glucose agree): λ=2 at n=10; λ=5/2 at n=21; λ=3 at n=40; **λ=4 at n=92** (311k lemmas). λ=9/2 (Lopez's claim): SAT to n=100; n=120,140 unfinished.
- **Lag obstruction is not specific to ℤ:** ℕ (which HAS a 4AP-free list, Ho) also dies under bounded lag (λ=2 at n=19, 5/2 at 50, 11/4 ≤100). So these certificates measure "bounded lag impossible", not the ℤ/ℕ difference. Ho's list itself places 8 after 2623.
- **Ho ⊕ mirror merges die immediately** (2-AP cores, hand-provable): with x↦−x UNSAT from K=11; x↦−1−x from K=5.
- **Ho's list as the nonnegative half of a list of ℤ is NOT finitely blocked:** fixing Ho's order on its 354-entry prefix with free negatives is SAT with [−40,−1] and (158 entries) [−130,−1].
- SAT witnesses at λ=4 are alternating-sign blocks with magnitude ratio ≈ 4, listed top-down.

## Files
tools/ap4.py, tools/ordsat.py, tools/drup_check.c; lag/lag_stream.py, lag/run1.sh, lag/minscan.sh, lag/certify.sh, lag/cnf/*.cnf+*.drup.gz; windows/trivial_windows.py; merge/ho.py, merge_sat.py, merge_core.py, extend_half.py; out/lag_results.log, out/certificate_lag4_n92.txt, out/orders/*.json, out/merge_*.txt, out/extend_ho_to_Z.txt.
Also: compute/forcing/ (solver 02 cross-sign lag theorem, R=7/4) and compute/construction/ (solver 01 lemmas).
