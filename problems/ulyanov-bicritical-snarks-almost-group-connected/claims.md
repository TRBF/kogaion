# Claims: Ulyanov's Problem 7.1 (bicritical snarks are almost-Z2^2- and almost-Z4-connected)

Source: N. Ulyanov, Problem 7.1 in A. Onderko (ed.), *Open problems of the 33rd Workshop on Cycles and Colourings*, arXiv:2511.02892v1.

> **Problem 7.1.** Every bicritical snark is almost-$\mathbb{Z}_2^2$-connected and almost-$\mathbb{Z}_4$-connected.

**Status of the problem after this work: OPEN.** Below, items 1–6 record what is established, with the evidence for each, and item 7 lists what remains open.

Status labels:
- **PROVED**: a complete proof is given in this document.
- **KNOWN**: in the literature; the citation is given and checked against the source text where stated.
- **COMPUTED**: established by computer; the scripts are listed, together with the external data the claim rests on.
- **CONJECTURED**: not proved.

Paths are relative to `problems/ulyanov-bicritical-snarks-almost-group-connected/`.

---

## 0. Notation, conventions, basic lemmas

**Graphs.**
- A *cubic graph* G = (V,E) is finite, 3-regular and loopless.
- Parallel edges are allowed only in the auxiliary graphs G+e and G+w (defined where they are used). Snarks are simple.
- n = |V| is even.
- *Colourable* means 3-edge-colourable. *Class 2* means cubic and not colourable.
- G−u−v is the graph obtained by deleting the vertices u and v.
- A *snark* (the source's definition) is a cubic, class-2, cyclically 4-edge-connected graph of girth ≥ 5.
- G is *bicritical* if G−u−v is colourable for all distinct u,v; *critical* if this holds for all adjacent u,v. These words are also used for class-2 cubic graphs in general.

**Groups and boundaries.**
- A ∈ {Z2^2, Z4}, with elements encoded as {0,1,2,3}.
  - Z4: the integers mod 4.
  - Z2^2: 1 = (1,0), 2 = (0,1), 3 = (1,1), with addition = XOR.
- In both groups, {0,2} is a subgroup, 2 = −2, and 1+2 = 3.
- Every a ∈ A is uniquely a = t + 2β with t, β ∈ {0,1}: for Z4 these are the binary digits; for Z2^2, t is the first coordinate and β the second.
- For b: V → A we write b = t + 2β with t, β ∈ Z2^V, and T(b) = T1(b) := {v : b(v) ∈ {1,3}}.
- Fix an orientation of G. For f: E → A, the boundary is ∂f(v) = Σ_{e leaving v} f(e) − Σ_{e entering v} f(e). For Z2^2 the orientation is irrelevant.
- b is *zero-sum* if Σ_v b(v) = 0. A zero-sum b is *admissible* if b = ∂f for some f: E → A∖{0}; such an f is a *realization* of b.
- G is *almost-A-connected* if every zero-sum b ≠ 0 is admissible. (Ulyanov's wording: all zero-sum boundaries are admissible except ∂f = 0. For a class-2 cubic graph b = 0 is never admissible, by L0.7/Tutte, so the two readings coincide for snarks.) [fidelity note added after V1]
- Admissibility does not depend on the orientation: negate f on reversed edges.

**Subgraph notation.**
- For H ⊆ E, odd(H) is the set of odd-degree vertices of (V,H).
- "Components of (V,H)" include isolated vertices.
- 𝓗_T := {H ⊆ E : odd(H) = T}.
- An even set T ⊆ V is *good* if some H ∈ 𝓗_T makes (V,H) connected. Bad(G) is the set of even T that are not good.

**Kempe notation (Z2^2 only).**
- K* := Z2^2∖{0} = {1,2,3}.
- For a realization f and d ∈ K*: H_d(f) := {e : f(e) ≠ d}, and comp_x(H) is the vertex set of the component of (V,H) containing x.
- T_d(b) := {v : b(v) ∉ {0,d}}, and D_d(b) := b^{-1}(d).

**L0.1 (automorphisms).** If σ ∈ Aut(A) and f realizes b, then σ∘f realizes σ∘b. Aut(Z2^2) = GL(2,2) acts on K* as the full symmetric group S3. Aut(Z4) = {±1}.

**L0.2 (vertex rule, Z2^2).** For p,q,r ∈ K*:
- p+q+r = 0 ⇔ p,q,r are pairwise distinct;
- p+q+r = c ≠ 0 ⇔ the multiset is {c,c,c} or {c,s,s} with s ≠ c.

Hence a nowhere-zero (nz) Z2^2-flow on a cubic graph is the same thing as a proper 3-edge-colouring with colour set K*.
*Proof.* Pairwise distinct values sum to 1+2+3 = 0. If two values are equal, say s = s, the sum is the third value, which is nonzero. ∎

**L0.3 (parity vectors).** For a nz Z2^2-valued f on a cubic graph G and a vertex v, let π_f(v) ∈ F_2^{K*} have c-coordinate equal to the number of edges at v with value c, mod 2.
- Σ_v π_f(v) = 0, because each edge contributes e_{f(e)} twice.
- By L0.2: ∂f(v) = 0 ⇔ π_f(v) = 𝟙 := (1,1,1), and ∂f(v) = c ≠ 0 ⇔ π_f(v) = e_c. ∎

**L0.4 (JLPT count; Jaeger–Linial–Payan–Tarsi 1992).** Let G be any loopless multigraph and b: V → A any map. Then

N_A(G,b) := #{f : E → A∖{0} with ∂f = b} = Σ_{F ⊆ E} (−1)^{|E∖F|} |A|^{|F| − n + c(F)} · [b(K) = 0 for every component K of (V,F)],

where c(F) is the number of components and b(K) = Σ_{v∈K} b(v). In particular, N_A(G,b) depends on b only through its *zero pattern* {K ⊆ V : b(K) = 0}, and on A only through |A|.

*Proof.*
- Write [∂f = b] = Π_v |A|^{−1} Σ_{χ_v ∈ Â} χ_v(∂f(v) − b(v)).
- For an edge e = (u→v), the factor coming from Π_v χ_v(∂f(v)) is χ_u(f(e)) χ_v(−f(e)).
- Summing over f(e) ∈ A∖{0} gives Σ_{a≠0} χ_u(a) \overline{χ_v(a)} = |A|·[χ_u = χ_v] − 1.
- Expanding Π_e(|A|[χ_u=χ_v] − 1) gives Σ_F (−1)^{|E∖F|} |A|^{|F|} [χ is constant on every component of (V,F)].
- For such χ, with value ψ_K on the component K, Σ Π_v \overline{χ_v(b(v))} = Π_K Σ_{ψ∈Â} \overline{ψ(b(K))} = Π_K |A|·[b(K) = 0].
- Collecting the powers of |A| gives the formula. ∎

**Corollary L0.5 (Tutte).**
- A loopless multigraph has a nz Z4-flow iff it has a nz Z2^2-flow: take b = 0.
- More generally, if b4: V → Z4 and b2: V → Z2^2 have the same zero pattern, then N_{Z4}(G,b4) = N_{Z2^2}(G,b2).
- In particular, if G is class 2, then b = 0 is non-admissible for both groups. For Z2^2 this is L0.2. For Z4, a nz Z4-flow would give a nz Z2^2-flow, hence a 3-edge-colouring.

**L0.6 (joins).** Let H ⊆ E and R ⊆ V. Some Y ⊆ H has odd(Y) = R ⇔ |R∩K| is even for every component K of (V,H).
*Proof.*
- (⇒) Every Y-edge lies inside a component K, and Σ_{v∈K} deg_Y(v) is even.
- (⇐) Work in a spanning forest of H, one tree at a time. Repeatedly delete a leaf ℓ with neighbour p. Put ℓp into Y iff ℓ ∈ R (currently), and in that case replace R by R △ {ℓ,p}.
- The parity of |R ∩ tree| is preserved by each step. When one vertex is left, R does not contain it. ∎

**L0.7 (Lemma K: Z2^2-flows to Z4-flows with parity control).** Let φ be a nz Z2^2-flow on a loopless multigraph with a fixed orientation, and let κ ∈ K*. Then there is a nz Z4-flow g with g(e) odd ⇔ φ(e) ≠ κ. Moreover −g is another such flow.
*Proof.*
- Choose linear λ, μ: Z2^2 → Z2 with ker λ = {0,κ} and μ(κ) = 1. Then (λ,μ) is bijective.
- λ∘φ and μ∘φ are Z2-flows. So D := supp(λ∘φ) = {e : φ(e) ≠ κ} and C := supp(μ∘φ) are even subgraphs, and D ∪ C = E because φ is nowhere zero.
- Decompose D and C into edge-disjoint cycles and traverse each cycle in one direction. This gives integer flows χ_D, χ_C with values in {0,±1} and supports D and C.
- Put g := χ_D + 2χ_C mod 4. It is a Z4-flow; it is odd on D; on C∖D it equals ±2 = 2. ∎

**Theorem L0.8 (exact criterion (★); both groups).** Let G be cubic and b zero-sum, with T = T(b). Put ε = 1 for Z4 and ε = 0 for Z2^2. Then b is admissible iff some H ∈ 𝓗_T satisfies, for every component K of (V,H),

  Σ_{v∈K} β(v) ≡ |K| − ε·|T∩K|/2 (mod 2).  (★)

(|T∩K| = |odd(H)∩K| is even by the handshake lemma.) Moreover, if H satisfies (★), b has a realization f with {e : f(e) odd} = H.

*Proof.*
1. Let f be nowhere zero and put H := {e : f(e) ∈ {1,3}}. Then f(e) = 2 off H, and f = f_H + 2·1_Y for a unique Y ⊆ H, where f_H := 1 on H and 2 off H. Conversely, every such f_H + 2·1_Y is nowhere zero. (On H, 1 + 2 = 3 in both groups.)
2. The parity map A → A/{0,2} ≅ Z2 is a homomorphism. Hence the t-part of ∂f_H(v) is deg_H(v) mod 2, and we can write ∂f_H = 1_{odd(H)} + 2c_H for some c_H ∈ Z2^V.
3. Since 2 = −2, ∂(2·1_Y) = 2·1_{odd(Y)}.
4. Therefore ∂f = b ⇔ odd(H) = T and odd(Y) = supp(β + c_H). (In both groups, 2x − 2y = 2(x+y) for x, y ∈ {0,1}.)
5. By L0.6, a suitable Y ⊆ H exists ⇔ Σ_{v∈K}(β + c_H)(v) ≡ 0 for every component K of (V,H).
6. It remains to compute Σ_K c_H.
   - **Z2^2:** the second coordinate of ∂f_H(v) is the number of non-H edges at v mod 2, i.e. 3 − deg_H(v) ≡ 1 + t(v). So Σ_K c_H ≡ |K| + |T∩K| ≡ |K|.
   - **Z4:** every H-edge has both ends in K and contributes +1 − 1 = 0 to Σ_{v∈K} ∂f_H(v). Each incidence of a non-H edge with a vertex of K contributes ±2 = 2, and there are Σ_K(3 − deg_H v) = 3|K| − 2|H[K]| such incidences. So Σ_K ∂f_H ≡ 2|K| (mod 4).
   - On the other hand, Σ_K ∂f_H = |T∩K| + 2Σ_K c_H (mod 4). Hence 2Σ_K c_H ≡ 2|K| − |T∩K| (mod 4), i.e. Σ_K c_H ≡ |K| − |T∩K|/2 (mod 2).
7. Substituting gives (★). ∎

**Corollary L0.9 (good T).** If T(b) is good, every zero-sum b with this T is admissible, in both groups.
*Proof.* Take a connected spanning H ∈ 𝓗_T, so K = V is the only component.
- Z2^2: (★) reads Σβ ≡ n ≡ 0, which is the second coordinate of Σb = 0.
- Z4: (★) reads Σβ ≡ |T|/2, which is the bit-1 part of Σb = |T| + 2Σβ ≡ 0 (mod 4). ∎

**Corollary L0.10 (T = ∅).** For β ∈ Z2^V, the boundary 2β (values in {0,2}) is Z4-admissible iff it is Z2^2-admissible: when T = ∅, (★) is the same for ε = 0 and ε = 1. (The flow counts are also equal, by L0.5: the zero patterns coincide.)

Provenance: L0.2/L0.3 from solver A; L0.4/L0.8–L0.10 from solver B (audited by the critic); L0.7 from solver C.

---

## Item 1. Computational theorem. Status: **COMPUTED** (with lemmas PROVED)

### 1.1 Lemmas used by the computation (all PROVED)
These are Lemmas 1–4 of `compute/report.md`, restated and proved here.
- **Lemma 1** (= L0.8, in the form used by `level2.py`). b is admissible ⇔ some H with odd(H) = T(b) has β + c_H even on every component of (V,H).
- **Lemma 2** (= L0.9). If T(b) is good, b is admissible. So every non-admissible zero-sum b has T(b) ∈ Bad(G).
- **Lemma 3** (projections). Let b be a non-admissible zero-sum Z2^2-boundary. Then T_d(b) ∈ Bad(G) for each d ∈ K*.
  *Proof.* Pick σ ∈ Aut(Z2^2) with σ(d) = 2. Then T(σ∘b) = {v : σ(b(v)) ∉ {0,2}} = T_d(b). If T_d(b) were good, σ∘b would be admissible by L0.9, and then so would b, by L0.1. ∎
- **Lemma 4** (= L0.4). N(b) depends only on |A| and on the zero pattern of b.

**Corollary 1.5.** If G is class 2 and Bad(G) = {∅}, then G is almost-Z2^2-connected and almost-Z4-connected.
*Proof.* Let b ≠ 0 be zero-sum.
- If T(b) ≠ ∅, then T(b) is good, and L0.9 applies in both groups.
- If T(b) = ∅, then b = 2β with β ≠ 0, and |supp β| is even (zero-sum).
  - Z2^2: b(v) = (0,β(v)). Let σ swap (1,0) and (0,1). Then σ∘b = (β,0) has T(σ∘b) = supp β, which is nonempty and even, hence good. So σ∘b is admissible by L0.9, and so is b by L0.1.
  - Z4: by L0.10, 2β is Z4-admissible iff the Z2^2 boundary 2β is admissible, which was just shown.
- b = 0 is non-admissible by L0.5. ∎

(Since a Hamiltonian cubic graph is colourable, ∅ ∈ Bad(G) for every class-2 G. So Bad(G) = {∅} is the smallest possible value.)

### 1.2 The theorem
**Theorem 1 (COMPUTED).**
(a) Each graph G in the following list is a snark (cubic, girth ≥ 5, cyclically 4-edge-connected, not colourable), is bicritical, and satisfies Bad(G) = {∅}. Hence, by Corollary 1.5, it is almost-Z2^2-connected and almost-Z4-connected. The list:
- all bicritical snarks on n ≤ 28 vertices: 1, 2, 1, 2, 0, 111, 33 graphs for n = 10, 18, 20, 22, 24, 26, 28, out of 1, 2, 6, 20, 38, 280, 2900 snarks;
- all 115 graphs of the House of Graphs (HoG) list `4_vertex_critical_snarks.30`;
- all 13 graphs of `4_vertex_critical_snarks.32`;
- 7 graphs drawn at random from the 40,328 graphs of `4_vertex_critical_snarks.34`.

(b) Each of the 5 + 18 + 38 + 169 + 2867 non-bicritical snarks with n = 20, 22, 24, 26, 28 has a pair u ≠ v with G−u−v not colourable. Hence, by Theorem 2.1 below, it is neither almost-Z2^2- nor almost-Z4-connected.

Consequently, Problem 7.1 holds for every bicritical snark on at most 28 vertices (complete lists), and for every graph on the HoG bicritical lists for n = 30, 32, which agree with the published critical-snark table of arXiv:2112.04335 (§1.4). Snark lists for n = 24–28 are HoG's (own generation matched for n ≤ 22). No counterexample was found.

### 1.3 Algorithm (`compute/`)
For each graph (`pipeline.py`; `sample_large.py` for n = 34):
1. **Properties** (`props.py`, own code; HoG metadata is not used):
   - cubic: checked directly;
   - girth: networkx;
   - cyclic 4-edge-connectivity: every edge cut of size ≤ 3 is enumerated, and the check is whether two resulting components contain a cycle (#edges ≥ #vertices);
   - colourability: SAT, CaDiCaL via pysat, first edge's colour fixed;
   - bicriticality: SAT on G−u−v for all C(n,2) pairs.
2. **Bad(G), exactly** (`level1_mitm.py`, meet-in-the-middle transfer automaton):
   - Fix a vertex order and split it into halves L, R. Let C be the set of L–R edges.
   - For each half, a nondeterministic automaton over the vertices of that half (letter = "v ∈ T") produces, for every parity pattern p on the half, the set of states (s, P):
     - s ⊆ C is the set of selected cut edges;
     - P is the partition of s induced by the components of H restricted to the half;
     - the constraints are that every vertex has H-degree ≥ 1 and that no component of H restricted to the half avoids s.
   - A pattern (p,q) is good ⇔ some left state and some right state have the same nonempty s and partitions whose join is a single block. This is exactly the existence of a connected spanning H with odd(H) = p ∪ q.
   - The good pairs are computed as a Boolean matrix product. Bad(G) is the set of even (p,q) that are not good.
3. **Level 2** (`level2.py`, a redundant check once Bad = {∅}): for each T ∈ Bad (here only T = ∅) it computes the exact set of non-admissible b with T(b) = T.
   - Sample H ∈ 𝓗_T. Each sampled H with two components gives a GF(2)-affine constraint, by Lemma 1, that every uncovered β must satisfy.
   - Gaussian elimination; enumerate the remaining affine subspace (dimension ≤ 20); discard β covered by sampled H with ≥ 3 components.
   - Decide every survivor by SAT (`satcheck.py`, an independent one-hot CNF of "nz f with ∂f = b").
   - Every "admissible" verdict comes with a witness; every "non-admissible" verdict is SAT-UNSAT.
   - Output for every bicritical graph: only b = 0, in both groups.

For non-bicritical graphs at n ≤ 24 the full non-admissible sets were computed, over all T ∈ Bad. At n = 26, 28, one 2-point boundary per group was shown to be non-admissible by SAT.

### 1.4 What rests on external data
- **n ≤ 22:** completeness is independent of HoG. Own generation (`geng -c -d3 -D3 -tf n` plus `filter_snarks.py`, in `gen/`) gives 1, 0, 0, 0, 2, 6, 20 snarks for n = 10, 12, 14, 16, 18, 20, 22. Their canonical forms equal those in HoG's lists (`compare_gen_hog.sh`, `logs/compare_gen_hog.txt`). Odd n is impossible.
- **n = 24, 26, 28:** completeness of HoG's snark lists (`data_hog/Generated_graphs.{24,26,28}.05.sn.cyc4.g6`; Brinkmann–Goedgebeur–Hägglund–Markström 2013) is **taken on trust**. Every listed graph was re-checked to be a snark, and bicriticality was recomputed by our own code. Our bicritical subsets coincide with HoG's `4_vertex_critical_snarks` lists for n ≤ 28. (Bicritical ⇔ 4-vertex-critical for snarks: Máčajová–Škoviera, arXiv:1709.08111, Thm 6, read in the source.)
- **n = 30, 32:** completeness of the HoG lists (115 and 13 graphs) is **HoG's claim, not re-derived**. Membership (snark, bicritical) was re-checked for every listed graph (`results/summary.json`: snark_ok = bicritical = 115 resp. 13). Note: the counts 115 (n = 30), 13 (n = 32) and 40,328 (n = 34) are non-monotone. This is not an inconsistency we can resolve from here. RESOLVED in the 6.2 re-check (lit_check.md): the table of critical snarks in "Morphology of small snarks" (arXiv:2112.04335) gives 111, 33, 115, 29, 40,330, 14,548 critical snarks for n = 26..36, of which 0, 0, 0, 16, 2, 828 are strictly critical (846 total); subtracting gives exactly the HoG bicritical counts 111, 33, 115, 13, 40,328, 13,720. The non-monotone pattern is real.
- **n = 34:** a sample of 7 graphs only. n ≥ 36: not done.

### 1.5 Cross-checks (independent code paths)
- Petersen (`validate_small.py`): a full, reduction-free transfer automaton (`automaton.py`) and brute force over all 3^15 f give the same non-admissible set {0} for both groups.
- n ≤ 22:
  - Bad(G) from an exact DFA (`stage1.py`) equals the level-1 output;
  - for every T ∈ Bad, the level-2 output equals a restricted transfer automaton;
  - random b: SAT agrees with the pipeline.
  - Logs: `logs/validate_20.log`, `logs/validate_22.log`.
- n = 24, 26: a second Bad(G) method (spanning-tree covering plus a per-T NFA, `level1.py`, `xval_level1.py`) agrees with the meet-in-the-middle method (`logs/xval_level1_*.log`). Version-1 and version-2 pipelines give identical counts (`compare_v1_v2.py`).
- Pure SAT on all 278 graphs of part (a) with n ≤ 32 (`crosscheck_sat.py`, `crosscheck/`, `logs/crosscheck*.log`):
  - every 2-point boundary is admissible;
  - random 3-point boundaries are admissible;
  - b = 0 is non-admissible;
  - in total 707,498 nonzero b were admissible with verified witnesses.
- Non-bicritical n = 20–24: one non-admissible b per graph and group has a DRAT proof verified by drat-trim. That is 122/122 certificates (`make_certs.py`, `certificates/index.jsonl`; regenerate the large .drat files with the script).
- (C1)/(C2) sampled check with separate code (`c1c2.py`, `logs/c1c2_summary.txt`): 1,041,189 sets on the 278 bicritical graphs, with 0 failures.

Provenance: computer subagent (round 1, C2 test, round 2); the lemmas are proved above.

---

## Item 2. Two-point lemma and the converse of 7.1. Status: **PROVED**; **KNOWN in substance** (Máčajová–Škoviera)

**Theorem 2.1.** Let G be a simple class-2 cubic graph and u ≠ v. The nonzero zero-sum boundaries supported in {u,v} are:
- c(1_u + 1_v) with c ∈ K*, for Z2^2;
- a·1_u − a·1_v with a ∈ {1,2,3}, for Z4.

The following are equivalent:
(i) G−u−v is colourable;
(ii) all of these boundaries are admissible, for both groups;
(iii) at least one of them is admissible, in at least one of the two groups.

*Proof.*

(iii)⇒(i), Z2^2.
- Let f realize c(1_u+1_v). Every w ∉ {u,v} has ∂f(w) = 0, so its three values are distinct (L0.2).
- Restricting f to E(G−u−v) therefore gives a proper colouring.

(iii)⇒(i), Z4.
- Let f realize a·1_u − a·1_v. Add a new edge e from v to u with f(e) = a. This gives a nz Z4-flow on the multigraph G+e (at u: a − a = 0; at v: −a + a = 0).
- By L0.5, G+e has a nz Z2^2-flow h. Its restriction to G realizes h(e)(1_u+1_v), and the Z2^2 case applies.

(i)⇒(ii), Z2^2.
- Let φ be a colouring of G−u−v with colour set K*. Every w ∉ {u,v} has as many edges to {u,v} as missing colours; colour those edges with the missing colours, bijectively.
- Now every w ∉ {u,v} is rainbow, so ∂f(w) = 0. Since Σ_V ∂f = 0 in Z2^2, we get ∂f(u) = ∂f(v).
- If u ≁ v: ∂f(u) = 0 would make f a nz flow, i.e. a colouring of G (L0.2), which is impossible. So ∂f = p(1_u+1_v) with p ≠ 0. Then σ∘f with σ(p) = c gives every c (L0.1).
- If u ~ v: let a1, a2 be the values on the other edges at u, and r1, r2 those at v. They do not depend on the value t on uv. Then ∂f(u) = ∂f(v) gives a1 + a2 = r1 + r2 =: s'.
  - If s' ≠ 0, the choice t = s' gives ∂f = 0, which is impossible.
  - So a1 = a2 and r1 = r2, and t = c gives ∂f = c(1_u+1_v) for every c.

(i)⇒(ii), Z4.
- Take a Z2^2 realization of c(1_u+1_v) and extend it by φ(e) = c on the new edge e (v→u). This is a nz Z2^2-flow φ on G+e.
- Apply L0.7 to φ:
  - with κ = c, giving g(e) = 2;
  - with κ ≠ c, giving g(e) ∈ {1,3}; negating if necessary gives g(e) = a for either odd a.
- Restricting g to G gives ∂(u) = g(e) and ∂(v) = −g(e), since e enters u and leaves v.

(ii)⇒(iii) is trivial. ∎

**Corollary 2.2 (converse of Problem 7.1).** A class-2 cubic graph that is almost-Z2^2-connected or almost-Z4-connected is bicritical. In particular, no non-bicritical snark is almost-A-connected for either group. This explains all of Ulyanov's "opposite direction" observations and Theorem 1(b).

**Remark 2.3 (KNOWN).** By Máčajová–Škoviera, arXiv:1709.08111, Corollary 3 (read in the arXiv source, via Nedela–Škoviera), every critical snark in their broad sense (connected class-2 cubic) is cyclically 4-edge-connected with girth ≥ 5. A bicritical class-2 cubic graph is connected: if it had two components, some component would be class 2, and deleting two vertices of another component would leave that class-2 component intact, so G−u−v would not be colourable. It is also critical. Hence, *for class-2 cubic graphs, bicritical ⇒ snark in the source's sense.* So Problem 7.1 is equivalent to:

> every class-2 cubic graph whose 2-point boundaries are all admissible is almost-Z2^2- and almost-Z4-connected.

**Novelty (precise).** Máčajová–Škoviera, Theorem 4 (checked in the arXiv source) states, for a snark G (connected, cubic, class 2) and distinct u, v:

> (i) G−{u,v} is 3-edge-colourable ⇔ (ii) G−{u,v} has a nz 4-flow ⇔ (iii) G/{u,v} has a nz 4-flow.

A nz A-flow on G/{u,v} (u and v identified; uv becomes a loop with a free value) is exactly a nz f on G with ∂f(w) = 0 for w ∉ {u,v}, hence ∂f(u) = −∂f(v). This value is nonzero because G is class 2. So MS Thm 4 is equivalent to "(i) ⇔ *some* nonzero 2-point boundary on {u,v} is admissible". Corollary 2.2 follows from it immediately. What Theorem 2.1 adds:
- the boundary formulation;
- value-independence: *all* three values in each group. For Z2^2 this is trivial (S3). For Z4, a = 2 versus a odd needs L0.7;
- no connectivity hypothesis.
These additions are routine.

Provenance: solvers A (Thm A), B (Thms 5, 6), C (Thm 1, Cor 2); critic §2 for the MS identification.

---

## Item 3. Small supports in bicritical snarks. Status: **PROVED** (3.1–3.6), with a conditional (3.7)

**Theorem 3.1 (3-supports: value- and group-independence).** Let G be cubic, x, y, z distinct, and let G+w be G with a new vertex w joined to x, y, z. The following are equivalent:
(i) some Z2^2-boundary with support exactly {x,y,z} is admissible;
(ii) all six such boundaries are admissible;
(iii) G+w has a nz Z2^2-flow (equivalently, by L0.5, a nz Z4-flow);
(iv) some Z4-boundary with support exactly {x,y,z} is admissible;
(v) all six such Z4-boundaries (arrangements of {1,1,2} and {3,3,2}) are admissible.

*Proof.*
- **Shape of 3-supports.** In Z2^2, a zero-sum b on 3 points has 3 distinct values. In Z4, the zero-sum triples of nonzero elements are exactly the arrangements of {1,1,2} and {3,3,2} (1+3 and 2+2 would force the third value to be 0).
- (i)⇔(ii): S3 acts regularly on the injective maps {x,y,z} → K* (L0.1).
- (i)⇒(iii) and (iv)⇒(iii): orient the w-edges out of w and set f(wv) := b(v). Then the boundary becomes 0 at x, y, z, and Σb = 0 at w. For (iv), finish with L0.5.
- (iii)⇒(i): restrict to G. The three w-edges carry distinct values (L0.2 at w), and the boundary at v ∈ {x,y,z} is the value on wv.
- (iii)⇒(v): to put the value 2 at t ∈ {x,y,z}, apply L0.7 with κ = φ(wt). Then g(wt) = 2 and g(ws), g(ws') are odd. Conservation at w gives g(ws) + g(ws') = 2, so they are equal: both 1 or both 3.
  - With wv oriented w→v, ∂_G g(v) = g(wv).
  - Negation gives the other odd value. All three choices of t give the six boundaries.
- (v)⇒(iv) is trivial. ∎

**Theorem 3.2 (Kempe criterion).** Let G be cubic, f0 a realization of c(1_x+1_y) (Z2^2), and d ∈ K*∖{c}.
(a) The odd-degree vertices of H_d(f0) are exactly x and y, so y ∈ comp_x(H_d(f0)).
(b) If z ∈ comp_x(H_d(f0)) for some such f0 and d, then every Z2^2- and Z4-boundary supported exactly on {x,y,z} is admissible.

*Proof.*
- (a) This is the case b = c(1_x+1_y) of Lemma E1 (Item 5); E1's proof uses only L0.2.
- (b) Let P be an x–z path in H_d(f0). Then f0 + d·1_P is nowhere zero, because f0 ≠ d on P. Its boundary has values c+d, c, d at x, y, z: three distinct nonzero values. Apply Theorem 3.1. ∎

**Theorem 3.3 (KC at distance ≤ 2).** Let G be simple cubic and f a realization of c(1_x+1_y). Then for every z ∉ {x,y} with d(z,{x,y}) ≤ 2 there are a realization f' (equal to f, or to f with one Kempe switch) and d ≠ c with z ∈ comp_x(H_d(f')).

*Proof.* By (a) of Theorem 3.2 the roles of x and y are symmetric, so assume d(z,x) ≤ 2.
- **z ~ x.** Take d ∉ {c, f(xz)}. Then xz ∈ H_d(f).
- **d(z,x) = 2,** with common neighbour w. If w = y, then z ~ y and the previous case applies. Otherwise w is rainbow. Let a = f(xw), b = f(wz), t = f(ww3), where w3 is the third neighbour of w; {a,b,t} = K*.
  - If t ≠ c: then c ∈ {a,b}. Take d = t. The path x–w–z lies in H_d(f).
  - If t = c: let W be the component of H_a(f) containing w. Its edges have colours b and c, and it contains wz and ww3.
    - If W meets {x,y}, then W = comp_x(H_a(f)) by (a). So z ∈ comp_x(H_a(f)), and a ≠ c.
    - Otherwise every vertex of W is rainbow with H_a-degree 2. So W is a b/c-alternating cycle avoiding x and y.
    - Swap b ↔ c on W. Vertices stay rainbow and no edge at x or y changes, so the boundary is unchanged. xw ∉ W, because f(xw) = a.
    - Now x–w–z has colours a, c, both ≠ b. Take d = b ≠ c. ∎

**Corollary 3.4.** Let G be class-2 cubic with G−x−y colourable. Then every Z2^2- and Z4-boundary supported exactly on {x,y,z} with d(z,{x,y}) ≤ 2 is admissible: Theorem 2.1 gives f, then apply Theorems 3.3 and 3.2(b).

*In a bicritical snark*, every nonzero zero-sum boundary (either group) on a 3-set S with two vertices at distance ≤ 2 is admissible. This covers in particular every 3-set inducing an edge.

**Theorem 3.5 (connected supports of size ≤ 4, Z2^2).** Let G be class-2 cubic, b a nonzero zero-sum Z2^2-boundary with S = supp b, |S| ≤ 4 and G[S] connected, and suppose G−x−y is colourable for every edge xy of G[S]. (This holds for every critical snark.) Then b is admissible.

*Proof.*
- |S| = 1 is impossible, and |S| = 2 is Theorem 2.1. Let |S| ∈ {3,4}.
- Let Tr be a spanning tree of G[S], y a leaf of Tr, and x its neighbour.
- Colour G−x−y and extend it as in the proof of Theorem 2.1 (u ~ v case), fixing the extension. This gives f0 in which every w ∉ {x,y} is rainbow, the two non-xy edges at x share a colour, and so do those at y.
- For σ ∈ S3, let f_σ := σ∘f0 off xy and f_σ(xy) := 1. Then ∂f_σ = 1·(1_x+1_y).
- Let D := b + 1·(1_x+1_y). It is zero-sum with supp D ⊆ S.
- **Tree lemma.** Define g on Tr by g(e) := Σ of D over either side of Tr−e (the two sums agree because ΣD = 0), and g := 0 off Tr. Then ∂g = D. Indeed, for v ∈ Tr, the components of Tr−v are the far sides of the Tr-edges at v, so ∂g(v) = Σ_{w≠v} D(w) = D(v) in characteristic 2.
- **Edge xy.** g(xy) = D(y) = b(y) + 1, so f_σ(xy) + g(xy) = b(y) ≠ 0.
- **Other tree edges e ∈ Tr∖{xy}.** x and y lie on the same side of Tr−e, so g(e) = Σ_{far side} b does not depend on σ.
  - If g(e) ≠ 0, the requirement σ(f0(e)) ≠ g(e) excludes exactly 2 of the 6 permutations σ.
  - There are at most |S| − 2 ≤ 2 such edges, so some σ survives.
- Then f := f_σ + g is nowhere zero and ∂f = 1·(1_x+1_y) + D = b. ∎

**Lemma 3.6 (two pairs, one an edge).** Let G be class-2 cubic, b = p(1_x+1_y) + q(1_u+1_v) with p ≠ q in K*, x, y, u, v distinct, uv ∈ E, and G−x−y colourable. Then b is Z2^2-admissible.

*Proof.*
- Theorem 2.1 gives f realizing r(1_x+1_y) for some r.
- Choose σ with σ(r) = p and σ(f(uv)) ≠ q:
  - if f(uv) = r, any σ with σ(r) = p works, since σ(f(uv)) = p ≠ q;
  - otherwise, send f(uv) to the element of K*∖{p} other than q.
- Then σ∘f + q·1_{uv} is nowhere zero and realizes b. ∎

**Z4 consequences.**
- By Theorem 3.1, Corollary 3.4 covers Z4 as well.
- For Theorem 3.5: if |S| ≤ 3, Z4 is covered by Theorem 3.1. If |S| = 4, Corollary 4.4 below gives the Z4 boundaries supported in S with |T(b)| ≤ 2.
  - Every nonempty proper subset of S of size 2 or 3 is covered in a bicritical snark. A 3-subset either induces an edge, or its three vertices are all adjacent to the fourth vertex of S (G[S] is connected), hence pairwise at distance 2.
  - The Z4 boundaries with S = supp b, |S| = 4 and all four values odd remain **open**.

**Conditional 3.7.** If KC(x,y;z) holds, i.e. "some realization of some c(1_x+1_y) and some d ≠ c have z ∈ comp_x(H_d)", for all x, y, z in bicritical snarks, then all 3-support boundaries in bicritical snarks are admissible, in both groups (Theorem 3.2). KC itself is CONJECTURED (Item 7) and false outside bicritical snarks (Item 6).

Provenance:
- 3.1, 3.2: solver C, Lemmas 4 and 5;
- 3.3: solver D, Theorem D2 (literal check `attempts/D_scratch/verify_dist2.py`);
- 3.5, 3.6: solver A, Theorem B and Lemma P (checks in `attempts/A_scratch/verify_lemmas.py`, `verify_adj.py`);
- distance-2 support of Corollary 3.4: also solver A, Theorem D.

---

## Item 4. Transfer between Z4 and Z2^2. Status: **PROVED**

**4.1 Criterion.** This is L0.8 (solver B, Theorem 1). With Z := V∖supp β, Σ_K β = |K| − |K∩Z|, so (★) becomes

  |K∩Z| ≡ ε|K∩T|/2 (mod 2) on every block K of p(H),  (★★)

where p(H) is the partition of V into the components of (V,H).

Zero-sum conditions:
- Z4: |T| even and |Z| ≡ |T|/2;
- Z2^2: |T| even and |Z| even.

Let 𝓟_T = {p(H) : H ∈ 𝓗_T}, and let 𝓜_T be its set of maximal elements under coarsening.

**Lemma 4.2 (coarsening).** If p ∈ 𝓟_T satisfies (★★) and q ∈ 𝓟_T is coarser, then q satisfies (★★). Hence b is admissible ⇔ some p ∈ 𝓜_T satisfies (★★).
*Proof.* Every block of q is a disjoint union of blocks K_i of p, each with |K_i∩T| even. So Σ ε|K_i∩T|/2 = ε|K'∩T|/2 exactly, and the congruences add up. Every p ∈ 𝓟_T lies below some element of 𝓜_T ⊆ 𝓟_T. ∎

**Theorem 4.3 (agreement for |T| ≤ 2; any loopless graph).** Let b4 = 1_T + 2β be a Z4-boundary with |T| ≤ 2. Put R := ∅ if T = ∅, and R := {u} for a fixed u ∈ T if |T| = 2. Let b2 := 1_T + 2(β + 1_R) (in Z2^2: first coordinate 1_T, second coordinate β + 1_R). Then:
- b4 is zero-sum ⇔ b2 is zero-sum;
- b4 = 0 ⇔ b2 = 0;
- N_{Z4}(G,b4) = N_{Z2^2}(G,b2); in particular b4 is Z4-admissible ⇔ b2 is Z2^2-admissible;
- supp b2 ⊆ supp b4.

*Proof.* We show that b4 and b2 have the same zero pattern; then L0.4 applies. Let K ⊆ V.
- If |K∩T| is odd, b4(K) is odd and b2(K) has first coordinate 1, so neither is 0.
- If |K∩T| is even, then K∩T ∈ {∅, T}.
  - b4(K) = 0 ⇔ Σ_K β ≡ |K∩T|/2 = [K ⊇ T].
  - b2(K) = 0 ⇔ Σ_K β + [u ∈ K] ≡ 0, and [u ∈ K] = [K ⊇ T].
- (If T = ∅, then R = ∅ and b2 = b4 = 2β, so the zero patterns trivially coincide; the identity |K∩T|/2 = [K ⊇ T] above is used only for |T| = 2.) [fix after V3]
- Taking K = V gives the zero-sum equivalence. Since R ⊆ T ⊆ supp b4, supp b2 ⊆ supp b4. If b4 ≠ 0, then T ≠ ∅ or β ≠ 0, so b2 ≠ 0. ∎

(An alternative proof via (★★) is the "shift lemma" below with R as a shift set.)

**Corollary 4.4.** Let S ⊆ V. If every nonzero zero-sum Z2^2-boundary supported in S is admissible, then so is every nonzero zero-sum Z4-boundary b supported in S with |T(b)| ≤ 2. If |S| ≤ 3, then |T(b)| ≤ 2 automatically. In particular, an almost-Z2^2-connected graph has every nonzero Z4-boundary with |T(b)| ≤ 2 admissible.

**Lemma 4.5 (shift lemma).** Let G be connected and cubic, and T even. A *shift set* for T is an R ⊆ V with |K∩R| ≡ |K∩T|/2 (mod 2) for every block K of every p ∈ 𝓜_T. If R is a shift set, then for every β:
- 1_T + 2β is Z4-zero-sum/admissible ⇔ 1_T + 2(β + 1_R) is Z2^2-zero-sum/admissible;
- β ↦ β + 1_R is a bijection.

*Proof.*
- 𝓗_T ≠ ∅ because G is connected. Summing the defining congruence over the blocks of one p ∈ 𝓜_T gives |R| ≡ |T|/2, which gives the zero-sum equivalence.
- The Z2^2 boundary has Z' = Z △ R. On every block K of every p ∈ 𝓜_T, |K∩Z'| ≡ |K∩Z| + |K∩T|/2.
- So (★★) for Z4 with Z holds on p ⇔ (★★) for Z2^2 with Z' holds on p. Conclude with Lemma 4.2. ∎

Shift sets exist:
- for |T| = 2 (R = one vertex of T), since blocks meet T in ∅ or T;
- for T = ∅ (R = ∅);
- when every p ∈ 𝓜_T has a block containing T (any R ⊆ T with |R| ≡ |T|/2).

**Theorem 4.6.** Let G be connected and cubic. If every T ∈ Bad(G)∖{∅} has a shift set, then the numbers of non-admissible zero-sum boundaries in Z4 and in Z2^2 are equal, and G is almost-Z4-connected ⇔ almost-Z2^2-connected.
*Proof.*
- Partition the zero-sum boundaries of each group by T (for Z2^2, T = support of the first coordinate).
- For good T, both classes are fully admissible (L0.9).
- For T ∈ Bad with a shift set (including T = ∅ with R = ∅), Lemma 4.5 gives a bijection that preserves admissibility and maps 0 to 0. ∎

**Remarks.**
- Per-graph counts of non-admissible boundaries *do* differ between the groups in some non-bicritical snarks (COMPUTED, `compute/results/snarks_22.jsonl`): `U?`W@e?GKCGA?_?@G???O??g?@W?E??@cg??CG?G` (n = 22) has 1360 (Z2^2) vs 976 (Z4). So no boundary-level bijection exists in general.
- Per-T covering data alone cannot imply "Z2^2-covered ⇒ Z4-covered": three-pairing example, solver F, Step 4.

Provenance: solver B (Thm 1, Cor 3, Prop 4); solver F (Lemmas 1.1, 2.1, 2.2, Theorems 2.3, 2.4). The counting proof of 4.3 is a rewrite of F's remark.

---

## Item 5. Reductions. Status: **PROVED** (the implications); the hypotheses are **CONJECTURED**

**(C1)** Bad(G) = {∅}: every nonempty even T ⊆ V is odd(H) for some connected spanning H ⊆ E.

**(C2)** For every nonempty even S ⊆ V there is a family of vertex-disjoint cycles covering V∖S such that each cycle contains an even number of vertices of V∖S.

**Theorem 5.1.** For class-2 cubic G: (C1) ⇒ almost-Z2^2-connected and almost-Z4-connected. This is Corollary 1.5. Hence (C1) for bicritical snarks would prove Problem 7.1.

**Proposition 5.2 ((C2) is redundant).** For cubic G and nonempty even S: (C2)(S) ⇔ the boundary 2·1_S is admissible (in either group, by L0.10). Consequently, for class-2 cubic G:
- almost-connected ⇒ (C2);
- (C1) ⇒ (C2);
- (C2) for |S| = 2 ⇔ bicritical (Theorem 2.1).

*Proof.*
- Apply (★) with T = ∅ and β = 1_S. H is an even subgraph of a cubic graph, so its components are cycles and isolated vertices.
- The condition on a component K is |K∖S| even. For an isolated vertex this means the vertex is in S. For a cycle C it means |C∖S| is even.
- This is exactly (C2)(S). The rest follows from Theorem 5.1 and Theorem 2.1. ∎

**Theorem 5.3 (the Z2^2 half from (ND)).**
(ND): for every d ∈ K*, every nonzero zero-sum b° with values in {0} ∪ (K*∖{d}), and every x ∈ supp b°, some realization f° of b° has V∖supp b° ⊆ comp_x(H_d(f°)).
If a class-2 cubic G satisfies (ND), then G is almost-Z2^2-connected. Moreover (C1) ⇒ (ND).

Lemmas (any cubic G; f a realization of b; d ∈ K*):
- **E1 (degrees).** The odd-degree vertices of H_d(f) are exactly T_d(b).
  *Proof.* By L0.2, the H_d-degree at v (the number of edges with value ≠ d) is:
  - 2 if b(v) = 0;
  - 0 or 2 if b(v) = d (patterns {d,d,d}, {d,s,s});
  - 3, 1 or 3 if b(v) = e ∉ {0,d} (patterns {e,e,e}, {e,d,d}, {e,s,s} with s = e+d). ∎
- **E2 (same-colour moves).** If J ⊆ H_d(f), then f + d·1_J is nowhere zero, realizes b + d·1_{odd(J)}, and has the same H_d. (On J, f ∉ {0,d}, so f + d ∉ {0,d}.)
- **E3.** The case |D| = 1 of E4. It is not needed separately.
- **E4 (d-reduction).** Let b ≠ 0 be zero-sum, x ∈ T_d(b), and D = D_d(b). Define b° := b on T_d(b)∖{x}, b°(x) := b(x) + |D|·d, and b° := 0 elsewhere. Then:
  - b° is zero-sum, its values lie in {0} ∪ (K*∖{d}), and supp b° = T_d(b);
  - if a realization f° of b° has D ⊆ comp_x(H_d(f°)), then b has a realization f with H_d(f) = H_d(f°).
  *Proof.*
  - Σb° = Σb − |D|d + |D|d = 0.
  - b(x) ∉ {0,d} implies b(x) + |D|d ∉ {0,d}.
  - Let U := D ∪ ({x} if |D| is odd). Then |U| is even and U ⊆ C := comp_x(H_d(f°)). L0.6 in a spanning tree of C gives J ⊆ H_d(f°) with odd(J) = U.
  - By E2, f := f° + d·1_J realizes b° + d·1_U. At x this is b(x) + (|D| + [|D| odd])d = b(x); on D it is d; elsewhere it is unchanged. ∎
- **E5 (choice; not needed for 5.3).** A non-constant nonzero zero-sum b with |supp b| ≥ 4 has x, w with b(x) ≠ b(w) such that b + b(w)(1_x+1_w) is non-constant with support one smaller.
  *Proof.*
  - The multiplicities m1, m2, m3 of the values 1, 2, 3 all have the same parity, because Σb = (m1+m3, m2+m3) = 0.
  - Two values: both multiplicities are even and ≥ 2. Take x and w of different values.
  - Three values: some class has size ≥ 2. Take x in it and w in another class.
  - In both cases x receives the third value, and at least two distinct values remain. ∎

*Proof of 5.3.*
- Let b ≠ 0 be zero-sum. Pick x with b(x) ≠ 0 and d ∉ {0, b(x)}, so x ∈ T_d(b). Form b° by E4; it is nonzero, with b°(x) ≠ 0.
- (ND) gives f° covering V∖supp b° = V∖T_d(b) ⊇ D_d(b). E4 then gives a realization of b.
- b = 0 is excluded by L0.5.
- (C1) ⇒ (ND): take σ with σ(d) = 2. Then T(σ∘b°) = T_d(b°) = supp b° is nonempty and good. By L0.8 there is a realization f of σ∘b° with {e : f(e) odd} = {e : f(e) ≠ 2} connected and spanning. Then σ^{-1}∘f realizes b° with H_d spanning and connected. ∎

Provenance: solver B (Theorem 7) and the critic (redundancy of (C2)); solver E (E1–E6). The proof of (C1) ⇒ (ND) is from E's remark, written out here.

---

## Item 6. Negative results with certificates. Status: **COMPUTED** (re-verified independently for this document)

All certificates below were re-checked by a fresh script that does not import any lab module: `attempts/claims_scratch/verify_certificates.py`, output `verify_certificates.out`, runtime 3 s. It uses networkx graph6 decoding (vertices 0..n−1 in graph6 order), SAT enumeration of all realizations with blocking clauses (glucose4), and two SAT solvers for non-admissibility plus the G+w flow formulation (Theorem 3.1(iii)).

**KC** (general form): for every class-2 cubic G, all x ≠ y with G−x−y colourable, and all z ∉ {x,y}, there are a realization f0 of some c(1_x+1_y) and some d ∈ K*∖{c} with z ∈ comp_x(H_d(f0)).

**6.1 KC is false for class-2 cubic graphs in general.**

Certificate A:
- Graph `S????A?O@_D?BAD@BOF??OW?Ao?M?CA_?` (n = 20): cubic, girth 5, 3-edge-connected, class 2, *not* cyclically 4-edge-connected.
- x = 2, y = 15 (adjacent). G−2−15 is colourable.
- Over all 648 realizations of c(1_2+1_15), c ∈ K*, and both d ≠ c, the union of comp_x(H_d) is V∖{6,18}. So KC(2,15;6) and KC(2,15;18) fail.
- d(6,{2,15}) = d(18,{2,15}) = 4, consistent with Theorem 3.3.

Certificate B (a snark):
- Graph `[?_W@e?GG?G?_A??g?GCP?_O?KGG???G???A???Y??@???W?C?C???Bd????`??@` (n = 28): cubic, girth 5, cyclically 4-edge-connected, class 2, **not bicritical** (e.g. G−0−1 is not colourable).
- x = 0, y = 2. G−0−2 is colourable. There are 1728 realizations, and the missing z are exactly {1, 11}.

Computed extent (`compute/round2/kc.c`; independent check `verify_kc_cex.py`, 145/145 and 133/133 agree):
- 0 failures among the connected class-2 graphs with n ≤ 16;
- failures in 1 graph at n = 18 and 16 graphs at n = 20, and in 5 triangle-free graphs at n = 22;
- 133 failing pairs in 31 non-bicritical 28-vertex snarks (`round2/kc_counterexamples*.json`);
- 0 failures in all bicritical snarks n ≤ 32 and in the full HoG bicritical lists n = 34 (40,328 graphs) and n = 36 (13,720).

**6.2 "A non-admissible 3-support has all three pairs non-colourable" is false for class-2 cubic graphs, and for snarks.**
- In certificate A, the boundaries on {2,15,6} are non-admissible: Z2^2 (1,2,3) is UNSAT with minisat22 and with cadical153; Z4 (1,1,2) is UNSAT; and G+w has no nz Z2^2-flow. Yet G−2−15 is colourable. (G−2−6 and G−15−6 are not.)
- In certificate B, {0,2,1} and {0,2,11} are likewise non-admissible, while G−0−2 is colourable.
- Neither graph is bicritical, so this does not contradict Problem 7.1. It shows that any proof of the 3-support case must use bicriticality beyond the colourability of the one pair {x,y}.

**6.3 The all-pairs form of GKC0 fails in bicritical snarks.**
GKC0 (all pairs): for every admissible b' = c·1_{S'} and every x, w ∉ S', some realization f' of b' has w ∈ comp_x(H_c(f')). By E2, this is equivalent to: some realization of c·1_{S'∪{x,w}} has x and w in the same component of H_c.

Certificate C:
- Graph `Y?HI@eOGG??B_??@g???T?a??@k?????CO?????gO?????L@??O???E_` (n = 26): a snark, bicritical (all 325 pairs checked).
- S' = {3,9}, c = 1, x = 10, w = 18.
- All 96 realizations of 1·(1_3+1_9) separate 10 from 18 in H_1, although 1·1_{3,9,10,18} is admissible.

Computed extent: failures occur in 4 of the 111 bicritical 26-vertex snarks (HoG indices 13, 22, 42, 106), with 91 four-sets (`round2/gkc0_counterexamples_bicritical26.json`, re-verified by `round2/verify_gkc0.py`). For each of them another split of S into two pairs works. So only an existential choice of the pair can survive.

Provenance: computer subagent, round 2; re-verified here.

---

## Item 7. Open. Status: **CONJECTURED**

1. **Problem 7.1 itself.** Proved here only:
   - for the graphs of Theorem 1 (computation; completeness of HoG lists at n = 24–32 assumed);
   - for boundaries with |supp| ≤ 2 (Theorem 2.1);
   - for 3-supports with two vertices at distance ≤ 2 (Corollary 3.4, both groups);
   - for Z2^2 boundaries with connected support of size ≤ 4 (Theorem 3.5), and the Z4 ones among these with |T| ≤ 2 (Corollary 4.4);
   - for Z2^2 boundaries of the form in Lemma 3.6.
   Open even for 3-supports with all pairwise distances ≥ 3.
2. **KC for bicritical snarks.** It would give all 3-supports, in both groups. Data: holds in every bicritical snark with n ≤ 32 and in the full HoG lists n = 34, 36. It is false for general class-2 graphs and for non-bicritical snarks (Item 6), so a proof must use bicriticality globally.
3. **(C1) for bicritical snarks** (Bad(G) = {∅}). It would give Problem 7.1 for both groups (Theorem 5.1). Data: holds in every graph of Theorem 1(a); fails in every non-bicritical snark tested. It is of Hamiltonian type: for |T| = 2 it asks for a spanning connected subgraph whose only odd vertices are the given pair.
4. **(ND) for bicritical snarks.** It would give the Z2^2 half (Theorem 5.3); (C1) ⇒ (ND). Data: 7,540 targeted tests on n = 10–26 with 0 failures (`attempts/E_scratch/nd.py`).
5. **Z4 transfer.** The question is whether almost-Z2^2 ⇒ almost-Z4 in general. What remains is Z4 boundaries with |T| ≥ 4 whose T is bad and has no shift set (Theorem 4.6). Two per-T statements are unproved:
   - the implication "every Z2^2 boundary with first-coordinate support T is admissible ⇒ every Z4 boundary with odd-set T is admissible" holds for all class-2 cubic graphs n ≤ 16 (`compute/round2/bdp.c`, 0 exceptions);
   - the count inequality "#Z4-non-admissible ≤ #Z2^2-non-admissible" was observed in the non-bicritical snarks checked by solver F (n = 22, 24; `attempts/F_scratch/perT*.txt`).
   Either would give almost-Z2^2 ⇒ almost-Z4.

## Attribution notes added after the 6.2 novelty re-check (2026-12-02)

- (C1) is Catlin's collapsibility (Catlin 1988, "A reduction method to find spanning Eulerian subgraphs") with the case R = ∅ removed; a class-2 cubic graph is never collapsible (R = ∅ would need a Hamiltonian cycle). Theorem 5.1 / Corollary 1.5 / L0.9 are easy corollaries of Lai's method (Lai, JGT 30 (1999): collapsible ⇒ Z4- and Z2^2-connected; checked only via the restatement in arXiv:2009.06867).
- L0.4 (N_A(G,b) depends only on |A| and the zero-sum pattern of b) is known: Kochol, Electron. J. Combin. 29(1) (2022) P1.19. Theorem 4.3 is an easy corollary.
- Theorem 2.1 / Corollary 2.2: known in substance, Máčajová–Škoviera (arXiv:1709.08111, Thm 4, Cor 3); only the boundary wording and the "every value" refinement are new. Remark 2.3: Nedela–Škoviera 1996. L0.7: Jaeger's construction.
- Not found in the literature (NEW): criterion (★) as stated (routine; method after Lai), the shift lemma and Theorem 4.6, Items 3, 5.2, 5.3, 6, and the computations of Item 1.
