# Verification report (disproof, verifier B, independent reconstruction)

Scope: the claimed disproof of the Kamatchi-Arumugam / AimPL 1.45 conjecture ("every graph in which all vertices
have distinct open neighbourhoods is distance antimagic"). The claimed counterexample is the subdivision S(F) of a
random graph F = G(N,p) with p = sqrt(52 ln N / N), N ~ 10^7, via Axenovich-Caro-Yuster (arXiv:2102.02487) Lemma 2, r=2.
I followed the instructions and read only `statement.md` from this problem directory. I rebuilt the whole argument
from scratch. Scratch scripts (not committed): /tmp/vB/{ub.py, scan.py, mc.py, transfer.py, wsidon.c}.

## Statement fidelity: MATCHES (one minor wording issue, see Issue 1)
The source says: label V(G) bijectively with {1..|V(G)|}, and require the open-neighbourhood label sums to be pairwise
distinct. The conjecture is "distance antimagic iff all vertices have distinct neighbourhoods". The "only if"
direction is trivial, so a disproof only needs a twin-free graph that is not distance antimagic. The source does
not require connectivity, but my counterexample is connected anyway (see below), so it also works if
connectedness is assumed implicitly.

## Independent argument
**Transfer lemma (precise statement).** Let F be a simple graph with N vertices and m edges, and let S(F) be its
subdivision (order N+m).
- (T1) S(F) is twin-free if and only if F has at most one isolated vertex and no K2 component. Proof: N(e) for an
  edge-vertex e=uv is the nonempty set {u,v} ⊂ V(F). N(u) for an original vertex is the set of edges at u, which
  is a subset of E(F). Two edge-vertices are never twins because their pairs are distinct. An edge-vertex and an
  original vertex could only be twins if both neighbourhoods were empty, which cannot happen. Two original
  vertices u≠v are twins only if they have the same set of incident edges, which means both are isolated or both
  have edge set exactly {uv}. In particular, minimum degree >= 2 implies twin-free.
- (T2) If S(F) is distance antimagic, then some injective g : V(F) → [N+m] has all edge sums g(u)+g(v), uv in E(F),
  pairwise distinct. Proof: restrict the labelling to V(F) and read off the sums at the edge-vertices.
  The converse is not claimed and is not needed.

**Union bound (my own).** Fix any g : [N] → [M]. Injectivity is not used, so this bounds a superset of the
labellings we care about. Group the P = C(N,2) vertex pairs by the sum g(u)+g(v). There are k' <= K := 2M-1
nonempty classes, with sizes c_s, and Σ(c_s - 1) = P - k'. Edges are independent, and the g-sums of edges are
distinct if and only if each class contains at most one edge. Therefore

P_g = Π_s (1-p)^{c_s-1}(1+(c_s-1)p) = exp(-Σ φ(c_s-1)), where φ(y) = q y - ln(1+p y) and q = -ln(1-p).

φ is convex with φ(0)=0 and φ' >= q-p > 0. Jensen's inequality gives Σφ(y_s) >= ψ(k') with ψ(k) = kφ((P-k)/k).
Next, ψ'(k) = φ(y) - (y+1)φ'(y) <= 0, because convexity with φ(0)=0 gives φ(y) <= yφ'(y). So ψ is decreasing, and
ψ(k') >= ψ(K) whenever K < P. Hence

P(∃ g:[N]→[M] with distinct edge sums) <= exp(N ln M - ψ(2M-1)).

I set M = N + m0 with m0 = floor(1.05 pP). The bad events are:
- some g in [M]^N works;
- m > m0 (Chernoff/KL bound);
- min degree <= 1 (bounded by N[(1-p)^{N-1}+(N-1)p(1-p)^{N-2}]);
- F disconnected (bounded by Σ_k C(N,k)(1-p)^{k(N-k)}).

If the probabilities of these events sum to less than 1, some graph F avoids all of them. For that F, S(F) is
connected and twin-free, has order N+m <= M, and is not distance antimagic by (T2).

**Numbers** (mpmath, 60 digits, natural logs):

| N | p | ln P(∃g) | ln P(m>m0) | ln P(δ<=1) | ln P(disconn.) | order of S(F) <= |
|---|---|---|---|---|---|---|
| 10^7 | sqrt(52 ln N/N)=0.009155 | -8.23e10 | -5.68e8 | -91944 | -45759 | 4.806e11 |
| 10^6 | sqrt(52 ln N/N) | -2.35e9 | -1.69e7 | -27145 | -13388 | 1.407e10 |
| 2000 | 0.08 | -2207 | -214 | -154 | -159 | 169,916 |
| 1100 | 0.14 | -127.2 | -121.4 | -153.6 | -158.8 | 89,954 |

All totals are below 0, so a counterexample exists. The claim's parameters work with a very large margin. Also,
M = N+m ≈ 4.8e11 is far below the ACY threshold N^2/8 = 1.25e13, so the cited lemma also applies. I checked the
ACY constants from the paper's HTML: q = sqrt(13 r·r!) = sqrt(52) and s = N^r/(2r·r!) = N^2/8 for r=2. The paper's
labellings are not required to be injective, which only makes the cited statement stronger than what is needed.

**Sanity checks.**
(i) Monte Carlo for fixed g (N=9, p=0.4, M=20): the exact product formula matches simulation (0.0675 vs 0.0668,
0.0134 vs 0.0132, 0.0567 vs 0.0569), and the Jensen bound lies above in each case.
(ii) Transfer test: I took all 174 graphs F with <= 6 vertices (networkx atlas) for which S(F) is twin-free. For
every one, the edge-sum condition (T2) holds (checked exhaustively) and S(F) is distance antimagic. This was
exhaustive when |S(F)| <= 9 and by found witnesses otherwise. No case violates (T2). As expected, there is no
small counterexample. I also found no instance where the necessary condition holds but S(F) fails.

**Independent deterministic route (it confirms the result; it is not the claim's argument).** For F = K_n,
condition (T2) says that the labels of the n original vertices form a *weak Sidon set* in [1, n + C(n,2)].
Ruzsa's bound says a weak Sidon set in [1,L] has size at most L^{1/2} + 4L^{1/4} + 11. This bound fails for
n >= 203, L = n(n+1)/2. So S(K_203), which is twin-free, connected and of order 20,706, is not distance antimagic,
given Ruzsa's published bound. Backtracking shows that weak Sidon sets of size n do fit for n <= 13, so S(K_n) is
not a counterexample for small n.

## Issues found
1. Wording of "order ~10^7" (MINOR). N = 10^7 is the order of F, not of the counterexample. S(F) has order N+m ≈
   4.6–4.8·10^11. Any write-up should say "S(F) with |V(F)| = 10^7, order ≈ 4.8·10^11", or use the smaller
   parameters above.
2. Hidden conditions (MINOR, all discharged). Three things must be stated explicitly: m is random, so M = N+m must be
   bounded jointly; twin-freeness of S(F) needs min degree >= 2, or at least no K2 component and <= 1 isolated
   vertex; and the derandomisation needs one F satisfying all events at once. I checked each of these numerically
   above. If the claim omits any of them, that is an exposition gap, not a mathematical one.
3. No error was found in the core reasoning. The transfer direction used, (T2), is the correct one, the
   inequality directions are correct, and Jensen/monotonicity are valid as proved above.

## Verdict: CORRECT
The conjecture is false. A connected twin-free graph that is not distance antimagic exists. One such graph is
S(F) with F = G(10^7, sqrt(52 ln N/N)), as claimed. Smaller ones exist too: order <= 89,954 by my bound, and
S(K_203) of order 20,706 using Ruzsa's bound.

## Confidence: high
The union bound is elementary, and I derived it independently with explicit exponents. The margins are enormous
(about e^{-45000} at the claimed N), and two independent routes agree. Residual risk: the reading of the conjecture
(open neighbourhoods, labels 1..|V|) is taken from the verbatim AimPL text, and that text matches what I used.
