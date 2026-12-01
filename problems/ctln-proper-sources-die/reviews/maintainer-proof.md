# Verification report: ctln-proper-sources-die (external PR)

## Statement fidelity: MATCHES
- Curto-Morrison 2301.12638 OQ13 (re-read from the arXiv PDF): proper source = source with an out-edge j->k, k != j; asks for x_j(t) -> 0 regardless of initial conditions. Morrison-Curto 1804.01487 Conjecture 2 (verbatim from PDF): "Proper sources always die and are never active in an attractor of a network." Lienkaemper 2209.07583 Conjecture 10.2: "Let j be a source in a graph G. Then lim x_j(t)=0", introduced by "We conjecture that proper sources die in general". The PR proves the proper-source version for theta, delta > 0 and 0 < eps < 1, which contains the legal range eps < delta/(1+delta). The isolated-vertex remark (x_j = theta fixed point) is correct, so "proper" is needed.
- Initial states are x(0) >= 0. That is the CTLN convention. "Regardless of initial conditions" read as all of R^n is not covered (bounds y_i <= theta and x_i <= M use x >= 0). MINOR.
- Lean statement (read, not compiled): W, y and IsTrajectory encode the CTLN correctly (G l i = edge l->i, diagonal weight 0). Source: forall i, not G i j. Proper: G j k with k != j. Conclusion: Tendsto (x . j) atTop (nhds 0). Trajectories are a hypothesis, not constructed. That is harmless, because the field is globally Lipschitz. proper_source_dies_legal follows from the eps<1 version. I could NOT compile it: the permission classifier denied the lake build, so the axioms are unconfirmed by me.

## Step-by-step check (my own derivation)
(a) Source row. W_jl = -1-delta for every l != j because there are no edges into j, so y_j = theta - (1+delta)(S - x_j) exactly. That matches (1). y_k - y_j = (-1+eps)x_j + (1+delta)x_k + sum_{i != j,k}(W_ki + 1 + delta)x_i, and every coefficient in the sum is >= 0. That matches (2).
(b) Threshold. S' >= n theta - (n(1+delta)-delta)S is correct: S' = -S + sum[y_i]_+ >= -S + sum(theta - (1+delta)(S - x_i)). By comparison, liminf S >= S_* > theta/(1+delta). The bound holds only for t >= T, but the proof uses it only from T on, so that is fine. Forward invariance of {x_j <= eta} after T: on that set y_j <= 0, so x_j' = -x_j. A standard sup-argument rules out leaving through x_j = eta, where x_j' = -eta < 0. OK.
(c) x_k(0) = 0 is handled. Step 2 shows d = x_k - x_j satisfies d' >= eps|d| whenever d < 0 (using eps <= 1 in the y_j <= 0 case). So {d >= 0} is forward invariant and |d| decays exponentially while d < 0. Hence x_k >= x_j - o(1) > eta/2 eventually, and log x_k is only used after that. This step is Lienkaemper Prop 10.5 (strong domination: k strongly dominates j because W_kj = -1+eps > -1-delta = W_jk and W_ki >= -1-delta = W_ji). The credit is correct.
(d) Lyapunov algebra re-derived: (log r)' = [y_j]_+/x_j - [y_k]_+/x_k.
  - If y_j > 0: (log r)' <= (y_j/x_j)(1-r) - (1+delta) + (1-eps)r.
  - If y_j > 0 and r <= 1: y_j/x_j <= (1+delta)(1 - eta/M), which gives -(delta+eps)r - (1+delta)kappa(1-r) <= -min(delta+eps, (1+delta)kappa).
  - If y_j > 0 and 1 < r <= 1+rho: the bound is <= -(delta+eps) + (1-eps)rho <= -(delta+eps)/2.
  - Phi = log r + alpha x_j with alpha = c/(2(1+delta)M). If y_j <= 0: Phi' <= -alpha eta. If y_j > 0: x_j' <= y_j <= (1+delta)M, so Phi' <= -c/2.
  - All of this is correct. eps < 1 is used only for: W < 0 (so y_i <= theta and x_i <= M), d' >= eps|d| when y_j <= 0, and (1-eps)rho <= rho. The legal bound eps < delta/(1+delta) is never used. The claim "works for all 0 < eps < 1" holds.
(e) Limit argument. Phi' <= -min(alpha eta, c/2) < 0 uniformly for all large t, so Phi -> -infinity. But Phi >= log(eta/M) because x_j > eta and x_k <= M. That is a contradiction, so x_j > eta forever is impossible and x_j -> 0 by Step 1. No Barbalat-type step is needed: the decrease rate is uniform. Complete.
(f) Circularity: none. Step 2 uses only x_j > eta (the contradiction hypothesis) and gets x_k bounded below from it. It does not use x_j -> 0.
(g) Edge cases. n = 2: the sum in (2) is empty and S_* = theta/(1+delta/2). Fine. k has other in-edges, k is itself a source of others, or j has several out-edges: only one edge j->k is used, and the other inputs to k enter with nonnegative coefficients. Fine. x_j(0) = 0: the proof is general (x_j can become positive). Fine.
Corollary (attractors). S >= S_* on complete bounded orbits by the comparison estimate. The alpha-limit set is compact and invariant, and by the theorem it contains q with q_j < eta/2. Then z_j(0) <= eta e^{t_m} -> 0. Correct. It is not formalized, and the PR says so.

## Numerics (own code, scratchpad/pr1_num/)
- sim.py: 1500 random CTLNs with solve_ivp/LSODA (rtol 1e-10), n = 2..8. eps is drawn three ways: in the legal range, in [0.9, 0.999], and anywhere in (0,1). 1/4 of the runs have x_k(0) = 0 and 1/7 have x_j(0) = 0. Result at T = 400: 0 cases with x_j > 1e-6. Phi' <= -min(alpha eta, c/2) was checked at 9,499 trajectory points in the proof's region: 0 violations.
- pointwise.py: adversarial random states in the region {S >= theta/(1+delta)+eta, eta < x_j <= M, x_i <= M, r <= 1+rho}, with eps up to 1-1e-6 and delta in [0.01, 31]. 263,909 points, 0 violations. The minimal relative slack is about 7e-11, so the bound is tight but valid. This is expected: it is attained at the endpoints of the convex combination.
- edge.py: n = 2 with eps in {0.999, 0.5, 0.004} and x_k(0) = 0; a 3-cycle fed by the source with eps = 0.99; a chain where k is a source of the rest and x_j(0) = 0. In all of these x_j -> 0. Decay is slow for small eps (consistent with c ~ eps).
- The PR's compute/check_inequalities.py also reproduces: all slacks >= -7e-14, and 0/3180 runs not dead in the exhaustive n <= 4 case.

## Issues found
1. Step 2, "Hence liminf d >= 0": compressed. It needs (i) {d >= 0} forward invariant and (ii) |d| <= |d(t0)| e^{-eps(t-t0)} while d < 0. Both follow at once from d' >= eps|d| for d < 0. MINOR.
2. State space is x(0) >= 0 only. The sources' "regardless of initial conditions" is read in the CTLN convention (nonnegative orthant). MINOR (convention, not an error).
3. Lean build not reproduced by this verifier (permission denied for lake). The Lean theorem statement was read and is faithful. The axiom claim (propext, Classical.choice, Quot.sound; no sorry) is unconfirmed here. The orchestrator must compile it before SOLVED_FORMAL. GAP in evidence, not in the mathematics.
4. Novelty: the thesis has Theorem 10.1 (some source dies), Lemma 10.3 (it needs x_1 <= x_k + eta for ALL k) and Prop 10.5 (gives only x_k + eta > x_j for one dominated pair). These leave the general claim as Conjecture 10.2, and OQ13 (2023) calls it open. The ratio/Lyapunov closing step is not in the thesis. A light search of 2025-26 arXiv found no prior proof. Not exhaustive. MINOR / for the lit-checker.

## Verdict: CORRECT
I did not find an error in the mathematics. Every inequality was re-derived by hand, and numerical checks (trajectory-level and adversarial pointwise) agree with each bound, including eps close to 1. The only open item is mechanical: the Lean file still needs compiling, and #print axioms needs checking, before a SOLVED_FORMAL status.

## Confidence
High (about 90%) in the mathematical proof. The argument is short and elementary, and every step was re-derived and numerically stress-tested. Medium in the "formal" part, because I could not compile the Lean file.
