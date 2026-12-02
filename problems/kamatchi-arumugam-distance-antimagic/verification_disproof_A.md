# Verification report: disproof A (subdivided G(N,p), via Axenovich-Caro-Yuster Lemma 2)

Verifier: independent. I read only `statement.md` from this problem directory. I fetched arXiv:2102.02487 (PDF) and re-derived the proof of Lemma 2 for r = 2 line by line. I re-ran the analytic inequalities and the thresholds numerically with my own scripts.

## Statement fidelity: MATCHES

- Conjecture (AimPL 1.45, statement.md): G is distance antimagic, meaning there is a bijection V -> {1..|V|} whose open-neighbourhood sums are pairwise distinct, **iff** all open neighbourhoods are distinct. The nontrivial direction is "twin-free implies distance antimagic". A single twin-free graph with no such labeling refutes it. The claim produces exactly that object. The source does not ask for connectivity, but G is connected whp anyway because F is connected whp.
- The disproof is existential (whp, for a fixed large N) and gives no explicit graph. That is logically sufficient.

## Re-derivation of ACY Lemma 2 with r = 2 (the paper's exact constants)

Paper (p. 5): q = sqrt(13 r r!), p = q sqrt(ln N)/sqrt(N^{r-1}), s = floor(N^r/(2r r!)). With r = 2 this gives q^2 = 52, p = sqrt(52 ln N / N), s = floor(N^2/8). This matches the claim.

1. Fix any map f:[N] -> [s]. It need not be injective; the union bound covers all s^N maps, so it covers injective ones too. The classes H_k = {pairs e : f-sum(e) = k} partition the pairs. f distinguishes H iff |E(H) ∩ H_k| <= 1 for every k. The H_k are disjoint, so the events are independent and p' = prod_{k in K} phi(h_k), where phi(t) = P[Bin(t,p) <= 1] = (1-p)^{t-1}(1+(t-1)p) and K = {k : h_k >= 2}. **OK.**
2. Inequality (1) (smoothing) is equivalent to discrete concavity of log phi(t) = (t-1)log(1-p) + log(1+(t-1)p), which is a linear term plus a concave term. **OK.** A numeric check of the second differences over p in (0,1) and t < 2000 found 0 violations. Smoothing keeps |K| and h fixed, so x = floor(h/|K|) >= 2.
3. Since phi <= 1 and b >= h/(2x), we get p' <= phi(x)^b <= phi(x)^{h/(2x)}. The other case uses x+1 >= 2 in the same way. **OK.**
4. Inequality (2), max_{t>=2} phi(t)^{1/t} = phi(2)^{1/2}. I checked it numerically on a grid of 20001 values of p and t < 3000 and found 0 violations. Analytically, the t = 3 case reduces to 1+3p-4p^3 <= 1+3p+3p^2+p^3, and the limit 1-p <= sqrt(1-p^2) also holds. So p' <= (1-p^2)^{h/4} <= exp(-p^2 h/4). **OK.**
5. Counting: the number of possible sums is at most 2s-1 <= N^2/4, so at most N^2/4 pairs lie in classes with h_k = 1. Hence h >= C(N,2) - N^2/4 = N^2/4 - N/2 >= N^2/6 for N >= 6. **OK.**
6. p' <= exp(-(52 ln N/N)(N^2/6)/4) = N^{-13N/6}. Then s^N p' <= (N^2/8)^N N^{-13N/6} = 8^{-N} N^{-N/6} -> 0. **OK**, and with a large margin. At N = 9300 the log of this bound is about -125506.

## Transfer, twin-freeness, threshold

- **Transfer.** In G = S(F) a subdivision vertex w_uv has N(w_uv) = {u,v}, so its neighbourhood sum is f(u)+f(v). If f is distance antimagic on G, then the sums f(u)+f(v) are pairwise distinct over the edges of F, and g = f|_{V(F)} maps injectively into [|V(G)|], which is contained in [floor(N^2/8)] once |V(G)| <= floor(N^2/8). Such a g is a distinguishing labeling of F with labels in [s], which whp does not exist. **OK.**
- **Twin-freeness of S(F).** Two subdivision vertices have neighbourhoods {u,v} and {u',v'}, which are equal only if the edges are equal. An original vertex and a subdivision vertex cannot be twins: the subdivision vertex has 2 original neighbours, while the original vertex has only subdivision neighbours. Two original vertices u and u' are twins iff both are isolated in F, or uu' is a K2 component of F. Either case needs two vertices of degree <= 1 in F. At N = 9300 the probability that F has a vertex of degree <= 1 is at most N[(1-p)^{N-1} + (N-1)p(1-p)^{N-2}], roughly e^{-2360}. **OK.**
- **Threshold.** E|V(G)| = N + p C(N,2). The standard deviation of |E(F)| is about 2750 at N = 9300, where the slack s - E|V(G)| is about 1.03e6, i.e. about 370 standard deviations. The first N with E|V(G)| + 6 sd <= floor(N^2/8) is N = 7463, so "N >= ~9300" is conservative and correct. Also p < 1 there (p ≈ 0.226 at N = 9300). The constant 3.6 is sqrt(52)/2 ≈ 3.606. **OK.**

## Issues found

1. MINOR (presentation). The ACY Lemma 2 statement says "for every positive integer N", but its proof only works for large N. The claim correctly uses large N only, so this does not matter.
2. MINOR (presentation). The claim says "whp" without explicit failure probabilities. At N = 9300 all three failure probabilities can be made explicit: union bound about e^{-125506}, degree <= 1 about e^{-2360}, and an edge-count deviation of 370 sd. Each is astronomically small, so some F with all three properties exists. A final write-up should state these numbers.
3. NOT A CORRECTNESS ISSUE, but a "known?" flag for the lit-checker. The result is a short corollary of ACY (2021) Lemma 2 / Bollobas-Pikhurko via subdivision. ACY's concluding remarks (p. 18) also discuss open-neighbourhood variants and injective labelings. Someone may already have observed that the Kamatchi-Arumugam conjecture fails. This needs a literature check before any claim of novelty.

I found no fatal issue and no gap. The claim describes ACY's argument as giving "no map g into {1..floor(N^2/8)}", and the paper's proof does give exactly that. The paper's union bound is over all maps, so it also covers the injective restrictions that the transfer produces.

## Verdict: CORRECT

## Confidence

High (about 90%). I re-derived every step of the r = 2 proof with the paper's constants, checked the two "routine calculations" (1) and (2) analytically and numerically, and checked the transfer, twin-freeness and threshold independently. The remaining risk is the interpretation of the AimPL statement, e.g. if the intended class were restricted further than "graphs" (connected, or some other family). The statement as recorded, "A graph is distance antimagic iff all vertices have distinct neighborhood", is refuted, and G is connected whp anyway.
