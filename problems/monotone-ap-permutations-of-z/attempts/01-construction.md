# Attempt: explicit construction of a list of ℤ with no monotone 4-AP (target: k = 3)

## Summary (3 lines)
Attempted: transplant Ho's 4AP-free list of ℕ (arXiv:2609.12780) to ℤ via the 2-adic order, binary-tail certificates (Thompson), block layouts, and greedy/SAT constructions, testing every candidate numerically.
Proved: no construction. Proved five structural lemmas showing exactly where and how the ℕ mechanism breaks in ℤ (Lemmas 2–6 below). The main one is Lemma 3: in a Ho step over ℤ, every new even that is not the midpoint of the odd range needs an already-placed even about twice as far out. Every candidate construction fails numerically, with explicit witnesses.
Verdict: **NO PROGRESS** on the open question (k = 3 vs 4). PARTIAL only in the sense of rigorous negative/structural lemmas about Ho-type constructions on ℤ.

## Statement as attacked (verbatim)
"What is the largest k such that in any permutation of ℤ there must exist a monotone k-term arithmetic progression x_1<⋯<x_k?" (erdosproblems #195). A permutation of ℤ is a list f: ℕ → ℤ (a bijection, order type ω). A monotone k-AP is a set of positions i_1<…<i_k at which the values form an AP with nonzero difference of either sign. Known: 3 ≤ k ≤ 4. The strategy was to prove k = 3 by constructing a list with no monotone 4-AP. This was **not** achieved.

## Argument

### 0. Ho's construction for ℕ₀, and exactly where nonnegativity is used
(Read in full from arXiv:2609.12780. It is reproduced in `compute/construction/ho_n.py`, which outputs 0,1,3,2,11,7,15,9,5,6,4,2063,… as in the paper.)

- **Order ◁.** m ◁ n iff, at the lowest bit k where m and n differ, m_k = 1. Odds come before evens. The order is self-similar under 2x↦x and 2x+1↦x, and 0 is its maximum. The order has no monotone 3-AP. For any 4-AP a,b,c,d it satisfies **(1): a◁b ⇔ c◁d**.
- **Safe word.** P is *safe* if the completion C(P) = P followed by ℕ₀∖P in ◁-order has no monotone 4-AP.
- **Lemma 1.** Any finite set listed in reverse ◁-order is safe.
- **Extension (Lemma 2).** The proof inducts on max P. It splits P into the even part P₀ (after x↦x/2) and the odd part P₁ (after x↦(x−1)/2). It extends P₀ to get the new evens E, with h = max E. It then extends P₁ with the extra targets {x < h}, so that every odd ≤ 2h is placed in O before E. The result is Q = P O E.
- **Where ℕ is used.** There are three places.
  - (i) The odd-difference case "c even, d odd": d = 2c − b ≤ 2c because b ≥ 0, so d ∈ O.
  - (ii) The case "c odd, b even": c = 2b − a ≤ 2b because a ≥ 0.
  - (iii) The induction measure max P, with base case P ∈ {∅,(0)}, where 0 is the ◁-maximum.

  In ℤ, (iii) fails as well: −1 ↦ −1 under (x−1)/2, and −1 is the ◁-*minimum* (see Lemma 6).

### 1. A transplant to ℤ: the exact defect of Ho's step (Lemma 2, proved below)
Take ◁ on ℤ via two's complement (the 2-adic digits). Restricted to ℤ it is still a binary order, so it still has no monotone 3-AP and still satisfies (1). The same case analysis as Ho's shows that, for a safe P and Q = P O E with both parity restrictions safe, the only possible monotone 4-APs of C(Q) are:
- (I) a ∈ P even; b odd in P∪O, after a; c = 2b−a ∈ E; d = 2c−b ∉ P∪O.
- (II) a odd in P∪O; b ∈ E; c = 2b−a ∉ P∪O; d = 2c−b ∉ P∪E.

In ℕ both are impossible, because d (resp. c) ≤ 2h lies in O. In ℤ they say: the odd set U = P_odd ∪ O must be closed under reflection u ↦ 2v−u about every new even v. The only exception (escape) is when 3v−2u is an even already placed. A finite set cannot be closed under reflections about two distinct points. Lemma 3 makes this quantitative: **a Ho step over ℤ can add a new even v only at the midpoint μ of the odd range, or else an already-placed even must lie about twice as far out.** This is precisely the role nonnegativity plays in ℕ: 2v−u < 0 simply does not exist there.

### 2. The general certificate framework (Thompson's binary-tail certificates)
Thompson (arXiv:2609.13350, Def. 3) lets the tail order be any binary order, with an independent child preference at each node of the 2-adic tree. Lemma 5 below reformulates this exactly.
- **(C1)** Every 3-AP a≺b≺c inside P has its continuation 2c−b in P, placed before c.
- **(C2)** Call a pair a≺b *free* when 2b−a ∉ P and 3b−2a ∉ P. At every node, all free pairs that split there must have b in the same child.
- Then: **P certified ⇔ both class-restricted words are certified (in their frames) and the root-level cross conditions hold.**

A list all of whose prefixes in a cofinal sequence are certified has no monotone 4-AP. This is Ho's mechanism. Proving k = 3 by this route amounts to an *extension lemma over ℤ*: every certified P extends to a certified P′ ∋ t. I could not prove this lemma, and the computations below give mixed evidence.
- SAT search (`extsat.py`) shows that the certified word (0,1,−1) has **no** certified extension containing 2 with values in [−45,45]. In contrast, (1,−1,0) extends to (1,−1,0,2,−2).
- Multi-stage SAT (`chain2.py`, with stage i ⊇ [−i,i] and stage i ∌ ±(i+1)) is satisfiable for 3 stages and **unsatisfiable for 4 stages** in windows [−28,28], [−36,36] and [−44,44].
- These are window-limited. Ho's own ℕ list needs 2623 before 8, so they are **not** evidence of impossibility.

### 3. Candidate constructions tested (all failed numerically)
- **(a) Naive transplant of Ho's recursion to ℤ** (`ho_z.py`, using either Ho's cover rule or a two-sided cover |odd| ≤ 2h+1). It has a monotone 4-AP already at (0,1,2,3). The base case breaks as soon as −1 is requested, because of Lemma 6. With the two-sided cover, a prefix of 370 elements contains 41 monotone 4-APs, of all sign patterns.
- **(b) Annular block layouts** B_n = {R_{n−1} < |x| ≤ R_n}, each block in a random binary order or its reverse (`blocks.py`). There are monotone 4-APs for every base tested. Examples: base 3 → (3,−1,−5,−9); base 5 → (3,−6,−15,−24). Lemma 4 proves failure for *every* layout of this kind with reasonable growth, whatever the base.
- **(c) Greedy prerequisite construction** (`greedy.py`). Element x is placed only when, for every placed pair a≺b with 2b−a = x, the element 3b−2a is already placed. This invariant is exactly "no monotone 4-AP ever". Targets are taken in the order 0, ±1, ±2, …, with blockers placed recursively. It reaches a **provably dead prefix** of length 264 (`greedy_dead_prefix.json`, verified independently by `deadcheck.py`). The placed pairs 164≺534 and 2014≺1644 force 1274 before 904 and 904 before 1274. Whichever is placed first completes (164,534,904,1274) or (2014,1644,1274,904). So no completion to a 4AP-free list of ℤ exists.
- **(d) Cycle-avoiding greedy** (`greedy2.py`, `greedy3.py`). This maintains acyclicity of the forced-precedence graph y→x (y = 3b−2a must precede x = 2b−a). That graph is finite, and its acyclicity is necessary for completability. `greedy2` stalls at 32 elements, covering only [−4,4]: its DFS re-requests 12 while 12 is still pending, which is *not* by itself a proof of deadness. `greedy3` places 8 elements covering [−3,3], then makes no further progress within 900 s on the next targets (±4, ±5). Its candidate-pool search keeps hitting cycle-closing edges. This is inconclusive, not a proof of deadness.

**Pattern of failure.** Every failure comes from a *two-sided reflection trap*: an element must be preceded by a reflection on the other side of an already-placed element. In ℕ such reflections fall below 0 and vanish; in ℤ they do not. The trap in (c) is the cleanest instance: an increasing and a decreasing 4-AP share their last two terms in opposite order.

## What was actually proved (precise)
Only Lemmas 2–6 below. Each is a statement about a *class of constructions*, not about #195 itself. None of them shows k = 4, and no construction for k = 3 was found.

## What blocks the rest
1. An extension lemma for certified words over ℤ: "every certified P extends to a certified P′ containing a prescribed t". This is Ho's Lemma 2 without nonnegativity. By Lemma 3, any such extension must keep re-centring the odd set and must place evens about twice as far out *before* the evens near the current scale. Ho's single block step P O E cannot do this. A multi-step (interleaved) step P O₁ v₁ O₂ v₂ … would need the odd frame to satisfy time-indexed symmetry constraints. I could not make these consistent with the frame's own certificate. Section 1 heuristic: with strict reflections at two consecutive levels, diam ≥ 2·span leads to a contradiction. **[GAP]**: escapes and changes of direction were not ruled out, so this is not a theorem.
2. The window-limited SAT evidence cannot be extended to Ho-scale extensions (thousands of elements).

## Useful lemmas (independently checkable, with proofs)

**Lemma 5 (frame decomposition of certificates).** Let P be a finite word of distinct integers. P is certified (Thompson Def. 3) iff all of the following hold:
- (a) P_even/2 and (P_odd−1)/2 are certified;
- (b) every alternating-parity 3-AP a≺b≺c in P has 2c−b ∈ P, placed before c;
- (c) all free pairs a≺b of opposite parity have b of the same parity.

*Proof.* A 3-AP or 4-AP with even difference lies in one class, and the class maps x↦x/2 and x↦(x−1)/2 preserve APs, order and freeness. For a pair a,b, c = 2b−a ≡ a and d = 3b−2a ≡ b (mod 2^{k+1}), where k = ν₂(b−a). So free same-class pairs prescribe preferences at nodes inside that class's subtree, and opposite-class pairs prescribe at the root only. Condition (C2) at a node therefore splits as stated. The prescription of a free pair (a,b) is "b's child first", since d ◁ c ⇔ b ◁ a by identity (1), which holds for every binary order. ∎

**Lemma 2 (defect of Ho's step over ℤ).** Use ◁ on ℤ (odds first). Let P be safe, let O (odd) and E (even) be new, with P_odd O and P_even E safe in their frames, and let Q = P O E. Then C(Q) has a monotone 4-AP iff configuration (I) or (II) of Section 1 occurs.

*Proof.* Same-parity APs are excluded by safety of the frames. Ho's arguments that c,d ∉ P, and that b ∉ P when c is odd, use only safety of P and "odds before evens" in the tail, so they hold verbatim in ℤ. In C(Q) the order is P, O, E, unused odds, unused evens.
- If c is even, then c ∈ E (an unused even has no odd after it), d is an unused odd, b ∈ P∪O, and a ∈ P is even. This is (I).
- If c is odd, then b ∈ E, c and d are unused, and a ∈ P∪O. This is (II).

Conversely, each configuration is a monotone 4-AP in C(Q). ∎

**Lemma 3 (single-even rigidity).** In Lemma 2's setting, assume C(Q) has no monotone 4-AP and U = P_odd ∪ O ≠ ∅. Let u₋ = min U, u₊ = max U and μ = (u₋+u₊)/2. Then for every v ∈ E:
- if v > μ, the even 3v−2u₋ is in P_even ∪ E;
- if v < μ, the even 3v−2u₊ is in P_even ∪ E.

Consequently:
- if max E > μ, then P_even contains an even ≥ 3·max E − 2u₋ > max E;
- if min E < μ, then P_even contains an even ≤ 3·min E − 2u₊.

So new evens beyond the range of previously placed evens can only be placed at v = μ.

*Proof.* Suppose v > μ. Then 2v−u₋ > u₊, so 2v−u₋ ∉ U, i.e. ∉ P∪O. Configuration (II) with a = u₋, b = v is then excluded only if 3v−2u₋ ∈ P∪E. The case v < μ is symmetric, using u₊.

For the consequence, take v = max E > μ. Then w = 3v−2u₋ satisfies w − v = 2(v−u₋) > 0, so w > max E, and hence w ∉ E, so w ∈ P_even. The case of min E is symmetric. ∎

**Lemma 4 (binary-ordered blocks fail).** Let a list of ℤ be a concatenation B₁B₂… of finite blocks. Suppose each block is listed in some binary order ◁_n or its reverse, and that 0 and 1 are listed before block B_{n−1}. Suppose also that B_{n−1} contains an even b with 2b−1, 3b−2 ∈ B_n and an odd b′ with 2b′, 3b′ ∈ B_n. Then the list has a monotone 4-AP.

This holds, for example, for annuli with R_{n−2} < R_{n−1}/2 − 1 and R_n ≥ 3R_{n−1}.

*Proof.* For any binary order, c ◁ d ⇔ a ◁ b on a 4-AP. Suppose the root of ◁_n puts odds first and B_n is listed increasingly. Then 1 ◁_n b, so 2b−1 comes before 3b−2, and (1, b, 2b−1, 3b−2) is monotone. The other three cases (evens first, and/or B_n reversed) use (0,b′,2b′,3b′) or (1,b,2b−1,3b−2) in the same way, choosing the pair whose root comparison matches the orientation of B_n. ∎

**Lemma 6 (fixed ◁ on ℤ: −1 is a dead start).** With the fixed tail ◁ on ℤ, the words (−1) and (0,−1) are safe but have no safe proper extension. Hence the naive transplant of Ho's base case cannot work.

*Proof.* −1 is the ◁-minimum, so the pair (−1,b) yields a monotone 4-AP in the completion unless 2b+1 is placed before b, or 3b+2 is placed. (If 2b+1 is placed after b, then 3b+2 must precede it.) Take b after −1 with |b| maximal. Then |2b+1| > |b| and |3b+2| > |b|, so neither can be after −1. The only element before −1 is possibly 0, and 0 ∉ {2b+1, 3b+2}. ∎

## Computational evidence
All code is in `problems/monotone-ap-permutations-of-z/compute/construction/`:
- `lib.py`: ◁ on ℤ, a monotone-4AP checker, and the completion-safety check.
- `ho_n.py`: Ho's construction for ℕ₀, reproduced.
- `ho_z.py`: naive ℤ transplant (fails).
- `cert.py`: certificate check (C1)/(C2).
- `extsat.py`, `dead.py`, `scratch.py`: SAT search for certified extensions in a window.
- `chainsat.py`, `chain2.py`: multi-stage chains.
- `blocks.py`: block layouts (fail).
- `greedy.py`, `deadcheck.py`, `greedy_dead_prefix.json`: greedy construction, with its dead prefix certified by a forced cycle.
- `greedy2.py`, `greedy3.py`: cycle-avoiding greedy.

| Experiment | Result |
|---|---|
| Ho ℕ₀ reproduction | 0,1,3,2,11,7,15,9,5,6,4,2063,… (matches paper); Ho prefix of 11 elements is *not* ℤ-certified: free pair (11,5) vs others conflict at node (1,1); witness in ℤ-completion (11,5,−1,−7) |
| Certified extension of (0,1,−1) to contain 2, window ±45 | UNSAT |
| From-scratch certified prefixes ⊇[−n,n] | trivial (reverse binary listings, Lemma 1) |
| 4-stage chain with exclusions, windows ±28,±36,±44 | UNSAT |
| Naive Ho→ℤ | 4-AP (0,1,2,3); 41 monotone 4-APs in 370-prefix |
| Block layouts, base 3 / 5 | 4-APs (3,−1,−5,−9) / (3,−6,−15,−24) |
| Greedy prerequisite | dead at length 264: forced cycle 904⇄1274 |
| Cycle-avoiding greedy | greedy2: stalls at 32 elements (cover [−4,4]); greedy3: 8 elements (cover [−3,3]), then no progress in 900 s |

No candidate reached a prefix of length 10⁴ while being 4AP-free and still completable. The block layouts (bases 3 and 5, lists of length >10⁵) are checked on prefixes of length 2·10⁴ and fail immediately. The runs for bases 20 and 100 were stopped before finishing; Lemma 4 covers them.
