# Attempt: B — algebraic / flow-theoretic (Z4 vs Z2^2 via the extension 0 -> Z2 -> A -> Z2 -> 0)

## Summary (3 lines)
Attempted: a group-uniform description of admissible boundaries in cubic graphs, a Z4/Z2^2 comparison, and a reduction of Problem 7.1 to statements about subgraphs.
Proved: (i) one exact admissibility criterion covering both groups (Thm 1). (ii) The two groups agree on every b ∈ {0,2}^V and on every "good" T, so almost-Z4 ⇔ almost-Z2^2 whenever Bad(G) ⊆ {∅} (Cor 3). (iii) The converse direction for every cubic graph: if some pair u≠v has G−u−v not 3-edge-colourable, G is neither almost-Z4- nor almost-Z2^2-connected; in particular **no non-bicritical snark has either property** (Thm 5). (iv) For class-2 cubic G, every nonzero boundary supported on {u,v} is admissible, in both groups, exactly when G−u−v is 3-edge-colourable (Thm 6). (v) Problem 7.1 follows from two subgraph statements (C1), (C2). (C2) is necessary, and its |S|=2 case is exactly bicriticality. Small cases of (C2) follow from cycles through 8 vertices.
Verdict: PARTIAL. The conjecture itself (bicritical ⇒ almost-connected) is NOT proved.

## Statement as attacked (verbatim)
"Problem 7.1. Every bicritical snark is almost-Z_2^2-connected and almost-Z_4-connected."
Definitions (source): snark = cubic, not 3-edge-colourable, cyclically 4-edge-connected, girth ≥ 5. Bicritical = G−u−v is 3-edge-colourable for all distinct u,v. A zero-sum b: V→A is admissible if b = ∂f for some f: E → A∖{0}. Almost-A-connected = every zero-sum b ≠ 0 is admissible (and b = 0 is not).

## Argument

Throughout, G = (V,E) is a finite cubic graph (loopless; parallel edges are harmless unless stated otherwise) with n = |V| (even) and a fixed orientation. A ∈ {Z4, Z2^2}. Encode A on {0,1,2,3}: for Z4 the integers mod 4; for Z2^2 we write 1=(1,0), 2=(0,1), 3=(1,1). In both groups D := {0,2} is a subgroup of order 2, and the quotient A/D is ≅ Z2. Write π: A → Z2 for the quotient map ("parity"). Every a ∈ A is uniquely a = t + 2β with t, β ∈ {0,1}. For Z2^2 this means t = first coordinate, β = second coordinate. For Z4 it means t = a mod 2 and β = bit 1 of a.
For b: V → A write b = t + 2β with t, β ∈ Z2^V, and T = T(b) := supp t = {v : b(v) odd}. For H ⊆ E, odd(H) := {v : deg_H(v) odd}. "Components of (V,H)" include isolated vertices. Put ε = 1 for Z4 and ε = 0 for Z2^2.

### Theorem 1 (exact criterion, both groups)
Let b be zero-sum. Then b is A-admissible iff there is H ⊆ E with odd(H) = T(b) such that for every component K of (V,H):
  Σ_{v∈K} β(v) ≡ |K| − ε·|T∩K|/2 (mod 2).        (★)
(|T∩K| is even because T∩K = odd(H)∩K is the set of odd-degree vertices of the graph H[K].)

Proof. Let f: E → A∖{0} be given. Put H := {e : f(e) odd}. Then f(e) = 2 on E∖H, the only nonzero element of D. Since π is a homomorphism, π(∂f(v)) = Σ_{e∋v} π(f(e)) = deg_H(v) mod 2. So ∂f = b forces odd(H) = T. Conversely, fix H with odd(H) = T. The nowhere-zero f with odd-set H are exactly f = f_H + 2·1_y with y ⊆ H. Here f_H := 1 on H and 2 on E∖H. For Z4, 1_y is the indicator, and 2·1 = 2 ≡ −2, so the orientation does not matter for the 2y part. For Z2^2, 1+2 = 3 = (1,1). Both groups give 2(x) ∈ D, and ∂(2·1_y)(v) = 2·(deg_y(v) mod 2) in both groups, because ±2 = 2. So ∂f = b ⟺ b − ∂f_H = 2·1_{odd(y)}.
Compute ∂f_H(v) = t(v) + 2c_H(v) for some c_H ∈ Z2^V. This holds because π(∂f_H(v)) = deg_H(v) mod 2 = t(v). So the condition is β + c_H = 1_{odd(y)} for some y ⊆ H. A set R ⊆ V is odd(y) for some y ⊆ H iff |R∩K| is even for every component K of (V,H). (Necessity: handshake lemma in each component. Sufficiency: in a spanning forest of H, every set that is even on each tree is a join: peel leaves.) So b is admissible via H iff Σ_K (β + c_H) ≡ 0 for every component K. It remains to show Σ_{v∈K} c_H(v) ≡ |K| − ε|T∩K|/2.
- Z2^2: the second coordinate of ∂f_H(v) counts the E∖H-edges at v mod 2, i.e. 3 − deg_H(v) ≡ 1 + t(v). So c_H(v) = 1 + t(v), and Σ_K c_H = |K| − |T∩K| ≡ |K| (|T∩K| is even).
- Z4: write ∂f_H(v) = σ(v) + 2(3 − deg_H(v)), where σ(v) = out_H(v) − in_H(v) and the second term collects the value 2 on the E∖H-edges at v (sign irrelevant since −2 = 2). Summing over v ∈ K: every H-edge has both ends in K and contributes +1 − 1 = 0 to Σ_K σ, and Σ_K 2(3 − deg_H(v)) = 2(3|K| − 2|H[K]|) ≡ 2|K| (mod 4). So Σ_K ∂f_H ≡ 2|K|. On the other hand Σ_K ∂f_H = Σ_K (t + 2c_H) ≡ |T∩K| + 2Σ_K c_H (mod 4). Therefore 2Σ_K c_H ≡ 2|K| − |T∩K| = 2(|K| − |T∩K|/2) (mod 4), i.e. Σ_K c_H ≡ |K| − |T∩K|/2 (mod 2). ∎
(Checked against brute force over all f for K4, K3,3, the prism and six random cubic graphs on 8 vertices: identical admissible sets for both groups. Script: attempts/B_scratch/crit.py.)

### Corollary 2 (good T)
Call an even T ⊆ V *good* if some H ⊆ E with odd(H) = T has (V,H) connected, and put Bad(G) := {even T : T not good}. If T(b) is good, every zero-sum b with this T is admissible, in both groups.
Proof. Use (★) with the single component K = V. For Z2^2 the condition reads Σβ ≡ n ≡ 0, which is the second coordinate of the zero-sum condition. For Z4 it reads Σβ ≡ n − |T|/2 ≡ |T|/2, which is the bit-1 part of Σb = |T| + 2Σβ ≡ 0 (mod 4). ∎
Remark: ∅ ∈ Bad(G) ⟺ G has no Hamiltonian cycle. A connected spanning even subgraph of a cubic graph is 2-regular and connected.

### Corollary 3 (Z4 vs Z2^2)
(a) For b = 2β ∈ {0,2}^V (T = ∅), the criterion (★) is the same for both groups: Σ_K β ≡ |K|. So 2β is Z4-admissible ⟺ (0,1)·β is Z2^2-admissible.
(b) For good T, both groups admit everything (Cor 2).
(c) Hence for a class-2 cubic graph with Bad(G) ⊆ {∅}: almost-Z4-connected ⟺ almost-Z2^2-connected ⟺ (C2) below.
(d) For T ∈ Bad(G)∖{∅} the two criteria differ by the term |T∩K|/2. A single translation γ_T cannot convert one into the other in general: if H's realise all three pairings of a 4-set T, a parity contradiction appears. On a cubic graph with a bridge (10 vertices), the per-T non-admissible β-sets for Z4 and Z2^2 are *different* (220 of 256 T's) but are always translates of each other, with equal counts (B_scratch/translate.py). I did not prove a general translate statement. **[GAP: precise Z4/Z2^2 relation for T ∈ Bad∖{∅} in general cubic graphs]**.

### Proposition 4 (Fourier/Tutte form)
For any abelian A and zero-sum b:
  N_A(G,b) := #{f: E → A∖0, ∂f = b} = Σ_{F ⊆ E : b(K)=0 for every component K of (V,F)} (−1)^{|E∖F|} |A|^{|F|−n+c(F)}.
Proof. Write [∂f = b] = |A|^{−n} Σ_{χ∈Â^V} Π_v χ_v(∂f(v) − b(v)). Summing over nowhere-zero f, an edge e = (u→v) contributes Σ_{a≠0} χ_u(a)\overline{χ_v(a)} = |A|[χ_u = χ_v] − 1. Expand Π_e(|A|[χ_u=χ_v] − 1) = Σ_F (−1)^{|E∖F|}|A|^{|F|} [χ constant on the components of F]. Then sum over χ constant on components: Π_K Σ_{ψ∈Â} \overline{ψ(b(K))} = Π_K |A|[b(K)=0]. ∎ (Classical; JLPT 1992.) The group dependence enters only through the "zero pattern" {K : b(K) = 0}. This explains Cor 3(a) again: for b ∈ {0,2}^V the zero patterns coincide in Z4 and Z2^2, so N_{Z4}(G,2β) = N_{Z2^2}(G,(0,1)β) exactly (an equality of counts, stronger than equal admissibility). I found no sign-free rewriting that proves positivity. The alternating sum stays alternating.

### Theorem 5 (converse direction, proved in general)
Let G be a cubic graph and u ≠ v vertices with G−u−v not 3-edge-colourable. Then b = c(1_u + 1_v) is not Z2^2-admissible for any c ≠ 0, and b = 2(1_u + 1_v) is not Z4-admissible. Hence G is neither almost-Z2^2- nor almost-Z4-connected. In particular **every non-bicritical snark is neither almost-Z2^2-connected nor almost-Z4-connected.**
Proof. Suppose f: E → Z2^2∖0 has ∂f = c(1_u+1_v). For w ∉ {u,v}, the three values at w are nonzero and sum to 0 in Z2^2. If two were equal, say x, x, the third would be 0, which is impossible. So the values at w are pairwise distinct. Restrict f to the edges of G−u−v. Every vertex of G−u−v is some w ∉ {u,v}, and its incident edges in G−u−v form a subset of its G-edges, so they get distinct colours from Z2^2∖0 (3 colours). This is a proper 3-edge-colouring of G−u−v, a contradiction. For Z4: 2(1_u+1_v) has T = ∅, and by Cor 3(a) it is Z4-admissible iff (0,1)(1_u+1_v) is Z2^2-admissible, which was just excluded. Both boundaries are nonzero and zero-sum. ∎
(This proves, for all snarks, the "opposite direction" the poser checked computationally on all 24-vertex snarks and the 32-vertex critical non-bicritical ones. It agrees with compute/results: every non-bicritical snark on 20–28 vertices fails, and the listed non-admissible representatives include 2·1_{u,v} for non-colourable pairs.)

### Theorem 6 (boundaries supported on two vertices)
Let G be a simple cubic class-2 graph and u ≠ v. The following are equivalent:
(a) G−u−v is 3-edge-colourable;
(b) every Z2^2-boundary c(1_u+1_v), c ≠ 0, is admissible;
(c) every nonzero Z4-boundary supported on {u,v}, namely a·1_u − a·1_v with a ∈ {1,2,3}, is admissible;
(d) some nonzero boundary supported on {u,v} is admissible, in either group.
Proof. (b)⇒(d) and (c)⇒(d) are trivial.
(d)⇒(a): for Z2^2 this is the proof of Thm 5. For Z4 with a = 2, use Cor 3(a) and then the Z2^2 case. For Z4 with a ∈ {1,3}: −f has boundary −b, so we may take a = 1. Then b = 1_u + 3·1_v, so T = {u,v} and β = 1_v. For any H with odd(H) = {u,v}, the vertices u,v lie in the same component K0. (★) for Z4 reads: 1 ≡ |K0| − 1 for K0, and 0 ≡ |K| for the other components, i.e. all components have even order. For the Z2^2-boundary (1,0)(1_u+1_v) we have T = {u,v} and β = 0, and (★) reads 0 ≡ |K| for every K. That is the same condition. So the Z2^2 case applies.
(a)⇒(b): take a proper colouring φ of G−u−v with colours Z2^2∖0. Extend it to the edges at u and v so that every w ∉ {u,v} sees three distinct colours. If w has degree 2 in G−u−v, give its unique edge to {u,v} the missing colour. If w has degree 1 (w adjacent to both u and v), give its two edges to u and v the two missing colours in either order. If uv ∈ E, give it any nonzero colour. The result f is nowhere-zero with ∂f(w) = 0 for w ∉ {u,v}. Since Σ_V ∂f = 0, ∂f(u) = ∂f(v) =: s. If s = 0, f is a nowhere-zero Z2^2-flow on the cubic graph G, i.e. a 3-edge-colouring of G, which contradicts class 2. So s ≠ 0. GL(2,2) ≅ S3 acts transitively on Z2^2∖0 and commutes with ∂. Applying α ∈ GL(2,2) with α(s) = c gives a nowhere-zero α∘f with boundary c(1_u+1_v).
(a)⇒(c): by (a)⇒(b), (0,1)(1_u+1_v) and (1,0)(1_u+1_v) are Z2^2-admissible. By the equivalences in the proof of (d)⇒(a), these give a = 2 and a = 1 for Z4, and a = 3 follows by negation. ∎
Consequence: for class-2 cubic G, "every nonzero boundary with support of size ≤ 2 is admissible" ⟺ G is bicritical, in either group. (Support of size 1 is impossible for a zero-sum b.) So bicriticality is *exactly* the 2-point case of almost-connectivity, and Problem 7.1 asks whether the 2-point case implies the general case.

### Reduction of Problem 7.1 (from Thm 1)
Define, for a cubic graph G:
- (C1) Bad(G) = {∅}: every nonempty even T ⊆ V is odd(H) for some connected spanning subgraph H. Equivalently, there is F ⊆ E with deg_F = 1 on V∖T and deg_F ∈ {0,2} on T, such that G − F is connected.
- (C2) For every nonempty even S ⊆ V (S = supp β), there is a family of vertex-disjoint cycles covering V∖S, each cycle containing an even number of vertices of V∖S. This is (★) for T = ∅. Isolated components must be single vertices with β = 1, i.e. in S. Each cycle C needs |C∩S| ≡ |C|.

Theorem 7. Let G be a class-2 cubic graph.
(i) G is almost-Z4-connected ⟹ (C2), and G is almost-Z2^2-connected ⟹ (C2).
(ii) (C1) ∧ (C2) ⟹ G is almost-Z4- and almost-Z2^2-connected.
(iii) (C2) restricted to |S| = 2 ⟺ G bicritical (by Thm 6).
Proof. (i): the boundaries 2·1_S (S ≠ ∅, |S| even) are nonzero and zero-sum in both groups, and by (★) with T = ∅ they are admissible iff the cycle family of (C2) exists. Under (★), a component K is either an isolated vertex, which needs β = 1, or a cycle (H even in a cubic graph ⇒ degrees 0 or 2). Note |S| even ⟺ zero-sum, in both groups. (ii): a nonzero b has either T ≠ ∅, so T is good by (C1) and Cor 2 applies, or T = ∅ and β ≠ 0, handled by (C2). b = 0 is not admissible because G is class 2: a nowhere-zero Z4- or Z2^2-flow on a cubic graph gives a 3-edge-colouring. ∎

Partial verification of (C2) in snarks. A snark is 3-connected. Its girth is ≥ 5, and a ≤2-edge cut in a cubic graph has a cycle on both sides (a side with k ≥ 2 vertices spans ≥ (3k−2)/2 ≥ k edges), which contradicts cyclic 4-edge-connectivity. For cubic graphs, vertex-connectivity equals edge-connectivity. If |V∖S| ≤ 8, the nine-point theorem (Holton–McKay–Plummer–Thomassen, Combinatorica 2 (1982): any 9 vertices of a 3-connected cubic graph lie on a common cycle) gives one cycle C ⊇ V∖S. That C alone satisfies (C2), because |C∖S| = |V∖S| is even and every vertex off C is in S. So (C2) holds for all S with |V∖S| ≤ 8, in every snark. Bicritical or not, this part is independent of Thm 6. **[Citation check: I recalled the 9-point theorem from memory and did not re-read the paper here.]** For S = V, take the empty family. So the open part of (C2) is 4 ≤ |S| ≤ n−10.

## What was actually proved (precise)
1. Thm 1: exact admissibility criterion (★) for cubic graphs, uniform in A ∈ {Z4, Z2^2} (differing only by ε|T∩K|/2).
2. Cor 2 / Cor 3: Z4- and Z2^2-admissibility coincide for all b ∈ {0,2}^V (even with equal counts N, Prop 4) and for all b whose odd-set T is good. Hence for class-2 cubic graphs with Bad(G) ⊆ {∅}, almost-Z4 ⟺ almost-Z2^2.
3. Thm 5: every cubic graph with a pair u ≠ v such that G−u−v is not 3-edge-colourable is neither almost-Z4- nor almost-Z2^2-connected. In particular all non-bicritical snarks fail both. This is the converse of Problem 7.1, fully proved.
4. Thm 6: for class-2 cubic G, admissibility of the nonzero boundaries supported on {u,v} (any one of them, or all, in either group) ⟺ G−u−v is 3-edge-colourable.
5. Thm 7: Problem 7.1 ⇐ (C1) ∧ (C2) for bicritical snarks; (C2) is necessary; (C2) for |S| = 2 is exactly bicriticality; (C2) holds when |V∖S| ≤ 8 (modulo the cited 9-point theorem).
NOT proved: Problem 7.1 itself, (C1) for bicritical snarks, (C2) for 4 ≤ |S| ≤ n−10.

## What blocks the rest
- (C2) for |S| ≥ 4 from the |S| = 2 information. Given cycle families H_{uv} for pairs, I see no way to merge them: symmetric differences of even subgraphs keep evenness but lose coverage of V∖S. A Kempe-type move (flip y along an arc of an H-cycle) toggles a pair {p,q} in or out of S only if p and q lie on a *common* cycle of a solution H. So (C2)(S ∪ {p,q}) follows from (C2)(S) whenever some solution for S puts p and q on one cycle, and nothing guarantees this.
- (C1): which T are odd-sets of connected spanning subgraphs. For |T| = 2 this asks for a spanning u–v trail (Hamiltonian path, spanning lollipop/theta/dumbbell). Bicriticality only directly produces *disconnected* such H, namely Kempe cycles plus a trail, from colourings of G−u−v. (C1) is only sufficient. A proof might avoid it, but then it must handle the ε|T∩K|/2 term, which differs between the groups, for disconnected H.
- The character-sum formula (Prop 4) is alternating, and I found no positive rewriting.

## Useful lemmas (independently checkable)
- L1 (local structure): in Z2^2, three nonzero values summing to 0 are pairwise distinct. In Z4, f nowhere-zero ⇒ f(e) ∈ {2} ∪ {1,3}.
- L2 (joins): R ⊆ V is odd(y) for some y ⊆ H ⟺ |R∩K| is even for each component K of (V,H).
- L3 (Z4 component sum): for H ⊆ E and f_H = 1 on H, 2 off H, Σ_{v∈K} ∂f_H(v) ≡ 2|K| (mod 4) for every component K of (V,H), in a cubic graph.
- L4 (snark ⇒ 3-connected): shown above.
- Thm 1, Thm 5, Thm 6 as stated, with full proofs above.

## Computational evidence
- attempts/B_scratch/crit.py: Thm 1 criterion = brute-force admissible sets, for both groups, on K4, K3,3, the prism and 6 random cubic 8-vertex graphs (all True).
- attempts/B_scratch/crit_fast.py: on the Petersen graph, exactly 1 non-admissible boundary (b = 0) for each group. On 40 random cubic 10-vertex graphs, the colourable ones (all of them 2- or 3-edge-connected here) have 0 non-admissible boundaries; the bridged ones have 65536 for both groups.
- attempts/B_scratch/translate.py: on the bridged graph, Z4 and Z2^2 non-admissible β-sets per T are translates with equal counts but differ for 220 of 256 T (illustrates Cor 3(d)).
- Consistent with compute/results/*.jsonl (read only): bicritical snarks have Bad = {∅} and are almost-connected; non-bicritical ones contain non-colourable pairs as Bad 2-sets.

## Claims
PROVED: Thm 1 (criterion), Cor 2, Cor 3(a–c), Prop 4, Thm 5 (non-bicritical ⇒ fails both; the converse of 7.1), Thm 6 (2-point boundaries ⟺ G−u−v colourable), Thm 7 (reduction to (C1)+(C2); (C2) necessary; (C2) holds for |S| = 2 iff bicritical, and for |V∖S| ≤ 8 via the cited 9-point theorem).
OPEN: Problem 7.1 itself. Concretely: (C2) for 4 ≤ |S| ≤ n−10 in bicritical snarks, and (C1) (or a substitute handling bad T) in bicritical snarks. Also the general Z4/Z2^2 relation for T ∈ Bad∖{∅}.
