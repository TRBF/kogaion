import Mathlib

/-!
# A twin-free graph that is not distance antimagic (Kamatchi–Arumugam conjecture is false)

## The conjecture (Kamatchi–Arumugam 2013; AimPL "Graph Theory: structural properties,
labelings, and connections to applications", Conjecture 1.45)

Given a graph `G`, label its vertices bijectively with `{1, 2, …, |V(G)|}` so that for distinct
vertices `u ≠ v` the sum of the labels on the (open) neighbours of `u` differs from the sum of
the labels on the neighbours of `v`.  Such a labeling is *distance antimagic*.
**Conjecture:** a graph is distance antimagic if and only if all its vertices have distinct
(open) neighbourhoods.

The "only if" direction is trivial.  The negation of the conjecture is therefore:
*there is a finite simple graph in which no two distinct vertices have the same open
neighbourhood (twin-free) and which admits no distance antimagic labeling.*

## What is proved here

`kamatchi_arumugam_conjecture_false` : there exist a finite type `V` and a simple graph `G`
on `V` such that
* `G` is connected (an extra property, so the counterexample also kills the connected version),
* `TwinFree G` : `∀ u v, G.neighborSet u = G.neighborSet v → u = v`,
* `¬ IsDistanceAntimagic G`, i.e. there is no `f : V → ℕ` which is a bijection
  `V → {1, …, |V|}` and whose neighbourhood-sum map `v ↦ ∑_{w ∈ N(v)} f w` is injective.

The witness is `G = S(K₆₀)`, the subdivision of the complete graph `K₆₀`
(60 branch vertices plus one vertex for each 2-subset `{x,y}`, adjacent exactly to `x` and `y`;
`|V| = 60 + C(60,2) = 1830`).

## Proof idea (all proved below, no external results assumed)

A distance antimagic labeling `f` of `S(K₆₀)` restricts to an injective `g : Fin 60 → [1,1830]`
whose pair sums `g x + g y` (`x ≠ y`) are pairwise distinct (a *weak Sidon set*), because the
neighbourhood sum of the subdivision vertex `{x,y}` is `g x + g y`.
Sort the values as `a 0 < a 1 < … < a 59`.  Consider the 339 "short" differences
`a (x+t) - a x`, `1 ≤ t ≤ 6`.  Two of them can only coincide when they come from a 3-term
progression, and a pair `(x, x+t)` is "bad" if `a x` is the middle of such a progression
starting below it; there are at most 60 bad pairs.  The ≥ 279 good differences are
distinct positive integers, so their sum is ≥ 279·280/2 = 39060, while telescoping shows the
total of all short differences is ≤ (1+2+…+6)(1830-1) = 38409.  Contradiction.
(This is a Lindström-type counting argument adapted to weak Sidon sets.)
-/

open Finset

namespace DistanceAntimagic

/-! ## Definitions (faithful encoding of the informal statement) -/

/-- Sum of the labels `f w` over the open neighbourhood `N(v) = {w | G.Adj v w}`. -/
noncomputable def nbrSum {V : Type*} [Fintype V] (G : SimpleGraph V) (f : V → ℕ) (v : V) : ℕ :=
  by classical exact ∑ w ∈ Finset.univ.filter (fun w => G.Adj v w), f w

/-- `f` is a distance antimagic labeling of `G`: `f` is a bijection from `V(G)` onto
`{1, …, |V(G)|}`, and distinct vertices have distinct neighbourhood label sums. -/
def IsDistanceAntimagicLabeling {V : Type*} [Fintype V] (G : SimpleGraph V) (f : V → ℕ) :
    Prop :=
  Set.BijOn f Set.univ (Set.Icc 1 (Fintype.card V)) ∧ Function.Injective (nbrSum G f)

/-- `G` is distance antimagic if it admits a distance antimagic labeling. -/
def IsDistanceAntimagic {V : Type*} [Fintype V] (G : SimpleGraph V) : Prop :=
  ∃ f : V → ℕ, IsDistanceAntimagicLabeling G f

/-- All vertices have distinct (open) neighbourhoods. -/
def TwinFree {V : Type*} (G : SimpleGraph V) : Prop :=
  ∀ u v : V, G.neighborSet u = G.neighborSet v → u = v

/-! ## The subdivision `S(Kₙ)` of the complete graph -/

/-- Vertices of `S(Kₙ)`: branch vertices `Fin n` and one vertex per 2-subset of `Fin n`. -/
abbrev SKV (n : ℕ) := Fin n ⊕ {s : Finset (Fin n) // s.card = 2}

/-- Adjacency of `S(Kₙ)`: a branch vertex `u` is adjacent to the subdivision vertex `s`
iff `u ∈ s`; there are no other edges. -/
def skAdj (n : ℕ) : SKV n → SKV n → Prop
  | .inl u, .inr s => u ∈ s.1
  | .inr s, .inl u => u ∈ s.1
  | _, _ => False

/-- The subdivision `S(Kₙ)` of the complete graph `Kₙ`. -/
def SK (n : ℕ) : SimpleGraph (SKV n) where
  Adj := skAdj n
  symm := ⟨by
    intro x y h
    cases x <;> cases y <;> simp_all [skAdj]⟩
  loopless := ⟨by
    intro x h
    cases x <;> simp_all [skAdj]⟩

@[simp] lemma SK_adj_inl_inr {n : ℕ} (u : Fin n) (s : {s : Finset (Fin n) // s.card = 2}) :
    (SK n).Adj (.inl u) (.inr s) ↔ u ∈ s.1 := Iff.rfl
@[simp] lemma SK_adj_inr_inl {n : ℕ} (u : Fin n) (s : {s : Finset (Fin n) // s.card = 2}) :
    (SK n).Adj (.inr s) (.inl u) ↔ u ∈ s.1 := Iff.rfl
@[simp] lemma SK_adj_inl_inl {n : ℕ} (u v : Fin n) : ¬ (SK n).Adj (.inl u) (.inl v) := id
@[simp] lemma SK_adj_inr_inr {n : ℕ} (s t : {s : Finset (Fin n) // s.card = 2}) :
    ¬ (SK n).Adj (.inr s) (.inr t) := id

lemma card_SKV60 : Fintype.card (SKV 60) = 1830 := by
  rw [Fintype.card_sum, Fintype.card_finset_len]
  simp [Nat.choose_two_right]

/-! ## Twin-freeness and connectedness of `S(Kₙ)` -/

lemma exists_ne_of_three {n : ℕ} (hn : 3 ≤ n) (u v : Fin n) : ∃ w : Fin n, w ≠ u ∧ w ≠ v := by
  by_contra h
  push Not at h
  have : (Finset.univ : Finset (Fin n)) ⊆ {u, v} := by
    intro w _
    by_cases hw : w = u
    · simp [hw]
    · simp [h w hw]
  have := Finset.card_le_card this
  simp only [Finset.card_univ, Fintype.card_fin] at this
  have := Finset.card_le_two (a := u) (b := v)
  omega

theorem twinFree_SK {n : ℕ} (hn : 3 ≤ n) : TwinFree (SK n) := by
  intro x y hxy
  have key : ∀ z, (SK n).Adj x z ↔ (SK n).Adj y z := by
    intro z
    rw [← SimpleGraph.mem_neighborSet, ← SimpleGraph.mem_neighborSet, hxy]
  -- every branch vertex `u` is adjacent to some subdivision vertex
  have hpair : ∀ u w : Fin n, w ≠ u → ({u, w} : Finset (Fin n)).card = 2 := by
    intro u w h
    rw [Finset.card_pair (Ne.symm h)]
  rcases x with u | s <;> rcases y with v | t
  · -- two branch vertices
    by_contra huv
    have huv' : u ≠ v := fun h => huv (by rw [h])
    obtain ⟨w, hwu, hwv⟩ := exists_ne_of_three hn u v
    have := (key (.inr ⟨{u, w}, hpair u w hwu⟩)).1 (by simp)
    simp at this
    rcases this with h | h
    · exact huv' h.symm
    · exact hwv h.symm
  · -- branch vs subdivision
    exfalso
    obtain ⟨w, hwu, -⟩ := exists_ne_of_three hn u u
    have := (key (.inr ⟨{u, w}, hpair u w hwu⟩)).1 (by simp)
    simp at this
  · exfalso
    obtain ⟨w, hwv, -⟩ := exists_ne_of_three hn v v
    have := (key (.inr ⟨{v, w}, hpair v w hwv⟩)).2 (by simp)
    simp at this
  · -- two subdivision vertices
    have : s.1 = t.1 := by
      ext z
      have := key (.inl z)
      simpa using this
    rw [Subtype.ext this]

theorem connected_SK {n : ℕ} (hn : 1 ≤ n) : (SK n).Connected := by
  have h0 : ∀ v : SKV n, (SK n).Reachable (.inl ⟨0, hn⟩) v := by
    have hb : ∀ u : Fin n, (SK n).Reachable (.inl ⟨0, hn⟩) (.inl u) := by
      intro u
      by_cases hu : u = ⟨0, hn⟩
      · rw [hu]
      · have hc : ({⟨0, hn⟩, u} : Finset (Fin n)).card = 2 := Finset.card_pair (Ne.symm hu)
        have a1 : (SK n).Adj (.inl ⟨0, hn⟩) (.inr ⟨_, hc⟩) := by simp
        have a2 : (SK n).Adj (.inr ⟨_, hc⟩) (.inl u) := by simp
        exact a1.reachable.trans a2.reachable
    rintro (u | s)
    · exact hb u
    · obtain ⟨x, y, -, hs⟩ := Finset.card_eq_two.1 s.2
      have a : (SK n).Adj (.inl x) (.inr s) := by simp [hs]
      exact (hb x).trans a.reachable
  exact (SimpleGraph.connected_iff _).2 ⟨fun u v => (h0 u).symm.trans (h0 v), ⟨.inl ⟨0, hn⟩⟩⟩

/-! ## A sum bound for finite sets of distinct positive integers -/

lemma card_mul_le_sum (S : Finset ℕ) (h0 : 0 ∉ S) : S.card * (S.card + 1) ≤ 2 * ∑ x ∈ S, x := by
  induction S using Finset.induction_on_max with
  | empty => simp
  | insert a s ha ih =>
    have has : a ∉ s := fun h => lt_irrefl a (ha a h)
    rw [Finset.card_insert_of_notMem has, Finset.sum_insert has]
    have h0' : 0 ∉ s := fun h => h0 (Finset.mem_insert_of_mem h)
    have hcard : s.card ≤ a - 1 := by
      have hsub : s ⊆ Finset.Icc 1 (a - 1) := by
        intro x hx
        have h1 := ha x hx
        have h2 : x ≠ 0 := fun h => h0' (h ▸ hx)
        simp only [Finset.mem_Icc]
        omega
      simpa using Finset.card_le_card hsub
    have ha0 : a ≠ 0 := fun h => h0 (h ▸ Finset.mem_insert_self a s)
    have := ih h0'
    have hc : s.card + 1 ≤ a := by omega
    nlinarith

/-! ## The weak Sidon bound: no weak Sidon set of size 60 inside `[1, 1860]` -/

/-- Telescoping bound for short differences. -/
lemma telescope (a : ℕ → ℕ) (N t : ℕ) (ht : t ≤ 60)
    (hmono : ∀ i j, i < j → j < 60 → a i < a j)
    (hpos : ∀ i < 60, 1 ≤ a i) (hle : ∀ i < 60, a i ≤ N) :
    ∑ x ∈ range (60 - t), (a (t + x) - a x) ≤ t * (N - 1) := by
  have hs1 := Finset.sum_range_add a (60 - t) t
  have hs2 := Finset.sum_range_add a t (60 - t)
  have e : 60 - t + t = t + (60 - t) := by omega
  rw [e] at hs1
  rw [Finset.sum_tsub_distrib]
  swap
  · intro x hx
    simp only [Finset.mem_range] at hx
    rcases Nat.eq_zero_or_pos t with h | h
    · subst h; simp
    · exact (hmono x (t + x) (by omega) (by omega)).le
  have hA : ∑ x ∈ range t, a (60 - t + x) ≤ t * N := by
    calc ∑ x ∈ range t, a (60 - t + x) ≤ ∑ _x ∈ range t, N := by
          apply Finset.sum_le_sum
          intro x hx
          simp only [Finset.mem_range] at hx
          exact hle _ (by omega)
      _ = t * N := by simp
  have hB : t ≤ ∑ x ∈ range t, a x := by
    calc t = ∑ _x ∈ range t, 1 := by simp
      _ ≤ ∑ x ∈ range t, a x := by
          apply Finset.sum_le_sum
          intro x hx
          simp only [Finset.mem_range] at hx
          exact hpos _ (by omega)
  rw [Nat.mul_sub_one]
  omega

theorem weakSidon_bound (a : ℕ → ℕ) (N : ℕ) (hN : N ≤ 1860)
    (hmono : ∀ i j, i < j → j < 60 → a i < a j)
    (hpos : ∀ i < 60, 1 ≤ a i) (hle : ∀ i < 60, a i ≤ N)
    (hsid : ∀ x y x' y', x < 60 → y < 60 → x' < 60 → y' < 60 → x ≠ y → x' ≠ y' →
      a x + a y = a x' + a y' → (x = x' ∧ y = y') ∨ (x = y' ∧ y = x')) : False := by
  classical
  -- pairs `⟨t, x⟩` encode the index pair `(x, x + t)`, `1 ≤ t ≤ 6`, `x + t < 60`
  set P : Finset (Σ _ : ℕ, ℕ) := (Icc 1 6).sigma (fun t => range (60 - t)) with hPdef
  set d : (Σ _ : ℕ, ℕ) → ℕ := fun p => a (p.1 + p.2) - a p.2 with hd
  set bad : (Σ _ : ℕ, ℕ) → Prop :=
    fun p => ∃ l ∈ range p.2, a l + a (p.1 + p.2) = 2 * a p.2 with hbad
  set G := P.filter (fun p => ¬ bad p) with hG
  set B := P.filter bad with hB
  have memP : ∀ t x, (⟨t, x⟩ : Σ _ : ℕ, ℕ) ∈ P ↔ 1 ≤ t ∧ t ≤ 6 ∧ x < 60 - t := by
    intro t x
    simp [P, Finset.mem_sigma]
    omega
  have hPcard : P.card = 339 := by
    rw [hPdef, Finset.card_sigma]
    simp only [Finset.card_range]
    decide
  -- at most 60 bad pairs
  have hBcard : B.card ≤ 60 := by
    have := Finset.card_le_card_of_injOn (s := B) (t := range 60) (fun p => p.2) ?_ ?_
    · simpa using this
    · rintro ⟨t, x⟩ hp
      simp only [hB, Finset.coe_filter, Set.mem_ofPred_eq] at hp
      have := (memP t x).1 hp.1
      simp only [Finset.coe_range, Set.mem_Iio]
      omega
    · rintro ⟨t, x⟩ hp ⟨t', x'⟩ hq hpq
      simp only [hB, Finset.coe_filter, Set.mem_ofPred_eq] at hp hq
      simp only at hpq
      subst hpq
      obtain ⟨hpP, l, hl, hlp⟩ := hp
      obtain ⟨hqP, l', hl', hlq⟩ := hq
      have h1 := (memP t x).1 hpP
      have h2 := (memP t' x).1 hqP
      simp only [Finset.mem_range] at hl hl'
      rcases hsid l (t + x) l' (t' + x) (by omega) (by omega) (by omega) (by omega)
        (by omega) (by omega) (by simp only at hlp hlq; omega) with h | h
      · have : t = t' := by omega
        subst this; rfl
      · omega
  have hGB : G.card + B.card = P.card := by
    rw [add_comm]
    exact Finset.card_filter_add_card_filter_not _
  -- differences of good pairs are pairwise distinct
  have hdinj : Set.InjOn d G := by
    rintro ⟨t, x⟩ hp ⟨t', x'⟩ hq hpq
    simp only [hG, Finset.coe_filter, Set.mem_ofPred_eq] at hp hq
    obtain ⟨hpP, hpb⟩ := hp
    obtain ⟨hqP, hqb⟩ := hq
    have h1 := (memP t x).1 hpP
    have h2 := (memP t' x').1 hqP
    simp only [hd] at hpq
    have m1 := hmono x (t + x) (by omega) (by omega)
    have m2 := hmono x' (t' + x') (by omega) (by omega)
    have heq : a x' + a (t + x) = a x + a (t' + x') := by omega
    by_cases c1 : x' = t + x
    · exfalso
      apply hqb
      refine ⟨x, by simp only [Finset.mem_range]; omega, ?_⟩
      simp only
      rw [c1] at heq ⊢
      omega
    by_cases c2 : x = t' + x'
    · exfalso
      apply hpb
      refine ⟨x', by simp only [Finset.mem_range]; omega, ?_⟩
      simp only
      rw [c2] at heq ⊢
      omega
    rcases hsid x' (t + x) x (t' + x') (by omega) (by omega) (by omega) (by omega)
      c1 c2 heq with h | h
    · have hx : x = x' := h.1.symm
      have ht : t = t' := by omega
      subst hx; subst ht; rfl
    · omega
  have hd0 : 0 ∉ G.image d := by
    simp only [Finset.mem_image, not_exists, not_and]
    rintro ⟨t, x⟩ hp h0
    simp only [hG, Finset.mem_filter] at hp
    have h1 := (memP t x).1 hp.1
    have := hmono x (t + x) (by omega) (by omega)
    simp only [hd] at h0
    omega
  have h1 := card_mul_le_sum (G.image d) hd0
  rw [Finset.card_image_of_injOn hdinj, Finset.sum_image hdinj] at h1
  have h2 : ∑ p ∈ G, d p ≤ ∑ p ∈ P, d p := Finset.sum_le_sum_of_subset (Finset.filter_subset _ _)
  have h3 : ∑ p ∈ P, d p ≤ ∑ t ∈ Icc 1 6, t * (N - 1) := by
    rw [hPdef, Finset.sum_sigma]
    apply Finset.sum_le_sum
    intro t ht
    simp only [Finset.mem_Icc] at ht
    exact telescope a N t (by omega) hmono hpos hle
  have h4 : ∑ t ∈ Icc 1 6, t * (N - 1) = 21 * (N - 1) := by
    rw [← Finset.sum_mul]
    rfl
  have hGc : 279 ≤ G.card := by omega
  have h5 : 279 * 280 ≤ G.card * (G.card + 1) := Nat.mul_le_mul hGc (by omega)
  omega

/-! ## Transfer: a distance antimagic labeling of `S(K₆₀)` gives a weak Sidon set -/

lemma nbrSum_pair {n : ℕ} (f : SKV n → ℕ) (x y : Fin n) (hxy : x ≠ y)
    (hc : ({x, y} : Finset (Fin n)).card = 2) :
    nbrSum (SK n) f (.inr ⟨{x, y}, hc⟩) = f (.inl x) + f (.inl y) := by
  classical
  unfold nbrSum
  have : (Finset.univ.filter (fun w => (SK n).Adj (.inr ⟨{x, y}, hc⟩) w)) =
      ({.inl x, .inl y} : Finset (SKV n)) := by
    ext w
    rcases w with u | s
    · simp
    · simp
  convert (congrArg (fun S => ∑ w ∈ S, f w) this).trans
    (Finset.sum_pair (f := f) (by simpa using hxy)) using 3

theorem not_distanceAntimagic_SK60 : ¬ IsDistanceAntimagic (SK 60) := by
  classical
  rintro ⟨f, hbij, hinj⟩
  set g : Fin 60 → ℕ := fun x => f (.inl x) with hg
  have hginj : Function.Injective g := by
    intro x y h
    have := hbij.injOn (Set.mem_univ (Sum.inl x : SKV 60)) (Set.mem_univ _) h
    simpa using this
  have hgr : ∀ x, 1 ≤ g x ∧ g x ≤ 1830 := by
    intro x
    have := hbij.mapsTo (Set.mem_univ (Sum.inl x : SKV 60))
    rw [card_SKV60] at this
    exact this
  -- `g` is a weak Sidon labeling
  have hgsid : ∀ x y x' y' : Fin 60, x ≠ y → x' ≠ y' → g x + g y = g x' + g y' →
      (x = x' ∧ y = y') ∨ (x = y' ∧ y = x') := by
    intro x y x' y' hxy hxy' hs
    have hc := Finset.card_pair hxy
    have hc' := Finset.card_pair hxy'
    have := hinj (a₁ := .inr ⟨{x, y}, hc⟩) (a₂ := .inr ⟨{x', y'}, hc'⟩)
      (by rw [nbrSum_pair f x y hxy hc, nbrSum_pair f x' y' hxy' hc']; exact hs)
    simp only [Sum.inr.injEq, Subtype.mk.injEq] at this
    have hx : x ∈ ({x', y'} : Finset (Fin 60)) := this ▸ (by simp)
    have hy : y ∈ ({x', y'} : Finset (Fin 60)) := this ▸ (by simp)
    simp only [Finset.mem_insert, Finset.mem_singleton] at hx hy
    rcases hx with hx | hx <;> rcases hy with hy | hy
    · exact absurd (hx.trans hy.symm) hxy
    · exact Or.inl ⟨hx, hy⟩
    · exact Or.inr ⟨hx, hy⟩
    · exact absurd (hx.trans hy.symm) hxy
  -- sort the 60 labels
  set s := Finset.univ.image g with hs
  have hscard : s.card = 60 := by
    rw [hs, Finset.card_image_of_injective _ hginj, Finset.card_univ, Fintype.card_fin]
  set e := s.orderEmbOfFin hscard with he
  set a : ℕ → ℕ := fun i => if h : i < 60 then e ⟨i, h⟩ else 0 with ha
  have ha_mem : ∀ i (h : i < 60), ∃ x, g x = a i := by
    intro i h
    have hm : e ⟨i, h⟩ ∈ Finset.univ.image g := Finset.orderEmbOfFin_mem s hscard ⟨i, h⟩
    obtain ⟨x, -, hx⟩ := Finset.mem_image.1 hm
    exact ⟨x, by simp only [ha, h, ↓reduceDIte]; exact hx⟩
  have hmono : ∀ i j, i < j → j < 60 → a i < a j := by
    intro i j hij hj
    simp only [ha, hj, lt_trans hij hj, ↓reduceDIte]
    exact e.strictMono (Fin.mk_lt_mk.2 hij)
  have hainj : ∀ i j, i < 60 → j < 60 → a i = a j → i = j := by
    intro i j hi hj h
    rcases lt_trichotomy i j with c | c | c
    · exact absurd h (hmono i j c hj).ne
    · exact c
    · exact absurd h (hmono j i c hi).ne'
  apply weakSidon_bound a 1830 (by norm_num) hmono
  · intro i hi
    obtain ⟨x, hx⟩ := ha_mem i hi
    rw [← hx]; exact (hgr x).1
  · intro i hi
    obtain ⟨x, hx⟩ := ha_mem i hi
    rw [← hx]; exact (hgr x).2
  · intro i j i' j' hi hj hi' hj' hij hij' hsum
    obtain ⟨x, hx⟩ := ha_mem i hi
    obtain ⟨y, hy⟩ := ha_mem j hj
    obtain ⟨x', hx'⟩ := ha_mem i' hi'
    obtain ⟨y', hy'⟩ := ha_mem j' hj'
    have hxy : x ≠ y := by
      rintro rfl
      exact hij (hainj i j hi hj (hx.symm.trans hy))
    have hxy' : x' ≠ y' := by
      rintro rfl
      exact hij' (hainj i' j' hi' hj' (hx'.symm.trans hy'))
    rcases hgsid x y x' y' hxy hxy' (by rw [hx, hy, hx', hy']; exact hsum) with h | h
    · obtain ⟨rfl, rfl⟩ := h
      exact Or.inl ⟨hainj i i' hi hi' (hx.symm.trans hx'),
        hainj j j' hj hj' (hy.symm.trans hy')⟩
    · obtain ⟨rfl, rfl⟩ := h
      exact Or.inr ⟨hainj i j' hi hj' (hx.symm.trans hy'),
        hainj j i' hj hi' (hy.symm.trans hx')⟩

/-! ## Main theorem: the negation of the Kamatchi–Arumugam conjecture -/

/-- **The Kamatchi–Arumugam conjecture is false.**  There is a finite, connected simple graph
in which all vertices have distinct open neighbourhoods, but which has no distance antimagic
labeling.  Witness: `S(K₆₀)`, the subdivision of `K₆₀` (1830 vertices). -/
theorem kamatchi_arumugam_conjecture_false :
    ∃ (V : Type) (_ : Fintype V) (G : SimpleGraph V),
      G.Connected ∧ TwinFree G ∧ ¬ IsDistanceAntimagic G :=
  ⟨SKV 60, inferInstance, SK 60, connected_SK (by norm_num), twinFree_SK (by norm_num),
    not_distanceAntimagic_SK60⟩

end DistanceAntimagic
