# Computation report: Horak-Rosa, XP(2n,S) Class 1 (n=4k+1, |S|=k)

Status: STOPPED EARLY on orchestrator order (machine out of memory). Everything below is either
verified or explicitly marked partial / in progress.

## What was computed (precise ranges, definitions used)
- Definition exactly as in statement.md: vertices Z_n x {1,2}; layer 1 = Circ(n,S), layer 2 = Circ(n,Sbar),
  Sbar = {1..2k}\S; spokes x1x2. Class 1 means a proper (2k+1)-edge-colouring.
- Symmetry reduction. The group is G = (Z_n^*/{+-1}) x Z_2, acting by S -> aS (distances reduced into
  {1..2k}) and S -> Sbar. Both maps are graph isomorphisms:
  (i) For a a unit mod n, the map (x,l) -> (ax,l) is a bijection on vertices. It sends a layer-1 edge at distance d to
      one at distance dist(ad). Multiplication by a permutes the distance classes {1..2k}, so it maps S onto aS
      and Sbar onto the complement of aS. Spokes go to spokes. So XP(2n,S) ≅ XP(2n,aS).
  (ii) The map (x,l) -> (x,3-l) swaps the layers and fixes the spokes, so XP(2n,S) ≅ XP(2n,Sbar).
  The independent verifier also checks these maps edge by edge on the actual graphs: for every k-subset when
  k<=7, and for 300 random subsets when k=8,9.
- Orbit counts. Explicit canonical-form enumeration agrees with an independent Burnside count
  (run2/orbit_counts.txt):

| k | n | C(2k,k) | |G| | orbits | Class 1 (certified) | max SAT time (s, loaded machine) | hardest S |
|---|---|---|---|---|---|---|---|
| 1 | 5 | 2 | 4 | 1 | 0 (Petersen, Class 2; DRAT-verified UNSAT) | 0.01 | {1} |
| 2 | 9 | 6 | 6 | 1 | 1/1 | 0.05 | {1,2} |
| 3 | 13 | 20 | 12 | 3 | 3/3 | 0.07 | {1,2,4} |
| 4 | 17 | 70 | 16 | 7 | 7/7 | 0.34 | {1,2,3,8} |
| 5 | 21 | 252 | 12 | 23 | 23/23 | 0.65 | {1,..,5} |
| 6 | 25 | 924 | 20 | 52 | 52/52 | 1.34 | {1,2,3,4,5,12} |
| 7 | 29 | 3432 | 28 | 128 | 128/128 | 4.7 | {1,2,3,7,10,11,12} |
| 8 | 33 | 12870 | 20 | 659 | 659/659 | 6.8 | {1,2,3,6,9,10,12,16} |
| 9 | 37 | 48620 | 36 | 1367 | 1367/1367 | 13.1 | {1,..,8,10} |
| 10 | 41 | 184756 | 40 | 4654 | PARTIAL: 793/4654 SAT, 0 UNSAT | 37.4 | {1,..,7,11,14,18} |
| 11 | 45 | 705432 | 24 | 29520 | not started | | |

VERIFIED RESULT: for every k = 2..9 and every k-subset S, XP(2n,S) is Class 1. No Class 2 instance appeared,
apart from the Petersen graph at k=1. For k=10, 793 of the 4654 orbit representatives were certified Class 1 when the
run was killed. Those 793 colourings are stored but have NOT been run through the independent verifier,
because the verifier's coverage check needs a complete file.

## Method + files (all under compute/run2/)
- `xp.py`: definitions, the canonical edge order used by the certificates, and the orbit enumeration.
- `orbit_count_burnside.py`: Burnside cross-check of the orbit counts. Output: `orbit_counts.txt`.
- `solve.py K NPROC [plain|refl]`: SAT via pysat CaDiCaL 1.9.5. The encoding uses direct one-hot variables,
  pairwise AMO per edge and per (vertex, colour), and an implied ALO per (vertex, colour). Colour symmetry is broken by fixing the
  colours of the 2k+1 edges at vertex (0,1). The script RESUMES: it skips representatives already in `certs/k{K}.txt`.
  An UNSAT instance would be dumped as `certs/k{K}_UNSAT_<S>.cnf` for a DRAT proof.
- Certificates: `certs/k{K}.txt` has one line per orbit representative, `s1,..,sk <colour string>`. Colour j is the j-th character
  of 0-9a-zA-Z, and the string runs along the canonical edge order (for x=0..n-1: layer-1 edges (x,x+d) for d in sorted S;
  layer-2 edges (x,x+d) for d in sorted Sbar; spoke (x,1)(x,2)). `certs/k{K}_log.jsonl` holds per-S times.
  Sizes: k8 0.38 MB, k9 0.99 MB, k10 would be about 4.2 MB (under 5 MB).
  Sizes: k10 4.1 MB (committed). k11 is 31 MB (18.7 MB gzipped), over the 5 MB limit, so `certs/k11.txt` is gitignored and
  NOT in the repository; `certs/k11_log.jsonl` (3.2 MB, per-S times, 29,520 orbits all SAT) is. Regenerate k11 with
  `python solve.py 11 NPROC plain` in this directory (about 75 min wall on 15 cores, see `run_plain_k11.log`), then check it
  with `python verify_independent.py 11`. A copy of the generated file is kept off-repo by the maintainer.
- `verify_independent.py K`: INDEPENDENT checker. It does not import xp/solve. It rebuilds the graph from the literal
  definition (all pairs, d(x,y)=min(|x-y|,n-|x-y|)), re-implements the edge order from its documentation, and checks
  that the decoded edges equal the edge set, that colours are in 0..2k, and that every vertex sees 2k+1 distinct colours. It also checks
  that all C(2k,k) subsets are covered by a certified representative, with an explicit isomorphism check as described above.
  Mutation-tested: a single changed colour gave "colour clash", and a dropped line gave "uncovered".
  Run for k=2..9: all OK.
- `k1_control.sh`: confirms XP(10,{1}) is isomorphic to the Petersen graph. It runs kissat (UNSAT) and drat-trim, which reports `s VERIFIED`
  (files `certs/k1_UNSAT_1.cnf`, `certs/k1.drat`).
- `nauty_class_check.py K T`: second exact method. nauty `countg --A` computes the class with its own edge-colouring code.
  k=1: class 2. k=2,3,4: all class 1. k=5: 22/23 class 1, 1 timeout (120 s), S={1..5}. k=6: 45/52 class 1, 7 timeouts (60 s).
  It never reported class 2 for k>=2.
- `autgroups.py K`: |Aut| of each representative via nauty `countg --a`. Generically |Aut| = 2n (dihedral); see below.
- `structure_refl.py K NPROC`: reflection-equivariant colouring test (written, NOT yet run in this session).
- Earlier interrupted session: `compute/sat/` (old scripts, results k1..k8 jsonl, logs). Its logs report all orbits SAT for k<=9 (k9 file deleted).
  These were NOT reused. Everything was recomputed in run2. The old logs agree with the new results.
- Logs: `run2/run_plain_k1-10.log`, `run2/nauty_class_k5.log`, `run2/nauty_class_k6.log`.

## Results / observations (observations are NOT verified facts unless stated)
- Fact: each layer has odd order n, so it has no perfect matching. So each layer is Class 2 (χ'=2k+1),
  and the approach "two Class 1 circulant layers plus the spoke matching" cannot work. Fact (easy): XP is Class 1 iff both layers
  have (2k+1)-edge-colourings with the SAME missing-colour function m: Z_n -> colours (the spoke at x gets m(x)). Each colour is missed
  at an odd number of vertices, and the total over all colours is n.
- Fact (short proof): no colouring is equivariant under rotation with a colour permutation that has a fixed point. A fixed colour class is a
  rotation-invariant perfect matching, which must be the spoke set, and then each layer would be 2k-edge-colourable. The earlier session's SAT runs
  found no rotation-equivariant colouring for any colour-permutation cycle type for k<=5.
- Fact (short proof): a colouring equivariant under the reflection σ: x -> -x forces π to be an involution with exactly one fixed colour.
  That colour class contains spoke 0 and the 2k σ-fixed chords {d/2, -d/2}.
  Observation (earlier session's SAT logs, compute/sat/structured_refl*.log): such colourings exist for every orbit when k=2 and k=4,
  and for no orbit when k=3, 5, 7. A parity pattern is possible here (k even: σ-symmetric colourings exist), but it is unproven and
  untested for k=6, 8, 10. To test it, run `structure_refl.py`.
- |Aut(XP)| = 2n for most S. Larger groups appear for special S (e.g. k=6, n=25, S={1,4,6,9,10,11}: |Aut| = 2,000,000).
- Hardness: SAT time grows slowly (max 13 s at k=9 on a heavily loaded machine). The hardest instances tend to have S close to an interval {1..k}.

## Candidate counterexamples
None. Every instance solved for k>=2 was SAT. No UNSAT CNF was produced except the k=1 Petersen control.

## How to resume (on the 16-core/64 GB VM; run from compute/run2/, PY=<repo>/.venv/bin/python)
1. Finish k=10 (resumes from the 793 done): `$PY solve.py 10 14 plain`. Estimated 1-2 CPU-hours total. Then `$PY verify_independent.py 10`.
2. k=11 (29520 orbits; certificate about 31 MB raw, so gzip and add to .gitignore, or split into <5 MB chunks):
   `$PY solve.py 11 14 plain`, then `$PY verify_independent.py 11`. Estimate: tens of CPU-hours.
3. Structure: `for k in 2 3 4 5 6 7 8 9 10; do $PY structure_refl.py $k 14; done` (tests the even-k σ-symmetry pattern).
4. Optional second method: `$PY nauty_class_check.py 5 3600` / `6 3600`, to resolve the nauty timeouts.
5. Control: `./k1_control.sh`. Orbit counts: `$PY orbit_count_burnside.py 1 2 ... 11`.
Runtimes so far (16 cores shared, load 45-70): k<=7 under 30 s each, k=8 216 s, k=9 581 s wall with 8 workers.

## Limitations
- k=10 is incomplete (793/4654), and its partial certificates are not yet independently verified. k>=11 was not attempted.
- The nauty cross-check is incomplete for k=5,6 (timeouts) and was not run for k>=7. The verification for k<=9 rests on the
  checked explicit colourings, which needs no trust in the solver.
- I did not read Horak-Rosa (2005) (inaccessible). They may already contain small-k checks.
