# Verification report: disproof of the Kamatchi–Arumugam conjecture via ACY Lemma 2 (2026-12-02)

What was checked: "Derivation 1" in `novelty_check.md`. The claim is that some twin-free graph is not distance antimagic. The construction is G = S(F), the subdivision of F ~ G(N,p) with p = sqrt(52 ln N / N), and the argument rests on Lemma 2 (r = 2) of Axenovich–Caro–Yuster, arXiv:2102.02487 (EJC 112 (2023) 103712).

Source used: the author PDF math.haifa.ac.il/raphy/papers/global-sum-dist.pdf (19 pp.). I read Lemma 2's statement and its full proof (pp. 4–6) myself.

## Statement fidelity: MATCHES

- **What the conjecture says.** A distance antimagic labeling is a bijection f : V -> {1..|V|} whose open-neighbourhood sums w(v) = sum_{u in N(v)} f(u) are pairwise distinct. The conjecture says G is distance antimagic iff N(u) != N(v) for all u != v. The "only if" direction is trivial, so a counterexample must be a twin-free graph with no such bijection.
- **The graph G is a valid candidate.** It is simple and twin-free. It is also connected whp, since F is connected whp because p >> ln N / N, and subdividing preserves connectivity. So the counterexample stands even if the conjecture is restricted to connected graphs.
- **No quantifier problem.** The conjecture is a universal statement. Showing that one graph exists, by a random construction, is enough to refute it.

## Step-by-step check

1. **Lemma 2 for r = 2, checked against the PDF.** The parameters are q = sqrt(13·r·r!) = sqrt(52), p = q sqrt(ln N)/sqrt(N), and s = floor(N^r/(2r·r!)) = floor(N^2/8). The lab's parameters match these exactly.
   - **The published statement is only an existence claim.** It says some H exists with |E| = Θ(N^{3/2} sqrt(log N)) and s(H) >= cN^2. The whp version with these explicit constants comes from the proof, not the statement. I therefore re-checked the proof:
   - **Class decomposition.** Fix f : [N] -> [s], with labels arbitrary positive integers that need not be injective. The pairs split into classes H_k = {pairs with sum k}. The labeling f distinguishes F iff each class contains at most one edge of F. The classes are disjoint, so the events are independent. This gives p' = prod_{k in K} phi(h_k), where phi(t) = (1-p)^t + t p (1-p)^{t-1} = Pr[Bin(t,p) <= 1]. Correct.
   - **Inequality (1).** Write log phi(t) = (t-1) log(1-p) + log(1+(t-1)p). This is linear plus concave, hence concave, and concavity gives (1). I also checked it numerically. After smoothing, every value is x or x+1 with x >= 2, because each h_k >= 2.
   - **Inequality (2).** Since log phi is concave with log phi(0) = 0, the ratio log phi(t)/t is nonincreasing, so the maximum over t >= 2 is at t = 2. Checked numerically. This gives p' <= phi(2)^{h/4} = (1-p^2)^{h/4} <= e^{-p^2 h/4}.
   - **Lower bound on h.** There are at most 2s-1 <= N^2/4 classes, so h >= C(N,2) - N^2/4 >= N^2/6 for N >= 6. Correct.
   - **Union bound.** e^{-p^2 h/4} <= e^{-(52/24) N ln N} = N^{-13N/6}. Then s^N p' <= (N^2/8)^N N^{-13N/6} = o(1). Correct.
   - **Edge count.** |E(F)| ~ p·C(N,2) = sqrt(13) N^{3/2} sqrt(ln N), which is about 3.61 N^{3/2} sqrt(ln N). This is concentrated, by Chernoff. Correct.
2. **Transferring the labeling** (the point the lab asked me to check carefully).
   - Let g be a distance antimagic labeling of G = S(F). For a subdivision vertex e = uv, w(e) = g(u) + g(v).
   - The definition requires all |V(G)| weights to be distinct. In particular the |E(F)| weights of the subdivision vertices are distinct.
   - So g restricted to V(F) is an injective map V(F) -> [|V(G)|] with pairwise distinct edge sums on F, that is, a distinguishing labeling of F with labels at most |V(G)|.
   - The weights of original vertices (sums of the labels on their incident subdivision vertices) play no role. Dropping them only weakens the hypothesis, which is legitimate.
   - Lemma 2 excludes every f : [N] -> [s], injective or not. So once |V(G)| = N + |E(F)| <= floor(N^2/8), we get a contradiction.
   - The size comparison is N + 3.6 N^{3/2} sqrt(ln N) versus N^2/8. This needs sqrt(N) >~ 28.8 sqrt(ln N), i.e. N ~ 8–9·10^3. Correct order of magnitude.
3. **Twin-freeness of S(F).**
   - A subdivision vertex has neighbourhood {u,v}, and distinct edges give distinct pairs.
   - An original vertex has as neighbourhood the set of its incident edge-vertices. Two original vertices share this set only if both are isolated or they form a K2 component.
   - Neighbourhoods of the two kinds lie in disjoint parts. They could coincide only if both were empty, and subdivision neighbourhoods are never empty.
   - Whp min deg(F) ~ Np = sqrt(52 N ln N), so there are no isolated vertices and no K2 components. Correct.
4. **Concrete numerics** (my own script, exact h bound C(N,2) - (2s-1)).
   - At N = 9300: log(s^N · e^{-p^2 h/4}) is about -1.3·10^5, so the union bound is far below 1.
   - E|E(F)| is about 9.77·10^6, with standard deviation about 3·10^3. With a 10% margin, N + 1.1·E|E| is about 1.08·10^7, which is at most s = 10,811,250.
   - The expected number of isolated vertices is essentially 0.
   - So for N = 9300 a single sample F works with probability close to 1, and a counterexample of order about 10^7 exists. This matches the lab's "~10^7".

## Issues found

1. **novelty_check.md step 2 (twin-freeness), MINOR.** The text names only the K2-component exception. Two isolated vertices of F would also be twins in S(F). This is covered, because the min-degree remark rules out isolated vertices, but it should be stated explicitly.
2. **Citation framing, MINOR.** The published Lemma 2 claims only that some H exists. The whp statement with explicit constants that the lab uses comes from the proof. A write-up should cite "the proof of Lemma 2" or reproduce it. It is half a page and self-contained, so it is easy to include. Bollobás–Pikhurko 2005 is the original r = 2 source.
3. **Non-constructive, INFO, not an error.** No explicit counterexample is exhibited, and the smallest counterexample order remains unknown. The result must be phrased as an existence statement.
4. **Derivation 2, not verified.** I did not check the complement / Lemma 1 / Corollary 1 route or its degenerate case. Derivation 1 does not depend on it and suffices on its own.

No FATAL issue and no GAP found. In particular, the transfer concern raised in the dispatch resolves in the disproof's favour. The lab worried about labels on subdivision vertices and about labels going up to |V(G)| rather than N^2/8. Only the original vertices' labels enter the edge sums, and those labels are at most |V(G)|, which is at most N^2/8 in the chosen range.

## Verdict: CORRECT

The conjecture "every twin-free graph is distance antimagic" (Kamatchi–Arumugam 2013; AimPL Conj. 1.45) is false. Twin-free, connected counterexamples of order about 10^7 exist, by a non-constructive random argument. This follows from the proof of ACY Lemma 2 for r = 2 (equivalently Bollobás–Pikhurko) together with the subdivision transfer. The tree conjecture (KA Conj 3.2) is not affected.

## Confidence: high (about 90–95%)

- Every inequality in the r = 2 proof was re-derived by hand. Concavity and inequality (2) were also checked numerically.
- The transfer argument is three lines, and I checked it against the exact definition.
- The residual risk has two sources:
  - The conjecture's source might impose an extra hypothesis I could not confirm. The AimPL page failed to load (expired TLS certificate). The definition used here is the standard KA one, and the statement.md wording is open-neighbourhood with no restriction.
  - The novelty question, i.e. whether someone has already observed this, was not part of this check.
