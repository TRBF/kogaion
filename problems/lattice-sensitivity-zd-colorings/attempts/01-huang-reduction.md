# Attempt: reduce to the Boolean cube and apply Huang without losing the min-width k

## Summary (3 lines)
Attempted: replace Boppana's block-function reduction (which costs a factor k) by a *degree* reduction: the corner function G(z)=C(sum z_i b_i e_i) on {0,1}^d has degree >= sqrt(d/2) (Nisan-Szegedy, since G(0)=red, G(e_i)=blue); a telescoping identity transfers a nonzero corner Fourier coefficient on S to a nonzero mixed difference on a UNIT subcube x+{0,1}^S of Z^d, whose restriction then has full degree |S|; Huang's s(g) >= sqrt(deg g) applies inside that unit subcube, which is an induced copy of Q_|S| in Z^d.
Proved: for EVERY nontrivial colouring C of Z^d (no assumption on the min-width), s(C) >= (d/2)^{1/4}; with Tal's bs(f) <= deg(f)^2 this becomes s(C) >= d^{1/4}. Matches Aaronson's "polynomially related" ask (d <= 2 s^4, vs. the construction d = 2s^2 - s); does NOT reach k*sqrt(d).
Verdict: FULL PROOF CLAIMED of a uniform polynomial lower bound s(C) >= (d/2)^{1/4} (i.e. the "Omega(d^{1/4})" target); Aaronson's stronger sqrt(d) form remains open. The proof is short; it needs independent verification precisely because it is short.

## Statement as attacked (verbatim)
Consider the $d$-dimensional integer lattice, $Z^d$.  Call two points in $Z^d$ "neighbors" if their Euclidean distance is 1 (i.e., if they differ by 1 on exactly one coordinate).
Let $C$ be a two-coloring of $Z^d$, which makes each point either red or blue.  We'll assume $C$ has the following "nontriviality" property: the origin is colored red, but on each of the $d$ axes through the origin, there's a point on that axis that's colored blue.
Let the "sensitivity" of a point $x$ with respect to $C$, or $s_x(C)$, be the number of $x$'s neighbors that are colored differently from $x$.  Then let $s(C) = \max_{x \in Z^d} s_x(C)$.
QUESTION: Can you give me any decent lower bound on $s(C)$ in terms of $d$?  For example, that $s(C) \ge k \sqrt{d}$ for some constant $k > 0$?

## Argument (full detail)

Notation. Write the colouring as F: Z^d -> {+1,-1}, F = +1 for red, -1 for blue. So F(0)=+1 and for each
i in [d] there is b_i in Z\{0} with F(b_i e_i) = -1. For a Boolean function g:{0,1}^m -> {+1,-1}:
  hat g(S) = 2^{-m} sum_z g(z) (-1)^{sum_{i in S} z_i},  deg g = max{|S| : hat g(S) != 0},
  s_u(g) = #{j : g(u xor e_j) != g(u)},  s(g) = max_u s_u(g).

Step 0 (WLOG b_i > 0). The reflection x_i -> -x_i is an automorphism of the lattice graph Z^d fixing the
origin and mapping axis i to itself; composing C with it preserves every s_x (up to relabelling x) and
nontriviality. Apply it for each i with b_i < 0. Henceforth b_i >= 1 for all i.

Step 1 (corner function has large degree). Define G:{0,1}^d -> {+1,-1}, G(z) = F(sum_i z_i b_i e_i).
Then G(0) = +1 and G(e_i) = -1 for every i (e_i = i-th unit vector of {0,1}^d).
Claim: deg G >= sqrt(d/2).
Proof (Nisan-Szegedy 1994, "On the degree of Boolean functions as real polynomials"). Let D = deg G and
let P be the unique multilinear real polynomial of degree D agreeing with G on {0,1}^d. Symmetrise:
  p(k) := average of P(z) over z in {0,1}^d with |z| = k.
By Minsky-Papert symmetrisation, there is a univariate real polynomial q of degree <= D with q(k) = p(k)
for k = 0,1,...,d. (Each monomial z_T, |T| = t, averages over the weight-k slice to C(k,t)/C(d,t), a
polynomial in k of degree t.) Since G is +-1 valued, |q(k)| <= 1 for k = 0..d; q(0) = G(0) = 1 and
q(1) = (1/d) sum_i G(e_i) = -1. By the mean value theorem |q'(xi)| = 2 for some xi in (0,1).
Ehlich-Zeller / Rivlin-Cheney lemma (Nisan-Szegedy, Lemma 3.8): if q is a real polynomial with
b_1 <= q(k) <= b_2 at every integer k in [0,n], and |q'(xi)| >= c for some real xi in [0,n], then
deg q >= sqrt(c n / (c + b_2 - b_1)). Here n = d, b_1 = -1, b_2 = 1, c = 2: deg q >= sqrt(2d/4) = sqrt(d/2).
So D = deg G >= deg q >= sqrt(d/2). (Equivalently: bs(G) >= d, because the d singleton blocks are all
sensitive at z = 0, and Nisan-Szegedy's bs(f) <= 2 deg(f)^2.) With Tal's bs(f) <= deg(f)^2
(A. Tal, ITCS 2013) one gets deg G >= sqrt(d).

Step 2 (telescoping a corner coefficient down to a unit subcube). Fix S subset [d] with |S| = D and
hat G(S) != 0. Write z = (z_S, z_{S^c}). Then
  2^d hat G(S) = sum_{w in {0,1}^{S^c}} sum_{U subset S} (-1)^{|U|} G(1_U, w)
              = (-1)^{|S|} sum_{w} (Delta^corner_S F)(a(w)),
where a(w) = sum_{j in S^c} w_j b_j e_j and, for a point a,
  (Delta^corner_S F)(a) := sum_{U subset S} (-1)^{|S \ U|} F(a + sum_{i in U} b_i e_i).
Since hat G(S) != 0, some w has (Delta^corner_S F)(a(w)) != 0. Fix this a := a(w).
Let tau_i be the shift operator (tau_i H)(x) = H(x + e_i) on functions H: Z^d -> R. The tau_i commute and
  Delta^corner_S = prod_{i in S} (tau_i^{b_i} - 1),
  tau_i^{b_i} - 1 = (tau_i - 1)(1 + tau_i + ... + tau_i^{b_i - 1})      (b_i >= 1).
Hence, with Delta_S := prod_{i in S}(tau_i - 1) (the unit mixed difference),
  (Delta^corner_S F)(a) = sum_{t in prod_{i in S} {0,...,b_i - 1}} (Delta_S F)(a + sum_{i in S} t_i e_i).
The left side is nonzero, so there is a lattice point x = a + sum_{i in S} t_i e_i with (Delta_S F)(x) != 0.

Step 3 (the unit subcube has a full-degree restriction). Let m = |S| = D and define g:{0,1}^S -> {+1,-1},
g(u) = F(x + sum_{i in S} u_i e_i). Then
  (Delta_S F)(x) = sum_{U subset S} (-1)^{|S\U|} g(1_U) = (-1)^{|S|} 2^m hat g(S) != 0,
so deg g = m (S is the whole variable set of g).

Step 4 (Huang). Huang, Annals of Math. 190 (2019), Theorem 1.2: for every Boolean function
f:{0,1}^n -> {+1,-1}, s(f) >= sqrt(deg f). Hypotheses: f any Boolean function; holds for g.
So some u in {0,1}^S has s_u(g) >= sqrt(m).
Step 5 (transfer). For j in S, the points y = x + sum u_i e_i and y' = y +- e_j (the image of u xor e_j)
are lattice neighbours (differ by 1 in exactly coordinate j), distinct for distinct j. Hence
s_y(C) >= s_u(g) >= sqrt(m) = sqrt(deg G) >= (d/2)^{1/4}.

Conclusion: s(C) >= (d/2)^{1/4} for every nontrivial colouring, equivalently d <= 2 s(C)^4;
with Tal's bs <= deg^2, s(C) >= d^{1/4}, i.e. d <= s(C)^4.

Remark on constants: I state the main theorem with Nisan-Szegedy (s(C) >= (d/2)^{1/4}), which is the
classical, certainly-correct bound bs(f) <= 2 deg(f)^2. The d^{1/4} version depends on Tal's
bs(f) <= deg(f)^2, which I believe to be correct and published but did not re-verify here.

Why k disappears. Boppana's reduction builds a block-symmetric function whose sensitivity counts all
b_i bits of a block, costing a factor k. Here we never compare sensitivities across scales: only
*degree* passes from the coarse corner cube to the fine lattice, and degree (a nonvanishing top mixed
difference) is exactly what telescoping preserves -- the corner mixed difference is a sum of unit mixed
differences. Sensitivity is then measured inside a single unit subcube, which is an induced Q_m in Z^d.

## What was actually proved (precise)
Theorem. Let C be a red/blue colouring of Z^d with the origin red and, for each i in [d], some point
b_i e_i (b_i != 0) blue. Then there is a set S of coordinates with |S| = deg(G) >= sqrt(d/2) and a lattice
point x such that the restriction of C to the unit cube x + {0,1}^S has full Fourier degree |S|;
consequently s(C) >= sqrt(|S|) >= (d/2)^{1/4} (and >= d^{1/4} using Tal's bs <= deg^2).
More generally: s(C) >= sqrt(deg G) for the corner function G of ANY choice of blue axis points.

This settles the "polynomially related" version (d <= 2 s(C)^4) of Aaronson's question, uniformly in the
min-width. It does not give Aaronson's example target s(C) >= c sqrt(d).

## What blocks the rest
Two square-root losses: deg G can be as small as about sqrt(bs(G)) with bs(G) >= d, and Huang gives only
s >= sqrt(deg). To get c*sqrt(d) one would have to bypass degree, e.g. by proving a direct
"sensitivity vs block sensitivity" statement. For Boolean functions the best known bound is
bs <= s^4 (via Huang), and whether bs = O(s^2) holds is open. So this method cannot reach sqrt(d), and the
sqrt(d) form looks at least as hard as that open Boolean problem. [Context only; I did not derive a formal
reduction from the sqrt(d) lattice statement to bs = O(s^2).]

## Useful lemmas (independently checkable, with proofs)
L1 (telescoping). For F: Z^d -> R, S subset [d], b_i >= 1, a in Z^d:
  sum_{U subset S} (-1)^{|S\U|} F(a + sum_{i in U} b_i e_i)
    = sum_{t in prod_{i in S}[0,b_i-1]} sum_{U subset S} (-1)^{|S\U|} F(a + t + 1_U).
Proof: operator identity prod (tau_i^{b_i}-1) = prod (tau_i - 1) * prod (sum_{t<b_i} tau_i^t), commuting shifts.
L2 (degree restriction). If the corner function has hat G(S) != 0 then some unit subcube on coordinates S
has a restriction of full degree |S|. Proof: Steps 2-3.
L3. Unit subcubes x + {0,1}^S are induced copies of Q_|S| in the lattice graph, so lattice sensitivity
dominates Boolean sensitivity of the restriction.

## Computational evidence
problems/lattice-sensitivity-zd-colorings/compute/huang/check_telescoping.py : on random +-1 functions on
boxes prod[0,b_i] (d = 3,4,5, b_i <= 4) with F(0)=+1, F(b_i e_i)=-1, checks (i) deg G >= sqrt(2d/3)
(stronger than the proved sqrt(d/2); held in all trials), (ii) existence of a unit subcube on the top
coefficient's support S with nonzero mixed difference (L2), (iii) in-box sensitivity >= sqrt(deg G).
All 560 trials pass. (Random colourings have large sensitivity, so (iii) is only a sanity check.)
