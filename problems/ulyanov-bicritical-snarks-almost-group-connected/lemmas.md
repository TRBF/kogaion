# Lemmas (append-only)

## [solver D, round 2] Theorem D2 (KC at distance <= 2). VERIFIED (proof + literal check attempts/D_scratch/verify_dist2.py)
Setting: G simple cubic, x != y, f a nowhere-zero Z2^2 realization of c(1_x+1_y); K_d(f) = component of x in the subgraph of edges with f != d.
Claim: for every z not in {x,y} with d(z,{x,y}) <= 2 there are a realization f' (f or f after one Kempe-cycle switch avoiding x,y) and d != c with z in K_d(f').
Proof: by symmetry d(z,x) <= 2. If z ~ x take d not in {c, f(xz)}. If x-w-z with w = y, z ~ y: same. Else w is rainbow, a=f(xw), b=f(wz), t=f(ww3). If t != c, then c in {a,b} and d := t works on x-w-z. If t = c: let W be the component of H_a (colours b,c) containing w; if W meets {x,y}, W = K_a and z in K_a; otherwise W is a b/c cycle avoiding x,y; swap b<->c on W (boundary unchanged, xw untouched since x not on W), now x-w-z has colours a,c and d := b works.
Corollary: in a connected class-2 cubic G with G-x-y colourable, all Z2^2 and Z4 boundaries supported on {x,y,z}, d(z,{x,y}) <= 2, are admissible (with C's Lemma 5(b), Lemma 4).

## [solver D, round 2] Lemma E (extension past the singleton edge). VERIFIED (proof + verify_dist2.py)
If f realizes c(1_x+1_y), x-w-v-z is a path, v not in {x,y}, z not in {x,y,w}, and f(xw) = c, then KC(x,y;z) holds (with f or one switch).
Proof: w = y reduces to D2. d' := f(wv), d := c+d'; x-w-v lies in H_d. If f(vz) != d done. Else R := c/d component through vz; if R meets {x,y}, z in K_{d'}. Else R is a c/d cycle; it avoids w (it would contain xw hence x) and wv (colour d'); swap c<->d on R: x-w-v-z now has colours c,d',c, so z in K_d.

## [solver D, round 2] Lemma SF (prescribing the singleton edge). VERIFIED (proof + attempts/D_scratch/sf_equiv.py)
G cubic, not 3-edge-colourable, x not adjacent to y, N(x) = {a,b,m}. Some realization f of c(1_x+1_y) has f(xm) = c iff the multigraph (G-x-y)+ab is 3-edge-colourable.
Proof: (=>) parity at x forces f(xa)=f(xb)=s; restrict and colour ab with s. (<=) colour xa=xb=psi(ab), give the other edges to {x,y} the missing colours; x has parity vector e_{f(xm)} != (1,1,1), so by the parity lemma y has the same and the boundary is c(1_x+1_y) with c = f(xm).

## Solver E (round 2): d-reduction lemmas for Z2^2 (all unconditional, any loopless cubic graph)
Notation: K = Z2^2∖{0}. A realization of b is a nowhere-zero f with ∂f = b. H_d(f) = {e : f(e) ≠ d}.
T_d(b) = {v : b(v) ∉ {0,d}}, D_d(b) = b^{-1}(d). Full text: attempts/solver_E_gkc.md.

**E1 (degree lemma).** The odd-degree vertices of H_d(f) are exactly T_d(b).
Proof: by local patterns, deg_{H_d}(v) = 2 if b(v) = 0; 0 or 2 if b(v) = d; 1 or 3 if b(v) ∉ {0,d}.
Consequence: for b = p(1_x+1_y) with p ≠ d, comp_x(H_d(f)) = comp_y(H_d(f)), and all other components are cycles or isolated vertices. So KC is symmetric in x,y and independent of the choice of d. (σ ∈ GL(2,2) fixing p and swapping the other two maps realizations to realizations, and H_d(σf) = H_{σ(d)}(f).)

**E2 (same-colour move).** If J ⊆ H_d(f), then f + d1_J realizes b + d1_{odd(J)}, and H_d is unchanged.
Proof: on J, f ∉ {0,d}, so f + d ∉ {0,d}.
Corollaries:
- GKC(b',x,d) at w ⟺ some realization of b' + d(1_x+1_w) has x and w in one component of H_d.
- Hence GKC fails wherever such a target is non-admissible, in particular in every non-bicritical snark.

**E3 (trade-off).** Let x ∈ T_d(b'), t ∈ D_d(b'), b'' = b' + d(1_x+1_t). Any realization of b'' with W ∪ {t} ⊆ comp_x(H_d) yields a realization of b' with the same H_d.
Proof: flip a path from x to t by d (E2).

**E4 (d-reduction).** Let b ≠ 0 be zero-sum, x ∈ T_d(b), D = D_d(b). Let b° = b on T_d(b)∖{x}, b°(x) = b(x) + |D|d, and 0 elsewhere. Then b° is zero-sum, has support T_d(b), and takes values in K∖{d}.
Any realization f° of b° with D ∪ W ⊆ comp_x(H_d(f°)) gives a realization f of b with H_d(f) = H_d(f°).
Proof: take a join J of U = D (+x if |D| is odd) inside a spanning tree of comp_x(H_d(f°)), and set f = f° + d1_J.

**E5 (choice).** Let b be non-constant, nonzero, zero-sum, with |supp| ≥ 4. Then some x,w with b(x) ≠ b(w) make b + b(w)(1_x+1_w) non-constant, with support one smaller.
Proof: the multiplicities m_1, m_2, m_3 all have the same parity; split into the two-value and three-value cases.

**Theorem E6.** Suppose (ND): for every d, every nonzero zero-sum b° with values in {0} ∪ (K∖{d}), and every x ∈ supp b°, some realization f° has V∖supp b° ⊆ comp_x(H_d(f°)).
Then for all nonzero zero-sum b, d and x ∈ T_d(b), some realization f has V∖T_d(b) ⊆ comp_x(H_d(f)). In particular GKC holds, and a class-2 G is almost-Z2^2-connected.
Proof: E4 with W = b^{-1}(0).

**Theorem E7.** Let KC_m(x,y) mean: for every W ⊆ V∖{x,y} with |W| ≤ m, some realization of p(1_x+1_y) has W ⊆ comp_x(H_d), for some d ≠ p.
If T_d(b) = {x,y}, |D_d(b)| ≤ m and KC_m(x,y) holds, then b is admissible.
Proof: take a join of U = D ∪ {v ∈ {x,y} : b(v) = p+d} in comp_x and apply E2.

## Solver F (Z4 transfer) — lemmas, proofs in attempts/solver_F_z4_transfer.md
Setting: G cubic, b = t + 2β (A ∈ {Z4, Z2^2} encoded on {0,1,2,3}), T = supp t, 𝓗_T = {H : odd(H) = T}, 𝓜_T = coarsest partitions of V into components of (V,H), H ∈ 𝓗_T. Z := V ∖ supp β. Built on solver B's Thm 1 (★).

**F1 (covering form + coarsening).** b is admissible iff some p ∈ 𝓜_T has |K∩Z| ≡ ε|K∩T|/2 (mod 2) on all blocks K (ε = 1 Z4, 0 Z2^2). Proof: (★) with Σ_Kβ = |K| − |K∩Z|; coarsening preserves the condition since every block meets T evenly, so |K'∩T|/2 = Σ|K_i∩T|/2 exactly.

**F2 (shift lemma).** If R ⊆ V satisfies |K∩R| ≡ |K∩T|/2 for every block K of every p ∈ 𝓜_T (a "shift set"), then for all β: Z4-boundary 1_T + 2β is zero-sum/admissible iff Z2^2-boundary (1_T, β + 1_R) is zero-sum/admissible. Proof: |R| ≡ |T|/2 (sum over blocks of one p), and Z' = Z △ R turns the Z4 block condition into the Z2^2 one, block by block.

**F3 (existence).** Shift sets exist when |T| = 2 (R = {u}, u ∈ T), when every p ∈ 𝓜_T has T inside one block (any R ⊆ T, |R| ≡ |T|/2), and when |T| = 4 and the non-solid p ∈ 𝓜_T realise at most two of the three pairings of T (R = a pair of the missing pairing). Proofs: direct block check.

**F4 (|T| ≤ 2 agreement).** For every cubic G and zero-sum Z4 b = 1_T + 2β with |T| ≤ 2: b Z4-admissible ⇔ (1_T, β + 1_R) Z2^2-admissible (R = ∅ or {u}); flow counts are also equal (identical zero patterns on all K ⊆ V, JLPT/Prop 4). Hence almost-Z2^2 ⇒ every nonzero Z4 b with |T(b)| ≤ 2 admissible, and conversely.

**F5 (conditional transfer).** If every T ∈ Bad(G)∖{∅} has a shift set, then #non-admissible Z4 = #non-admissible Z2^2 and almost-Z4 ⇔ almost-Z2^2. Proof: F2 per T, disjoint union over T; good T contribute nothing (B, Cor 2).
