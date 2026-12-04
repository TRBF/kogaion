# Attempt: E. GKC induction for Z2^2, assuming KC

## Summary (3 lines)
Attempted: derive the generalised Kempe cover (GKC) from KC by induction on |supp b| or on the number of distinct values, and so prove the Z2^2 half of Problem 7.1 assuming KC.
Proved: (i) Unconditional "d-reduction" machinery: every b reduces, with connectivity bookkeeping, to a *two-valued* boundary on T_d(b) (Lemmas E1–E5, Thm E6). So the whole Z2^2 problem follows from one statement (ND) about two-valued boundaries, and that statement includes the constant boundaries. (ii) GKC is *not* self-propagating. Each induction step trades one unit of support for one extra Kempe target (Lemma E3), so GKC at size k needs the multi-target cover KC_m at size 2. (iii) Conditionally: KC ⇒ all 3-supports; KC_2 ⇒ all non-constant 4-supports; KC_m ⇒ every b with two multiplicity classes of total size 2 (Thm E7). (iv) GKC failures in non-bicritical snarks are forced (Lemma E2(c)), and the data confirm this: 16/16.
Verdict: **PARTIAL.** GKC was not derived from KC, and 7.1 (Z2^2) is not proved even assuming KC. The exact missing lemma is identified (ND, equivalently multi-target KC for two-valued boundaries) and tested with 0 failures.

## Statement as attacked (verbatim)
Problem 7.1 (Ulyanov, arXiv:2511.02892): "Every bicritical snark is almost-Z_2^2-connected and almost-Z_4-connected."
Only the Z2^2 half is attacked: every nonzero b: V → Z2^2 with Σb = 0 is ∂f for some f: E → Z2^2∖{0}.

Definitions used (from critic_round1.md):
- **KC(x,y;z).** G−x−y is 3-edge-colourable ⇒ for every z ∉ {x,y} there is a realization f0 of some c(1_x+1_y) and some d ∉ {0,c} with z ∈ comp_x(H_d(f0)).
- **GKC(b',x,d).** For admissible b', x ∈ supp b' and d ∉ {0,b'(x)}, every w ∉ supp b' lies in comp_x(H_d(f')) for some realization f' of b'.

## Notation
- G cubic and loopless, K = Z2^2∖{0}.
- A *realization* of b is a nowhere-zero f with ∂f = b.
- For d ∈ K: H_d(f) = {e : f(e) ≠ d}, viewed as a spanning subgraph, and comp_v(H) is the component containing v.
- T_d(b) = {v : b(v) ∉ {0,d}} and D_d(b) = {v : b(v) = d}.
- b is *two-valued for d* if D_d(b) = ∅, i.e. b(V) ⊆ {0} ∪ (K∖{d}). Up to S3, this means b uses at most two distinct nonzero values. If it uses two values a ≠ a', then d = a + a' is forced. If b is constant a, then d is either element ≠ a.

## Argument

### E1 (degree lemma; unconditional)
For a realization f of b and d ∈ K, the vertices of odd degree in H_d(f) are exactly T_d(b).

*Proof.* deg_{H_d}(v) is the number of edges at v with colour ≠ d. By Lemma 0 of solver A, the colour multiset at v is {a,a',a''} = K if b(v) = 0, giving degree 2. Otherwise it is {e,e,e} or {e,s,s} with s ≠ e, where e = b(v).
- e = d: degree 0 ({d,d,d}) or 2 ({d,s,s}).
- e ≠ d: {e,e,e} gives 3; {e,d,d} gives 1; {e,s,s} with s = e+d gives 3.

So the degree is odd exactly when b(v) ∉ {0,d}. ∎

**Consequence.** If b = p(1_x+1_y) with p ≠ d, then x and y are the only odd vertices, so comp_x(H_d(f)) = comp_y(H_d(f)) (handshake lemma). Every other component has all degrees in {0,2}, so it is a cycle (a closed Kempe chain) or an isolated vertex.
- KC is therefore symmetric in x and y.
- Some σ ∈ GL(2,2) fixes p and swaps the two other elements. σ∘f0 is again a realization, and H_d(σ∘f0) = H_{σ(d)}(f0). So "for some d" in KC can be replaced by "for each fixed d".

### E2 (same-colour moves; unconditional)
Let f realize b, d ∈ K, J ⊆ H_d(f). Then f' := f + d·1_J realizes b + d·1_{odd(J)}, and H_d(f') = H_d(f).

*Proof.* For e ∈ J, f(e) ∉ {0,d}, so f(e)+d ∉ {d,0}. Hence f' is nowhere-zero, and e is still in H_d(f'). Off J nothing changes. ∂(d·1_J) = d·1_{odd(J)}. ∎

(a) **GKC as a connected realization.** GKC(b',x,d) at w holds iff some realization f of b := b' + d(1_x+1_w) has x and w in the same component of H_d(f).
- ⇒: take a path P ⊆ H_d(f') from x to w and put f = f' + d1_P. By E2, H_d(f) = H_d(f').
- ⇐: take a path P ⊆ H_d(f) from x to w and put f' = f + d1_P.

(b) In particular GKC(b',x,d) at w implies that b' + d(1_x+1_w) is admissible.

(c) So in a graph where some such target b is non-admissible, GKC *must* fail. This is the case in every non-bicritical snark (Thm 5 of B). Check on the 24-vertex snark #0, where the critic found GKC failures: all 16 uncovered (b',x,d,w) have a non-admissible target. File: `attempts/E_scratch/gkc_fail_nature.py`, output `gkc_fail_nature_24_0.txt`. The critic's failure therefore carries no information beyond non-bicriticality.

### E3 (trade-off lemma: one less support vertex costs one more target; unconditional)
Let b' be zero-sum, d ∈ K, x ∈ T_d(b'), t ∈ D_d(b'), and W ⊆ V∖supp b'. Put b'' := b' + d(1_x+1_t). Then:
- b''(t) = 0, b''(x) = b'(x)+d ∈ K∖{d}, and supp b'' = supp b'∖{t};
- if f'' realizes b'' with W ∪ {t} ⊆ comp_x(H_d(f'')), then f' := f'' + d·1_P (P a path from x to t in that component) realizes b', with H_d(f') = H_d(f''). Hence W ∪ {t} ⊆ comp_x(H_d(f')).

*Proof.* Immediate from E2. ∎

**Why GKC does not self-propagate.** To get GKC(b',x,d) at w from the level below, E3 needs a realization of b'' covering the *two* targets {w,t}. Iterating, GKC for b' with j vertices of value d needs a (1+j)-target cover for the two-valued boundary obtained by removing them. At support size 3 every d ∉ {0,b'(x)} occurs as a value of b' (the three values are distinct). So **GKC for 3-supports needs the 2-target cover KC_2, not KC.**

### E4 (d-reduction; unconditional)
Let b be nonzero zero-sum, d ∈ K, x ∈ T_d(b), D = D_d(b). Define b° by:
- b° = b on T_d(b)∖{x};
- b°(x) = b(x) + |D|·d;
- b° = 0 elsewhere.

Then b° is zero-sum, two-valued for d, and has support exactly T_d(b) (b°(x) ∈ K∖{d}). If f° realizes b° and D ∪ W ⊆ comp_x(H_d(f°)) for a set W of zeros of b, then there is a realization f of b with H_d(f) = H_d(f°). In particular D ∪ W ⊆ comp_x(H_d(f)).

*Proof.*
- Zero-sum: Σb° = Σb − |D|d + |D|d = 0.
- Let U = D, plus {x} if |D| is odd. Then |U| is even and U ⊆ C := comp_x(H_d(f°)).
- C is connected, so a spanning tree of C contains a U-join J: peel leaves. J ⊆ H_d(f°).
- By E2, f = f° + d1_J realizes b° + d1_U = b. At x: b(x) + |D|d + (|D| mod 2)d = b(x). On D: 0 + d = d. ∎

This is also the iterate of E3. Literal check: `verify_dred.py` asserted nowhere-zero, ∂f = b and H_d unchanged in 2529 constructions (n = 10–22), with 0 cases where no covering f° existed.

### E5 (choice lemma for non-constant b; unconditional)
Let b be non-constant, nonzero, zero-sum, with |supp b| = k ≥ 4. Then there are x, w ∈ supp b with b(x) ≠ b(w) such that b + b(w)(1_x+1_w) is non-constant with support of size k−1.

*Proof.* Let m_a be the multiplicities. Zero-sum gives m_1 ≡ m_2 ≡ m_3 (mod 2), because (m_1+m_3)·1 + (m_2+m_3)·2 = 0.
- **Exactly two values a, a'.** Both multiplicities are even and ≥ 2. Take x with value a and w with value a'. The rest keeps at least one a and at least one a'.
- **Three values.** Some multiplicity is ≥ 2, since k ≥ 4. Take x from a class of size ≥ 2 and w from another class. The rest then contains the remaining member(s) of x's class and the third class.
- **One value** is excluded, since b is non-constant.

The new value at x is b(x)+b(w) ≠ 0. ∎

So *non-constant* b reduce, via GKC on non-constant b', down to 3-supports and then to KC. No single GKC-type path move reduces a constant boundary c1_S: if b = b' + δ(1_x+1_w) with w ∉ supp b' and x ∈ supp b', then δ = c, x ∉ S, and supp b' = S − w + x. Constant boundaries are handled inside ND below.

### Theorem E6 (reduction of the Z2^2 half to two-valued boundaries; unconditional)
Let G be a cubic graph satisfying:

**(ND)** for every d ∈ K, every nonzero zero-sum b° two-valued for d, and every x ∈ supp b°, there is a realization f° of b° with V∖supp b° ⊆ comp_x(H_d(f°)).

Then G has the strong cover property SGKC: for every nonzero zero-sum b, d ∈ K and x ∈ T_d(b), there is a realization f with V∖T_d(b) ⊆ comp_x(H_d(f)). Hence:
- GKC holds;
- G is almost-Z2^2-connected, if G is also class 2.

*Proof.*
- Apply E4 with W = zeros of b. Then D ∪ W = V∖T_d(b) = V∖supp b°, which is covered by (ND) applied to b°.
- For admissibility of a nonzero b, choose any x ∈ supp b and any d ∉ {0,b(x)}.
- b = 0 is not admissible for class 2 G. ∎

Remarks.
1. (ND) contains the constant boundaries c·1_S (two-valued for either d ≠ c). So no separate GKC0/(C2) hypothesis is needed.
2. (ND) restricted to 2-supported b° is **CK(x,y)**: some realization of p(1_x+1_y) has H_d connected and spanning. In B's language this says {x,y} is a good T. So (ND) sits between B's (C1) and GKC: (C1) ⇒ (ND) ⇒ SGKC ⇒ GKC.
   - (C1) ⇒ (ND): if T = supp b° is good, B's Thm 1 gives a realization whose H_d (B's H, in coordinates with d = (0,1)) is connected and spanning.
3. Theorem E6 is the "number of distinct values" induction: three-valued b reduce *unconditionally* to two-valued b°. All remaining difficulty sits in the two-valued case with full target set.

### Multi-target Kempe covers and what they give
**KC_m(x,y).** For every W ⊆ V∖{x,y} with |W| ≤ m, some realization f0 of p(1_x+1_y), with d ≠ p, has W ⊆ comp_x(H_d(f0)). By E1 the choice of (p,d) is free. KC_1 = KC, and KC_{n−2} = CK.

**Theorem E7 (conditional on KC_m).** Let b be nonzero zero-sum and d ∈ K with T_d(b) = {x,y} and |D_d(b)| ≤ m. If KC_m(x,y) holds, then b is admissible.

*Proof.* b(x), b(y) ∈ {p,q} = K∖{d}. Take f0 realizing p(1_x+1_y) with D := D_d(b) ⊆ C0 := comp_x(H_d(f0)). By E1, y ∈ C0.

Let U = D ∪ {v ∈ {x,y} : b(v) = q}. The sum of b is b(x)+b(y)+|D|d = 0. If b(x) = b(y), then |D| is even and U has even size. Otherwise |D| is odd and U again has even size.

Take a U-join J in a spanning tree of C0. Then f0 + d1_J realizes p1_{x,y} + d1_U = b (E2). ∎

Instances. With multiplicities (m_a, m_b, m_c) of b, Theorem E7 applies exactly when two of the multiplicities sum to 2:

| Support | Values | Needs | Status |
|---|---|---|---|
| 3 | {α,β,γ} | KC_1 = KC | known route (critic / C's Lemma 4) |
| 4, non-constant | {a,a,b,b} | KC_2 | new conditional |
| 5 | (3,1,1) (the only possible type) | KC_3 | new conditional |
| 6 | (4,2,0) | KC_4 | |
| 6 | (2,2,2) | not covered | |

Constant 4-supports a·1_{x,y,z,w} need, besides this, "KC2cyc": some realization of a(1_x+1_y) has z and w on a common cycle of H_a. Proof: flip an arc of that cycle by a (E2), giving a(1_x+1_y) + a(1_z+1_w).

GKC consequences: by E3, KC_2 ⇒ GKC for every 3-supported b'.

## What was actually proved (precise)
**Unconditional (any cubic graph):**
- E1: degree lemma; KC is symmetric and d-free.
- E2: same-colour moves fix H_d; GKC ⟺ connected realization of the target; GKC failures are forced at non-admissible targets.
- E3: trade-off lemma.
- E4: d-reduction.
- E5: choice lemma.
- Theorem E6: (ND) ⇒ SGKC ⇒ GKC ⇒ almost-Z2^2-connected (class 2).

**Assuming KC:** every nonzero zero-sum b with |supp b| = 3 is Z2^2-admissible. This is not new.

**Assuming KC_m (multi-target KC):** Theorem E7 classes. In particular KC_2 ⇒ all non-constant 4-supports and GKC for all 3-supports. KC_3 ⇒ all 5-supports. KC2cyc ⇒ constant 4-supports.

**Not proved:**
- GKC from KC;
- KC_2 from KC;
- (ND);
- Problem 7.1 (Z2^2), even assuming KC;
- anything about Z4.

## What blocks the rest
1. **Same-colour moves cannot change H_d (E2), but different-colour moves change it unpredictably.** A path flipped in colour δ ≠ d swaps d ↔ d+δ on its edges, so edges enter and leave H_d. Every induction step that keeps the connectivity of H_d under control uses colour d (E3). That consumes a d-valued vertex and costs one extra target. Once no d-vertex is left (two-valued b), there is no reduction that preserves the cover.
2. Hence the irreducible core is (ND) for two-valued boundaries. Its base case at 2-supports is CK, the goodness of all 2-sets: a spanning connected H with odd(H) = {x,y}, i.e. a Hamiltonian x–y path or a spanning lollipop, theta or dumbbell. This is Hamiltonian in flavour and strictly stronger than KC. Even the weakest single-target form needed beyond 3-supports, KC_2, asks for *two* vertices in the *same* realization's Kempe chain. Nothing in KC, which takes a union over realizations, controls simultaneity.
3. A proof of KC ⇒ KC_2 would need an exchange argument: from realizations f_z (covering z) and f_w (covering w), produce one covering both. Kempe switches on closed {p,t}-chains do not change H_d. Switches in the other pairs change the defect pattern at x and y. I found no such argument.

## Useful lemmas (independently checkable, with proofs)
E1–E5 and Theorems E6 and E7 above. All proofs are complete and self-contained, and use only solver A's Lemma 0, the handshake lemma, and leaf-peeling joins. They are appended to `lemmas.md`.

## Computational evidence (scripts in `attempts/E_scratch/`, peak RAM ≪ 1 GB)
Test graphs are the bicritical (4-vertex-critical) snarks.

- `ekc.py` (`ekc_run1.txt`): even-Kempe-cycle cover (EKC, the KC_m / parity form). 0 failures:
  - all pairs on n = 10, 18 (2 graphs), 20, 22 (2 graphs);
  - 40 sampled pairs each on four n = 26 graphs;
  - tests cover all T' = {z} (KC), all T' = {z,w} (KC2), T' = V∖{x,y}, and 60 random T' per pair.
- `conn.py` (`conn_sgkc_run2.txt`, plus inline runs): **CK holds for every tested pair.** Some realization of p(1_x+1_y) has H_d connected and spanning:
  - all pairs on n = 10, 18, 20, 22 and on five n = 26 graphs (325 pairs each);
  - 60 sampled pairs on four n = 28 graphs and 40 on three n = 30 graphs.
- `kc2.py` (`kc2_run1.txt`): KC2x (both z and w in comp_x) and KC2cyc, with exact enumeration of realizations. 0 failures in 224,010 (z,w) tests:
  - n = 10–22 exhaustive over pairs;
  - six n = 26 graphs (30 pairs each);
  - three n = 28 graphs (20 pairs each).
- `sgkc.py` (`sgkc_run1.txt`, `conn_sgkc_run2.txt`): SGKC, 0 failures:
  - 13,460 (b',x,d) on n = 10–26 with |supp| ≤ 12;
  - split by whether b' has a d-vertex.
- `nd.py` (`nd_run1.txt`): targeted (ND) on two-valued b, including constant b, |supp| ≤ 12. 0 failures in 7540 tests on n = 10–26.
- `gkc_fail_nature.py` (`gkc_fail_nature_24_0.txt`): non-bicritical 24-vertex snark #0. 16/16 GKC failures have a non-admissible target, as E2(c) predicts.
- `verify_dred.py` (`verify_dred_run.txt`): literal check of E4 in 2529 constructions.

## Claims
- PROVED (unconditional): E1, E2 (including GKC ⟺ connected realization and forced failures), E3, E4, E5, Theorem E6 ((ND) ⇒ SGKC ⇒ GKC ⇒ almost-Z2^2-connected for class-2 cubic G), and Theorem E7 as a conditional implication.
- PROVED assuming KC: all 3-supported b are Z2^2-admissible. Not new.
- PROVED assuming KC_2 / KC_3 / KC_m: the classes listed after Theorem E7. Not assumed proved: KC_m for m ≥ 2.
- OPEN: GKC from KC; (ND); Problem 7.1 (Z2^2 and Z4).
