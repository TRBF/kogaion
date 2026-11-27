# Attempt: reduction lemmas (bridges, 2-edge-cuts) + direct attack on class-1 bases

## Summary (3 lines)
Attempted: (1) prove the bridge lemma, (2) turn the 2-pole boundary-state data into a full 2-edge-cut reduction, (3) find a direct scheme for 3-edge-colourable (class-1) G.
Proved: bridge lemma; the 2-edge-cut reduction **completely** (a 2-edge-cut G is good whenever (B) holds below |V(G)|; single-rung ladder cuts handled by a new "w-gadget" plus a bridged auxiliary graph); hence **a minimum counterexample to (B) is 3-edge-connected or is P + bridge + Z5**, and **a minimum counterexample to (C) is 3-edge-connected unless a strictly smaller bridged counterexample to (B) exists** (with the report's data: every 2-edge-cut side would need ≥ 20 vertices). For class 1: an exact reformulation ("paired colourings" ⇔ a permutation/bipartiteness condition on G/M_ℓ) with two sufficient criteria; no proof for all class-1 graphs, but every 3-edge-colouring of every cubic graph on ≤ 16 vertices satisfies it, and every class-1 cubic graph on 18 vertices has a τ satisfying it (computer).
Verdict: **PARTIAL** (reductions proved; the 3-edge-connected case, the P–Z5 case and the class-1 case stay open).

## Statement as attacked (verbatim)
Problem 4.1 (Kardoš, arXiv:2511.02892): "Is it true that every diamond-free claw-free cubic graph is strongly 6-edge-colorable? In other words, is it true that χ'_s(T(G))=6 for every cubic graph G?"
The first formulation is false (Tanwar; multigraph base). I work with the two surviving versions from `lit_check.md`:
* **(B)** χ'_s(T(G)) = 6 for every connected **simple** cubic G;
* **(C)** the same for every connected simple **bridgeless** cubic G (Kardoš's intended version).

Since χ'_s(T(G)) ≥ 6 always (6-clique), each version asks whether T(G) is *strongly 6-edge-colourable* ("good"). Below Ω is a fixed set of 6 colours.

## Argument

### §0. Notation and the interface lemma

T(G): vertex (v,e) (the **port** of e at v) for each incidence; the triangle Δ_v on the 3 ports of v (internal edges); for each e = uv the external edge (u,e)(v,e).
Let Q_v = the 3 edges of Δ_v plus the 3 external edges at v. For a port (v,e) the **exposed pair** P_v(e) is the set of colours of the two internal edges of Δ_v incident with (v,e). h_v(e) = colour of the internal edge opposite (v,e).

**Lemma 0.1 (conflict structure).** In T(G) (G loopless cubic) two distinct edges f, g are in strong conflict iff (i) f, g ∈ Q_v for some v, or (ii) f is internal in Δ_u, g is internal in Δ_v, and there is an edge e = uv of G with f ∋ (u,e), g ∋ (v,e).

*Proof.* Conflict = share an endpoint or some edge of T(G) joins an endpoint of f to an endpoint of g.
(i) Edges of Q_v pairwise conflict: Δ_v edges pairwise share endpoints; the external edge at port P shares P with the two Δ_v edges at P and is joined (by a Δ_v edge) to the third; two external edges at v have ends at two ports of v, joined by a Δ_v edge.
Conversely, take f, g in no common Q_v. Case both internal, f ⊆ Δ_u, g ⊆ Δ_v, u ≠ v: no common endpoint; an edge of T joining a port of u to a port of v is an external edge (u,e)(v,e), so (ii) holds. Case f = (u,e)(v,e) external and g internal in Δ_w: if w ∈ {u,v} then f,g ∈ Q_w; otherwise neighbours of (u,e) are the other two ports of u and (v,e), none is a port of w, same for (v,e), and f,g share no endpoint; no conflict. Case both external, f at u,v and g at w,z with {u,v} ∩ {w,z} = ∅ (else common Q): the neighbours of (u,e) are ports of u and (v,e); none is an endpoint of g; no conflict. ∎

A **local state** at v is a bijective colouring of Q_v by Ω; it is equivalently: external colours c_v(e) (e ∈ ∂v) and the bijection h_v from ∂v onto I_v := Ω \ {c_v(e)}; then P_v(e) = I_v \ {h_v(e)}.

**Lemma 0.2 (interface lemma; = Labbate–Romaniello Lemma 2.1).** Local states (c_v, h_v)_v define a strong 6-edge-colouring of T(G) iff for every edge e = uv: c_u(e) = c_v(e) and P_u(e) ∩ P_v(e) = ∅.
*Proof.* By Lemma 0.1 the conflicts are exactly those inside a Q_v (handled by the local states being bijective) and those of type (ii) across e = uv, whose colours lie in P_u(e) and P_v(e) respectively. Well-definedness of the colour of the external edge e is c_u(e)=c_v(e). ∎

**Poles.** A *k-pole* D is a connected simple graph with k vertices of degree 2 (its *poles*; for k ≤ 2) and all others of degree 3. Its augmented truncation aug-T(D) is T(D) plus, at each pole p, a pendant edge from a new port (p,·) of Δ_p to a new leaf. By the same proof (a pendant edge at p conflicts exactly with Q_p minus itself, and a leaf carries no internal edges), Lemma 0.2 holds for aug-T(D) with the condition imposed only on the edges of D. Also: **if D is a subgraph of a cubic H in which each pole's missing edge goes to a vertex outside D, then aug-T(D) is isomorphic to a subgraph of T(H)** (leaf ↦ far port), and a strong colouring restricts to a strong colouring of any subgraph (conflicts in a subgraph are conflicts in the graph). (∗)

### §1. Bridge lemma

**Lemma 1 (bridge lemma).** Let G be a connected loopless cubic (multi)graph with a bridge e = xy; let P, P' be the components of G − e, x ∈ P, y ∈ P' (1-poles with poles x, y). Then T(G) is strongly 6-colourable iff aug-T(P) and aug-T(P') are.

*Proof.* (⇒) by (∗). (⇐) Let ψ, ψ' be strong colourings of aug-T(P), aug-T(P'); let (a, A) be the colour of the pendant edge and the exposed pair at x in ψ, (a', A') at y in ψ'. Since Ω \ ({a} ∪ A) has 3 elements, there is a permutation σ of Ω with σ(a') = a and σ(A') ⊆ Ω \ ({a} ∪ A) (a' ∉ A' so this is consistent). σψ' is a strong colouring of aug-T(P') with signature (a, σA') at y. Take local states of ψ on P and of σψ' on P'; across e the external colours are both a and the exposed pairs A, σA' are disjoint; every other edge of G lies inside P or P' where Lemma 0.2 holds. By Lemma 0.2, T(G) is strongly 6-coloured. ∎

Remarks. (a) aug-T(P) is good iff T(P) (with x's port of degree 2) is good: the pendant edge conflicts only with the 5 other edges of Q_x, which use 5 colours, so it can always be added. (b) **Z5** := K4 with one edge subdivided is the unique 1-pole on 5 vertices (its complement has degree sequence (2,1,1,1,1) with 3 edges, i.e. P3 ∪ K2), and every 1-pole has odd order ≥ 5. aug-T(Z5) is good: T(Z5 + bridge + Z5) is strongly 6-colourable (`compute/proof/z5check.py`, colouring re-verified against the conflict sets; also in the report's n=10 data).

### §2. 2-edge cuts

#### 2.1 States of 2-poles
For a 2-pole D with ordered poles (p, q) and a strong colouring of aug-T(D), its **state** is s = (a, A, b, B): a, b the colours of the pendant edges at p, q; A, B the exposed pairs at the pendant ports. St(D) ⊆ the 3600 possible states. Two states are **compatible** if a = a', b = b', A ∩ A' = ∅, B ∩ B' = ∅.

* **(S6)** St(D) is invariant under permutations of Ω (permute colours of a colouring).
* **Kinds.** kind(s) := ([a=b], |A∩B|, [a∈B], [b∈A]). The atoms of the Boolean algebra generated by {a},{b},A,B have sizes determined by kind(s) (recall a ∉ A, b ∉ B), so two states of equal kind differ by a permutation of Ω; conversely kind is permutation-invariant. There are exactly 12 kinds (a=b: |A∩B| ∈ {0,1,2}; a≠b: A=B, or |A∩B| ∈ {0,1} with the two bits free). So the S6-orbits of states = kinds. Names used below:
  - **C** = closure kind (a=b, A∩B=∅), 180 states;
  - **partition kind** (a≠b, A∩B=∅, a∉B, b∉A), i.e. {a},{b},A,B partition Ω;
  - **equal kind** (a≠b, A=B);
  - **Gw** := all kinds with a ≠ b except partition and equal kinds (7 kinds).
* **Gluing (Lemma 2.1).** If G = D ∪ D' plus edges px, qy (D with poles (p,q), D' with poles (x,y)), then T(G) is good iff some s ∈ St(D), s' ∈ St(D') are compatible. (⇒ by (∗), ⇐ by Lemma 0.2.)
* **Closures.** If p, q are distinct and non-adjacent, cl(D) := D + pq is simple cubic; T(cl(D)) good ⇒ St(D) ⊇ C. (Take a strong colouring of T(cl(D)); keep the local states at all vertices of D and give both pendant edges of aug-T(D) the colour a of pq. By the pole version of Lemma 0.2 (conditions only on edges of D, which are unchanged) this is a strong colouring of aug-T(D); its state is (a, A, a, B) with A ∩ B = ∅ by the necessity part of Lemma 0.2 applied to pq in cl(D). Then use (S6) and that C is one orbit.) C is compatible with C (e.g. (0,{1,2},0,{3,4}) and (0,{3,4},0,{1,2})).

#### 2.2 The rung operator
For a 2-pole D with poles (x,y), D + rung is the 2-pole obtained by adding new vertices u, v and edges ux, vy, uv, with poles (u, v). Let Φ(S) be the set of states (c_u(dangling), P_u(dangling), c_v(dangling), P_v(dangling)) over all local states at u (ports: dangling, to x, to v) and v (ports: dangling, to y, to u) such that the interfaces ux, vy, uv satisfy Lemma 0.2 against some s ∈ S. By Lemma 0.2, **St(D + rung) ⊇ Φ(St(D))** (in fact equality), Φ is monotone and commutes with permutations of Ω. (Implementation `rung.py`; cross-validated: Φ(St(diamond)) and Φ(St(rung+diamond)) coincide with brute-force SAT state sets of rung+diamond and 2rung+diamond, 3240 and 3420 states, `polestates.py`.)

**Facts (finite, checked by hand-verifiable witnesses in `check_witnesses.py`, and exhaustively in `ladder_facts.py`):**
* **F1.** Φ²(C) ⊇ C and Φ³(C) ⊇ C. Witness for Φ²: start (0,{1,2},0,{3,4}) ∈ C; rung 1: u has external colours (dangling, to-D, rung) = (1,0,2) and exposed pairs ({4,5},{3,4},{3,5}); v: (3,0,2), ({4,5},{1,5},{1,4}); resulting state (1,{4,5},3,{4,5}); rung 2: u: (4,1,5), ({2,3},{0,2},{0,3}); v: (4,3,5), ({0,1},{0,2},{1,2}); result (4,{2,3},4,{0,1}) ∈ C. (Each local state: 3 distinct external colours; the three exposed pairs are I minus three distinct elements, i.e. come from a bijection h; each interface has equal colour and disjoint pairs — all checkable by eye.) Witness for Φ³: rung 1 as above; rung 2: u (0,1,4), ({3,5},{2,3},{2,5}); v (5,3,4), ({0,2},{1,2},{0,1}) → (0,{3,5},5,{0,2}); rung 3: u (2,0,3), ({4,5},{1,4},{1,5}); v (2,5,3), ({0,1},{1,4},{0,4}) → (2,{4,5},2,{0,1}) ∈ C. Since C is one orbit and Φ commutes with permutations, one witness gives the whole of C. By monotonicity Φ^k(C) = Φ^{k−2}(Φ²(C)) ⊇ Φ^{k−2}(C), so **Φ^k(C) ⊇ C for every k ≥ 2** (induction from k = 2, 3). (Exhaustively: Φ(C) has 900 states, all with a ≠ b; Φ²(C) = Φ³(C) = all 3420 non-partition states.)
* **F2 (single rung).** For each kind t ∈ Gw ∪ {equal kind} there are s of kind t, c ∈ C and local states at u, v making D1-state s at (p,q) — rung (u,v) — D2-state c at (x,y) consistent (Lemma 0.2 on pu, qv, uv, ux, vy). The 8 witnesses are listed in `check_witnesses.py` (e.g. kind (a≠b,|A∩B|=1,a∈B,b∈A): s = (0,{1,3},1,{0,3}), c = (5,{0,4},5,{1,3}), u: external (to p, to x, to v) = (0,5,3), exposed ({2,4},{1,2},{1,4}); v: (1,5,3), ({2,4},{0,4},{0,2})). The other kinds (the three a=b kinds and the partition kind) have no such witness against C (exhaustive), and Φ(C) contains no a=b state — this is exactly why one rung is the hard case.

#### 2.3 The w-gadget
For a 2-pole D with distinct poles p, q let D + w be the 1-pole obtained by adding a vertex w adjacent to p and q (w is its pole).

**Lemma 2.3.** If aug-T(D + w) is good, then St(D) contains a state of a kind in Gw.
*Proof.* aug-T(D) (pendants ending at the ports (w,pw), (w,qw)) is a subgraph of aug-T(D+w); restrict. The two pendant edges pw, qw both lie in Q_w, so a ≠ b. Let the ports of w be w_p, w_q, w_3 and h_p, h_q, h_3 the opposite internal colours; the exposed pairs at w_p, w_q are {h_q, h_3} and {h_p, h_3}. Lemma 0.2 on pw, qw gives A ∩ {h_q,h_3} = ∅ and B ∩ {h_p,h_3} = ∅. Hence h_3 ∉ A ∪ B ∪ {a,b} (h_3 is internal at w, a, b external at w), so {a},{b},A,B do not cover Ω: not partition kind. If A = B, then A is disjoint from {h_p,h_q,h_3} = Ω \ {a,b,c_3}, so A ⊆ {a,b,c_3} \ {a,b} (A ∌ a and, as A = B, A ∌ b), impossible for |A| = 2. ∎
(Exhaustive check: the kinds compatible with the w-gadget are exactly the 7 kinds of Gw, `witnesses.py`; the converse of Lemma 2.3 thus also holds but is not needed.)

Example: diamond (K4 − e, poles = the two degree-2 vertices) + w = Z5, which is good; so St(diamond) contains a Gw state.

#### 2.4 Ladder decomposition
Let G be connected simple cubic and **bridgeless**, with a 2-edge cut δ(S) = {e, f}.
* Shores are connected (each component of a shore would need ≥ 2 boundary edges), and the two boundary vertices (poles) of a shore are distinct (if both cut edges met s ∈ S, s's third edge would be a bridge of G).
* **Shift.** If the poles p, q of shore S are adjacent, let p', q' be their third neighbours in S. Then p' ≠ q' (otherwise p, q, p' is a triangle and the third edge of p' is a bridge, as S ≠ {p,q,p'} by degrees), δ(S \ {p,q}) = {pp', qq'}, and S \ {p,q} ∋ p' is a shore with poles p', q'.
* Shifting both shores until the poles are non-adjacent (terminates: shores shrink and stay nonempty) gives
  **G = D1 – L_k – D2**: 2-poles D1 (poles p, q), D2 (poles x, y), each with **non-adjacent** poles, and k ≥ 0 rungs (u_t, v_t) with edges u_t v_t, u_t u_{t+1}, v_t v_{t+1}, p u_1, q v_1, u_k x, v_k y (for k = 0: px, qy).
* Each closure cl(D_i) is **simple** (poles distinct, non-adjacent), **connected**, **smaller** than G, and **bridgeless**. Proof of the last: suppose δ_{cl(D1)}(X) = {b} with ∅ ≠ X ⊊ V(D1). If b ≠ pq, then p, q are on the same side; replacing X by V(D1) \ X if necessary, p, q ∉ X, and then δ_G(X) = {b} (all G-edges at X are edges of D1), a bridge of G. If b = pq, exactly one pole, say p, lies in X, and δ_G(X) = {the cut edge at p}, again a bridge. Contradiction.

#### 2.5 Main reduction theorems

**Theorem A.** Let G be connected simple bridgeless cubic with a 2-edge cut, G = D1 – L_k – D2 as above, and suppose T(cl(D1)) and T(cl(D2)) are good.
(i) If k = 0 or k ≥ 2, T(G) is good.
(ii) If k = 1 and St(D1) or St(D2) contains a Gw state (e.g. if D1 + w or D2 + w is a good 1-pole), T(G) is good.
*Proof.* St(D_i) ⊇ C (closures). (i) St(D2 + L_k) ⊇ Φ^k(St(D2)) ⊇ Φ^k(C) ⊇ C (F1; trivial for k = 0); C is compatible with C; glue (§2.1). (ii) say St(D1) ∋ s of kind t ∈ Gw. By (S6) St(D1) contains the F2-witness state of kind t, St(D2) ⊇ C contains the witness c, and the witness local states at u, v complete a strong colouring by Lemma 0.2. ∎ (k = 0 is Labbate–Romaniello's Lemma 2.2.)

**Theorem B (reduction for (B)).** Let n be such that (B) holds for all graphs with fewer than n vertices. Then every connected simple cubic G on n vertices is good unless (a) G is 3-edge-connected, or (b) G has a bridge, and then every bridge of G has Z5 as one side (the other side being a bad 1-pole). Equivalently: **a minimum-order counterexample to (B) is 3-edge-connected or of the form P + bridge + Z5.**
*Proof.* Bridged case: let e be a bridge with sides P, P'. If T(G) is bad, by Lemma 1 one side, say P, is bad; then H = P + bridge + Z5 is bad (Lemma 1), simple connected cubic of order |P| + 5, so |P'| ≤ 5, i.e. P' = Z5 (Remark (b)); P' = Z5 is good, so P is the bad side. Bridgeless with a 2-edge cut: closures are simple and smaller, hence good by hypothesis. k ≠ 1: Theorem A(i). k = 1: if |D2| = 4 then D2 is the diamond (the only 2-pole on 4 vertices) and D2 + w = Z5 is good. If |D2| ≥ 6, then H1 = (D1 + w) + bridge + Z5 is simple connected cubic of order |D1| + 6 < |D1| + 2 + |D2| = n, hence good, hence (Lemma 1) D1 + w is good. Either way Theorem A(ii) applies. ∎

**Theorem C (reduction for (C)).** Let G be a counterexample to (C) of minimum order n. If G is not 3-edge-connected then every 2-edge cut of G is a single-rung cut (k = 1), G = D1 – rung – D2 with |D1|, |D2| ≥ 6, and both 1-poles D1 + w, D2 + w are bad; so (D_i + w) + bridge + Z5 (order |D_i| + 6 < n) are **bridged counterexamples to (B) of smaller order**.
*Proof.* Closures are simple, connected, bridgeless (§2.4) and smaller, so good by minimality; Theorem A(i) excludes k ≠ 1; Theorem A(ii) and Lemma 2.3 force D1 + w, D2 + w bad; the diamond is excluded since diamond + w = Z5 is good; Lemma 1 transfers badness to (D_i+w)+Z5. ∎

**Corollary (uses the computer data of `compute/report.md`, not re-run by me except where noted).** The report states that every simple 1-pole on ≤ 19 vertices is good. D_i + w has |D_i| + 1 vertices, so in Theorem C both sides satisfy |D_i| ≥ 20, and a minimum counterexample to (C) that is not 3-edge-connected has ≥ 42 vertices. Combined with the exhaustive n ≤ 22 run: if (C) fails, either a 3-edge-connected counterexample exists or a bridged counterexample to (B) of order ≥ 26 exists.

**Why the w-gadget (a bridged auxiliary graph) is needed for k = 1.** Information from smaller *bridgeless* graphs containing D1 or D2 cannot settle k = 1: e.g. the hypothetical state sets St(D1) = St(D2) = (all a=b states) are consistent with colourability of cl(D_i), of the straight and crossed direct joins D1 ⊕ D2, and of D_i – rung – Z for every 2-pole Z whose state set has been computed (diamond, rung+diamond; `k1.py`, `k1b.py`, `k1c.py`: 28 resp. 52 resp. 25 unresolved state-set patterns), yet G = D1 – rung – D2 would be bad because Φ(C) contains no a=b state. A single Kempe swap on a closure colouring does not always produce an a≠b state either (≈1% failures, `kempe.py`). The w-gadget forces a ≠ b by putting both pendants in one Q_w, at the cost of creating a bridge.

### §3. Class-1 bases: the "paired" scheme

Let τ: E(G) → {0,1,2} be a proper 3-edge-colouring (types), M_ℓ = τ^{-1}(ℓ). For an edge-bit t: E → {0,1} let x_v ∈ Z_2^3, x_v^ℓ := t(the type-ℓ edge at v). For an edge e = uv of type i let Agree(e) = {ℓ : x_u^ℓ = x_v^ℓ} (always ∋ i).

**Lemma 3.1 (paired colourings).** Suppose π_v ∈ Sym{0,1,2} (v ∈ V) satisfy, for every edge e = uv of type i,
  **Agree(e) ⊆ {π_u(i), π_v(i)}.**   (P)
Then colouring the external edge e by (τ(e), t(e)) and the internal edge of Δ_v opposite the port of type i by (π_v(i), 1 − x_v^{π_v(i)}) is a strong edge-colouring of T(G) with the 6 colours {0,1,2}×{0,1}. Conversely every strong 6-colouring of T(G) whose external colours, after merging the colour pairs {(ℓ,0),(ℓ,1)}, form a proper 3-edge-colouring arises this way.
*Proof.* Local state at v: external colours (ℓ, x_v^ℓ), internal palette I_v = {(ℓ, 1 − x_v^ℓ)}, h_v(port i) = (π_v(i), 1 − x_v^{π_v(i)}) — a bijection onto I_v. The external colour of e is the same at both ends because x_u^i = x_v^i = t(e). For e = uv of type i, I_u ∩ I_v = {(ℓ, 1 − x_u^ℓ) : ℓ ∈ Agree(e)}; if ℓ = π_u(i) this colour is h_u(e), if ℓ = π_v(i) it equals (ℓ, 1 − x_v^ℓ) = h_v(e). So I_u ∩ I_v ⊆ {h_u(e), h_v(e)}, which is equivalent to P_u(e) ∩ P_v(e) = ∅ because P_u(e) ∩ P_v(e) = (I_u ∩ I_v) \ {h_u(e), h_v(e)}; Lemma 0.2 applies. Conversely, in such a colouring the palette at v is forced to be {(ℓ, 1−x_v^ℓ)}, h_v defines π_v, and P_u ∩ P_v = ∅ gives (P). ∎

**Lemma 3.2 (graph form).** For given π, let D_ℓ := {e = uv ∉ M_ℓ : π_u(τ e) = ℓ or π_v(τ e) = ℓ} and Γ_ℓ := G / M_ℓ (a 4-regular multigraph on M_ℓ). Bits t satisfying (P) exist iff (a) every edge of type i has an endpoint w with π_w(i) = i, and (b) for each ℓ, Γ_ℓ − D_ℓ is bipartite (equivalently: every cycle of G − D_ℓ has an even number of edges of type ≠ ℓ).
*Proof.* (P) ⇔ [i ∈ {π_u(i),π_v(i)}] and [for ℓ ≠ i with e ∉ D_ℓ: x_u^ℓ ≠ x_v^ℓ]. x^ℓ is an arbitrary function on M_ℓ, i.e. a vertex 2-colouring of Γ_ℓ, and the second condition says it is proper on Γ_ℓ − D_ℓ; the three coordinates are independent. The cycle form: a closed walk in Γ_ℓ − D_ℓ lifts to a closed walk in G − D_ℓ by inserting M_ℓ-edges, and conversely. ∎
So (a) says "each edge is *moved* (π(i) ≠ i) at most at one end", and a vertex with a transposition (i ℓ) deletes its i-edge from Γ_ℓ and its ℓ-edge from Γ_i; a 3-cycle deletes all three of its edges from one Γ each.

**Instances / sufficient conditions (proved).**
* π ≡ id works iff every Γ_ℓ is bipartite, i.e. x can be chosen with x_u + x_v = (1,1,1) + e_{τ(uv)} — i.e. G (with τ) covers K4 with its 1-factorisation. (This is the trivial pull-back along a covering T(G) → T(K4).)
* Labbate–Romaniello's bipartite formula (their Lemma 3.5) is the instance x_a = (s(a),s(a),s(a)), π_a = id on A, π_b = transposition of the two majority positions on B.
* **Lemma 3.3 (matching criterion).** If bits t can be chosen so that x_u ≠ x_v on every edge and the set F = {e : |Agree(e)| = 2} is a matching, then (P) is satisfiable (only transpositions needed). *Proof.* For e ∈ F of type i with Agree(e) = {i, ℓ}, choose a helper endpoint u and set π_u = (i ℓ); this also moves the ℓ-edge g of u ("second edge of e at u"); g ∉ F since F is a matching. All other π_v = id. Every F-edge is moved exactly once, to ℓ, at its helper, and fixed at the other end (which has no other F-edge, so is not a helper). A non-F edge g is moved only by helpers choosing it as second edge; it has at most two candidates (one per endpoint). Build the auxiliary graph Λ on non-F edges, with one edge per F-edge joining its two candidate second edges; each non-F edge has Λ-degree ≤ 2 (at most one F-edge at each of its endpoints), so components of Λ are paths and cycles and Λ has an orientation with in-degree ≤ 1; orient each F-edge toward the chosen candidate (= its helper's side). Then no non-F edge is moved at both ends, i.e. Lemma 3.2(a), and Agree(e) ⊆ {π_u(i), π_v(i)} on all edges. ∎ (Covers only few graphs: `fmatch.py` finds such t for some τ for only 10/475 class-1 graphs at n = 14.)

**What was not proved.** That (P) is satisfiable for every class-1 G. Computer evidence (all with explicit colourings re-verified edge-pair by edge-pair in `paired.py:check_strong` for n ≤ 14):

| n | class-1 graphs | 3-edge-colourings τ (up to colour perm.) | τ with (P) solvable |
|---|---|---|---|
| 4–12 | 1,2,5,17,80 | 1,3,12,48,307 | all |
| 14 | 475 | 2258 | all 2258 |
| 16 | — | 23420 | all 23420 |
| 18 | 39687 (+1614 class-2 or bridged) | first τ found per graph | all 39687 (explicit colourings re-verified by `check_strong`) |

Restricted variants fail: π ∈ {id, transpositions} fails for some τ (n = 8, 12); π ∈ {id, 3-cycles} fails often; F ⊆ M_0 or F ∩ M_0 = ∅ fail; constant bits on M_0 always fail. So both transpositions and 3-cycles are genuinely needed.

**Conjecture 3.4 (paired conjecture).** For every simple cubic G and every proper 3-edge-colouring τ of G there are π_v satisfying Lemma 3.2(a),(b). (It fails for the 3-bond M0, whose truncation is the prism; for multigraphs with a single digon it is untested.) Conjecture 3.4 would prove χ'_s(T(G)) = 6 for every class-1 (in particular every 3-edge-connected class-1) G, leaving only snarks-type (class-2) bridgeless bases for (C).

## What was actually proved (precise)
1. **Lemma 1 (bridge lemma)**, for loopless cubic multigraphs: T(G) good ⇔ both augmented 1-pole truncations good.
2. **Theorem A**: for simple bridgeless G with a 2-edge cut and ladder decomposition D1 – L_k – D2 (non-adjacent poles), good closures imply T(G) good when k ≠ 1, and also when k = 1 provided one D_i has a Gw-state (e.g. D_i + w good).
3. **Lemma 2.3** (w-gadget): D + w good ⇒ D has a Gw-state.
4. **Theorem B**: a minimum counterexample to (B) is 3-edge-connected or is P + bridge + Z5 (every bridge cuts off a Z5).
5. **Theorem C**: a minimum counterexample to (C) is 3-edge-connected, or all its 2-edge cuts are single-rung ladder cuts and each gives a strictly smaller bridged counterexample (D_i + w) + Z5 to (B). In particular: **if (B) holds for all bridged graphs below order n, every bridgeless G of order n with a 2-edge cut is good**; with the report's 1-pole data, a non-3-edge-connected minimum counterexample to (C) has ≥ 42 vertices.
6. **Lemma 3.1/3.2**: exact reformulation of "paired" strong 6-colourings for class-1 G; **Lemma 3.3** matching criterion; π ≡ id ⇔ K4-cover.
All finite facts used in 2–5 are given by explicit witnesses (checked by `check_witnesses.py`, and readable by hand).

## What blocks the rest
* **3-edge-connected bases.** The 2-pole method does not extend naively to 3-edge cuts: contracting a side to a vertex shows that the other side's 3-pole realises *some* signature triple compatible with a triangle state, and the 27 resulting exposed-pair patterns are not pairwise compatible (an exposed pair {c_j, c_k} at the same port on both sides clashes); one would need L–R-style "exact vertex simulators", which they only have for det-extremal bipartite pieces.
* **P + Z5 (bridged (B))**: P bad ⇔ the 2-pole P − x has no Gw state; every smaller graph built from P − x and its closure is already compatible with the closure kind C, and P – Z5 is itself the smallest graph containing P − x + w. Needs an intrinsic (Kempe-type) argument that a 2-pole with good closure has a state with distinct pendant colours that is neither partition nor equal kind; single Kempe swaps fail in ≈1% of sampled colourings.
* **Class 1**: Conjecture 3.4 is the missing step; it is a CSP on G with local permutation choices and three independent bipartiteness conditions on G/M_ℓ, verified for every τ up to 16 vertices but without a structural proof (neither transpositions alone nor 3-cycles alone suffice).

## Useful lemmas (independently checkable, with proofs above)
* Lemma 0.1 (conflict structure of T(G)), Lemma 0.2 (interface lemma; poles version), observation (∗).
* Lemma 1 (bridge lemma) and Remark (b) (Z5 unique, good).
* Kinds = S6-orbits of 2-pole states (12 kinds).
* Gluing of 2-poles; closure ⇒ St ⊇ C; rung operator Φ with Φ^k(C) ⊇ C for k ≥ 2 (F1 witnesses); single-rung table F2 (8 witnesses).
* Lemma 2.3 (w-gadget) — the device that converts the k = 1 case into a bridged instance.
* Ladder decomposition with simple bridgeless closures (§2.4).
* Lemma 3.1, 3.2 (paired reformulation), Lemma 3.3 (matching criterion).

## Computational evidence (files under `problems/kardos-strong-6-edge-colouring-truncated-cubic/compute/proof/`)
* `rung.py` (Φ), `polestates.py` (brute-force SAT state sets; validates Φ on diamond, rung+diamond), `ladder_facts.py` (Φ(C): 900 states, none with a=b; Φ²(C)=Φ³(C)= all 3420 non-partition states; witnesses), `witness3.py`, `witnesses.py` (w-gadget kinds = Gw; F2 witnesses), `check_witnesses.py` (independent checker of all witnesses: all True).
* `k1.py`, `k1b.py`, `k1c.py`: the closure-only information does not settle k = 1 (unresolved patterns listed).
* `kempe.py`: single Kempe swaps from closure colourings fail for 5/600 (n=8) and 23/2700 (n=10) sampled colourings.
* `ic_check.py`: every 2-pole with non-adjacent poles and bridgeless closure on m = 4, 6, 8 vertices has a Gw-type state (state-set sizes 2460, 3480, 3600), consistent with the report.
* `z5check.py`: T(Z5 + bridge + Z5) strongly 6-colourable (verified colouring).
* `paired.py`, `paired_all.py` (+ `paired_all_14.out`, `paired_all_16.out`), `paired_var.py`, `hyp.py`, `fmatch.py`, `paired18.py` (+ `paired18_*.out`): the class-1 paired-scheme experiments described in §3. Graph lists `graphs/c*.g6` from nauty geng.
* `lr.pdf`/`lr2.txt`: Labbate–Romaniello v2 text used for Lemma 0.2 / their Lemma 2.2 / bipartite formula.
