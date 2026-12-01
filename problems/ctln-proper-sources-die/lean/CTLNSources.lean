import Mathlib

/-!
# Proper sources of CTLNs die
Curto–Morrison arXiv:2301.12638, Open Question 13; Morrison–Curto arXiv:1804.01487, Conjecture 2
(first clause); Lienkaemper arXiv:2209.07583, Conjecture 10.2 (proper-source form).

* `G l i`  : there is an edge `l → i`.
* `W G ε δ`: CTLN weight matrix (`0` on the diagonal, `-1+ε` if `l → i`, `-1-δ` otherwise).
* `IsTrajectory`: `x` solves `xᵢ' = -xᵢ + [∑ Wᵢₗ xₗ + θ]₊` on `[0,∞)` (one-sided at `0`).
* proper source `j`: no incoming edge, and some edge `j → k`, `k ≠ j`.
-/
open Set Filter Topology
namespace CTLN
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

open Classical in
/-- CTLN weights. -/
noncomputable def W (G : ι → ι → Prop) (ε δ : ℝ) (i l : ι) : ℝ :=
  if i = l then 0 else if G l i then -1 + ε else -1 - δ

/-- Input to neuron `i`. -/
noncomputable def y (G : ι → ι → Prop) (ε δ θ : ℝ) (x : ι → ℝ) (i : ι) : ℝ :=
  ∑ l, W G ε δ i l * x l + θ

def IsTrajectory (G : ι → ι → Prop) (ε δ θ : ℝ) (x : ℝ → ι → ℝ) : Prop :=
  ∀ t, 0 ≤ t → ∀ i,
    HasDerivWithinAt (fun s => x s i) (-x t i + max (y G ε δ θ (x t) i) 0) (Ici 0) t

/-- `u' ≥ b - c u` on `[a,∞)` gives the exponential lower bound. -/
lemma lower_exp {u u' : ℝ → ℝ} {a b c : ℝ} (hc : 0 < c)
    (hcont : ContinuousOn u (Ici a)) (hd : ∀ t, a < t → HasDerivAt u (u' t) t)
    (h : ∀ t, a < t → b - c * u t ≤ u' t) {t : ℝ} (ht : a ≤ t) :
    b / c + (u a - b / c) * Real.exp (-c * (t - a)) ≤ u t := by
  set g : ℝ → ℝ := fun s => (u s - b / c) * Real.exp (c * (s - a)) with hg
  have hgd : ∀ s, a < s → HasDerivAt g
      (u' s * Real.exp (c * (s - a)) + (u s - b / c) * (Real.exp (c * (s - a)) * c)) s := by
    intro s hs
    have h1 : HasDerivAt (fun s : ℝ => c * (s - a)) c s := by
      simpa using ((hasDerivAt_id s).sub_const a).const_mul c
    exact ((hd s hs).sub_const (b / c)).mul h1.exp
  have hmono : MonotoneOn g (Ici a) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ici a)
    · exact (hcont.sub continuousOn_const).mul (by fun_prop)
    · intro s hs
      rw [interior_Ici] at hs
      exact (hgd s hs).differentiableAt.differentiableWithinAt
    · intro s hs
      rw [interior_Ici] at hs
      rw [(hgd s hs).deriv]
      have e : 0 < Real.exp (c * (s - a)) := Real.exp_pos _
      have h2 := h s hs
      have h3 : c * (b / c) = b := by field_simp
      have : u' s * Real.exp (c * (s - a)) + (u s - b / c) * (Real.exp (c * (s - a)) * c)
          = (u' s - (b - c * u s)) * Real.exp (c * (s - a)) := by
        linear_combination (-Real.exp (c * (s - a))) * h3
      rw [this]
      exact mul_nonneg (by linarith) e.le
  have h4 := hmono (mem_Ici.2 le_rfl) (mem_Ici.2 ht) ht
  simp only [hg, sub_self, mul_zero, Real.exp_zero, mul_one] at h4
  have e : 0 < Real.exp (-c * (t - a)) := Real.exp_pos _
  have h5 : Real.exp (c * (t - a)) * Real.exp (-c * (t - a)) = 1 := by
    rw [← Real.exp_add]; simp
  have h6 := mul_le_mul_of_nonneg_right h4 e.le
  rw [mul_assoc, h5] at h6
  linarith

/-- Pointwise estimate for the logarithmic derivative of `a/b` when the source is driven. -/
lemma ratio_est {a b yj yk δ ε η M : ℝ} (hδ : 0 < δ) (hε : 0 < ε) (hε1 : ε < 1)
    (hη : 0 < η) (ha : η < a) (haM : a ≤ M) (hb : 0 < b)
    (hr : a ≤ (1 + (δ + ε) / 2) * b) (hyj : yj ≤ (1 + δ) * (a - η)) (hpos : 0 < yj)
    (hyk : yj + (1 + δ) * b - (1 - ε) * a ≤ yk) :
    yj / a - max yk 0 / b ≤ - min ((δ + ε) / 2) ((1 + δ) * (η / M)) := by
  have ha0 : 0 < a := hη.trans ha
  have hM : 0 < M := ha0.trans_le haM
  obtain ⟨s, hs⟩ : ∃ s, s = yj / a := ⟨_, rfl⟩
  obtain ⟨r, hrr⟩ : ∃ r, r = a / b := ⟨_, rfl⟩
  have hs0 : 0 < s := hs ▸ div_pos hpos ha0
  have hr0 : 0 < r := hrr ▸ div_pos ha0 hb
  have hr1 : r ≤ 1 + (δ + ε) / 2 := by rw [hrr, div_le_iff₀ hb]; exact hr
  have hk : s * r + (1 + δ) - (1 - ε) * r ≤ max yk 0 / b := by
    rw [le_div_iff₀ hb]
    have : (s * r + (1 + δ) - (1 - ε) * r) * b = yj + (1 + δ) * b - (1 - ε) * a := by
      rw [hs, hrr]; field_simp
    rw [this]; exact hyk.trans (le_max_left _ _)
  have hsle : s ≤ (1 + δ) * (1 - η / M) := by
    rw [hs, div_le_iff₀ ha0]
    have h1 : η / M * a ≤ η := by
      rw [div_mul_eq_mul_div, div_le_iff₀ hM]; exact mul_le_mul_of_nonneg_left haM hη.le
    nlinarith
  rw [← hs]
  have hκ : 0 < η / M := div_pos hη hM
  have m1 := min_le_left ((δ + ε) / 2) ((1 + δ) * (η / M))
  have m2 := min_le_right ((δ + ε) / 2) ((1 + δ) * (η / M))
  generalize min ((δ + ε) / 2) ((1 + δ) * (η / M)) = m at m1 m2 ⊢
  generalize η / M = κ at *
  rcases le_or_gt r 1 with h | h
  · have h1 := mul_le_mul_of_nonneg_right hsle (sub_nonneg.2 h)
    have h2 := mul_le_mul_of_nonneg_right m1 hr0.le
    have h3 := mul_le_mul_of_nonneg_right m2 (sub_nonneg.2 h)
    have h4 : 0 ≤ (δ + ε) * r := by positivity
    nlinarith
  · have h1 : s * (1 - r) ≤ 0 := mul_nonpos_of_nonneg_of_nonpos hs0.le (by linarith)
    have h2 : (1 - ε) * r ≤ (1 - ε) * (1 + (δ + ε) / 2) :=
      mul_le_mul_of_nonneg_left hr1 (by linarith)
    have h3 : 0 ≤ ε * ((δ + ε) / 2) := by positivity
    nlinarith

section
variable {G : ι → ι → Prop} {ε δ θ : ℝ} {x : ℝ → ι → ℝ}

lemma W_ge (hδ : 0 < δ) (hε : 0 < ε) (i l : ι) : -(1 + δ) ≤ W G ε δ i l := by
  unfold W; split_ifs <;> linarith

lemma W_nonpos (hδ : 0 < δ) (hε1 : ε < 1) (i l : ι) : W G ε δ i l ≤ 0 := by
  unfold W; split_ifs <;> linarith

lemma y_ge (hδ : 0 < δ) (hε : 0 < ε) (v : ι → ℝ) (hv : ∀ i, 0 ≤ v i) (i : ι) :
    θ - (1 + δ) * ((∑ l, v l) - v i) ≤ y G ε δ θ v i := by
  have h : ∑ l, (if l = i then 0 else -(1 + δ) * v l) ≤ ∑ l, W G ε δ i l * v l := by
    apply Finset.sum_le_sum
    intro l _
    split_ifs with hl
    · subst hl; simp [W]
    · exact mul_le_mul_of_nonneg_right (W_ge hδ hε i l) (hv l)
  have h2 : ∑ l, (if l = i then 0 else -(1 + δ) * v l) = -(1 + δ) * ((∑ l, v l) - v i) := by
    have : ∀ l, (if l = i then 0 else -(1 + δ) * v l)
        = -(1 + δ) * v l - (if l = i then -(1 + δ) * v l else 0) := by
      intro l; split_ifs <;> simp
    simp_rw [this, Finset.sum_sub_distrib, ← Finset.mul_sum]
    simp; ring
  unfold y; linarith

lemma y_source {j : ι} (hj : ∀ i, ¬ G i j) (v : ι → ℝ) :
    y G ε δ θ v j = θ - (1 + δ) * ((∑ l, v l) - v j) := by
  have : ∀ l, W G ε δ j l * v l = -(1 + δ) * v l - (if l = j then -(1 + δ) * v l else 0) := by
    intro l
    by_cases hl : l = j
    · subst hl; simp [W]
    · have : j ≠ l := fun h => hl h.symm
      have hW : W G ε δ j l = -(1 + δ) := by simp [W, this, hj l]; ring
      rw [hW, ite_eq_right hl, sub_zero]
  unfold y
  simp_rw [this, Finset.sum_sub_distrib, ← Finset.mul_sum]
  simp; ring

lemma y_dom (hδ : 0 < δ) (hε : 0 < ε) {j k : ι} (hj : ∀ i, ¬ G i j) (hjk : G j k) (hne : k ≠ j)
    (v : ι → ℝ) (hv : ∀ i, 0 ≤ v i) :
    y G ε δ θ v j + (1 + δ) * v k - (1 - ε) * v j ≤ y G ε δ θ v k := by
  have key : ∀ l, W G ε δ j l * v l + (if l = k then (1 + δ) * v l else 0)
      + (if l = j then -(1 - ε) * v l else 0) ≤ W G ε δ k l * v l := by
    intro l
    by_cases h1 : l = j
    · subst h1
      simp [W, hne, hne.symm, hjk]; linarith
    · by_cases h2 : l = k
      · subst h2
        simp [W, h1, Ne.symm h1, hj l]; linarith
      · have h3 := mul_le_mul_of_nonneg_right (W_ge (G := G) hδ hε k l) (hv l)
        have h4 : W G ε δ j l = -(1 + δ) := by
          simp [W, Ne.symm h1, hj l]; ring
        simp only [h1, h2, ite_false, add_zero, h4]; exact h3
  have h := Finset.sum_le_sum (fun l (_ : l ∈ Finset.univ) => key l)
  simp only [Finset.sum_add_distrib, Finset.sum_ite_eq', Finset.mem_univ, ite_true] at h
  unfold y; linarith

/-- **Proper sources die.** Any CTLN, any parameters `θ, δ > 0`, `0 < ε < 1` (which contains the
legal range `ε < δ/(1+δ)`), any trajectory with nonnegative initial state. -/
theorem proper_source_dies (hθ : 0 < θ) (hδ : 0 < δ) (hε : 0 < ε) (hε1 : ε < 1)
    {j k : ι} (hj : ∀ i, ¬ G i j) (hjk : G j k) (hne : k ≠ j)
    (hx : IsTrajectory G ε δ θ x) (h0 : ∀ i, 0 ≤ x 0 i) :
    Tendsto (fun t => x t j) atTop (𝓝 0) := by
  -- derivatives and continuity
  have hD : ∀ i t, 0 < t →
      HasDerivAt (fun s => x s i) (-x t i + max (y G ε δ θ (x t) i) 0) t := fun i t ht =>
    (hx t ht.le i).hasDerivAt (Ici_mem_nhds ht)
  have hC : ∀ i, ContinuousOn (fun s => x s i) (Ici 0) := fun i t ht =>
    (hx t ht i).continuousWithinAt
  -- nonnegativity
  have hnn : ∀ t, 0 ≤ t → ∀ i, 0 ≤ x t i := by
    intro t ht i
    have := lower_exp (b := 0) (c := 1) one_pos (hC i) (hD i)
      (fun s _ => by have := le_max_right (y G ε δ θ (x s) i) 0; linarith) ht
    have e := Real.exp_pos (-1 * (t - 0))
    have : 0 ≤ (x 0 i) * Real.exp (-1 * (t - 0)) := mul_nonneg (h0 i) e.le
    simp only [zero_div, sub_zero, zero_add] at *
    linarith
  have hyθ : ∀ t, 0 ≤ t → ∀ i, y G ε δ θ (x t) i ≤ θ := by
    intro t ht i
    have : ∑ l, W G ε δ i l * x t l ≤ 0 := Finset.sum_nonpos fun l _ =>
      mul_nonpos_of_nonpos_of_nonneg (W_nonpos hδ hε1 i l) (hnn t ht l)
    unfold y; linarith
  -- upper bound
  obtain ⟨M, hMθ, hM⟩ : ∃ M, θ ≤ M ∧ ∀ t, 0 ≤ t → ∀ i, x t i ≤ M := by
    refine ⟨θ + ∑ i, x 0 i, ?_, ?_⟩
    · have := Finset.sum_nonneg fun i (_ : i ∈ Finset.univ) => h0 i
      linarith
    · intro t ht i
      have h1 := lower_exp (u := fun s => -x s i)
        (u' := fun s => -(-x s i + max (y G ε δ θ (x s) i) 0)) (b := -θ) (c := 1) one_pos
        (hC i).neg (fun s hs => (hD i s hs).neg)
        (fun s hs => by
          have : max (y G ε δ θ (x s) i) 0 ≤ θ := max_le (hyθ s hs.le i) hθ.le
          linarith) ht
      have h2 : x 0 i ≤ ∑ i, x 0 i :=
        Finset.single_le_sum (fun i _ => h0 i) (Finset.mem_univ i)
      have e0 := Real.exp_pos (-1 * (t - 0))
      have e1 : Real.exp (-1 * (t - 0)) ≤ 1 := Real.exp_le_one_iff.2 (by linarith)
      have h3 : x 0 i * Real.exp (-1 * (t - 0)) ≤ x 0 i :=
        mul_le_of_le_one_right (h0 i) e1
      have h4 : 0 ≤ θ * Real.exp (-1 * (t - 0)) := by positivity
      simp only [div_one] at h1
      nlinarith
  have hMpos : 0 < M := hθ.trans_le hMθ
  -- total activity: `S ≥ θ/(1+δ) + η` eventually
  obtain ⟨η, T, hη, hT, hS⟩ : ∃ η T : ℝ, 0 < η ∧ 0 < T ∧
      ∀ t, T ≤ t → θ / (1 + δ) + η ≤ ∑ i, x t i := by
    have hn : (1 : ℝ) ≤ Fintype.card ι := by
      exact_mod_cast Fintype.card_pos_iff.2 ⟨j⟩
    set n : ℝ := ((Fintype.card ι : ℕ) : ℝ) with hndef
    set c := n * (1 + δ) - δ with hc
    have hcpos : 0 < c := by nlinarith
    have hSc : ContinuousOn (fun s => ∑ i, x s i) (Ici 0) :=
      by fun_prop (disch := assumption)
    have hSd : ∀ t, 0 < t → HasDerivAt (fun s => ∑ i, x s i)
        (∑ i, (-x t i + max (y G ε δ θ (x t) i) 0)) t := fun t ht =>
      HasDerivAt.fun_sum fun i _ => hD i t ht
    have hSi : ∀ t, 0 < t → n * θ - c * (∑ i, x t i)
        ≤ ∑ i, (-x t i + max (y G ε δ θ (x t) i) 0) := by
      intro t ht
      have h1 : ∑ i, (-x t i + (θ - (1 + δ) * ((∑ l, x t l) - x t i)))
          ≤ ∑ i, (-x t i + max (y G ε δ θ (x t) i) 0) := by
        apply Finset.sum_le_sum
        intro i _
        have := (y_ge (G := G) (θ := θ) hδ hε (x t) (hnn t ht.le) i).trans (le_max_left _ 0)
        linarith
      have h2 : ∑ i, (-x t i + (θ - (1 + δ) * ((∑ l, x t l) - x t i)))
          = n * θ - c * (∑ i, x t i) := by
        have : ∀ i, (-x t i + (θ - (1 + δ) * ((∑ l, x t l) - x t i)))
            = δ * x t i + (θ - (1 + δ) * ∑ l, x t l) := fun i => by ring
        simp_rw [this, Finset.sum_add_distrib, ← Finset.mul_sum]
        simp only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, ← hndef, hc]
        ring
      linarith
    have hlow := fun t (ht : (0:ℝ) ≤ t) => lower_exp hcpos hSc hSd hSi ht
    have hgap : θ / (1 + δ) < n * θ / c := by
      rw [div_lt_div_iff₀ (by linarith) hcpos]
      have : 0 < θ * δ := by positivity
      simp only [hc]; nlinarith
    set g := n * θ / c - θ / (1 + δ) with hg
    have hgp : 0 < g := by linarith
    have hlim : Tendsto (fun t : ℝ => n * θ / c + ((∑ i, x 0 i) - n * θ / c) *
        Real.exp (-c * (t - 0))) atTop (𝓝 (n * θ / c + ((∑ i, x 0 i) - n * θ / c) * 0)) := by
      apply Tendsto.const_add
      apply Tendsto.const_mul
      apply Real.tendsto_exp_atBot.comp
      simp only [sub_zero]
      exact tendsto_id.const_mul_atTop_of_neg (by linarith)
    have hev := hlim.eventually (lt_mem_nhds
      (show θ / (1 + δ) + g / 2 < n * θ / c + ((∑ i, x 0 i) - n * θ / c) * 0 by
        simp only [mul_zero, add_zero]; linarith))
    obtain ⟨T, hT⟩ := eventually_atTop.1 hev
    refine ⟨g / 2, max T 1, by linarith, by positivity, fun t ht => ?_⟩
    have ht0 : 0 ≤ t := le_trans (by positivity) ht
    exact (hT t (le_trans (le_max_left _ _) ht)).le.trans (hlow t ht0)
  have hyj : ∀ t, T ≤ t → y G ε δ θ (x t) j ≤ (1 + δ) * (x t j - η) := by
    intro t ht
    rw [y_source hj]
    have h1 := hS t ht
    have h2 : (1 + δ) * (θ / (1 + δ)) = θ := by field_simp
    nlinarith [mul_le_mul_of_nonneg_left h1 (show (0:ℝ) ≤ 1 + δ by linarith)]
  by_cases hcase : ∃ t0, T ≤ t0 ∧ x t0 j ≤ η
  · -- trapped below the threshold: exponential decay
    obtain ⟨t0, ht0, hle⟩ := hcase
    have ht0p : 0 < t0 := hT.trans_le ht0
    have hcont0 : ContinuousOn (fun s => x s j) (Ici t0) :=
      (hC j).mono (Ici_subset_Ici.2 ht0p.le)
    have hinv : ∀ t, t0 ≤ t → x t j ≤ η := by
      intro t ht
      have := image_le_of_deriv_right_lt_deriv_boundary (f := fun s => x s j)
        (f' := fun s => -x s j + max (y G ε δ θ (x s) j) 0) (a := t0) (b := t)
        (B := fun _ => η) (B' := fun _ => 0)
        (hcont0.mono Icc_subset_Ici_self)
        (fun s hs => (hD j s (ht0p.trans_le hs.1)).hasDerivWithinAt) hle
        (fun s => hasDerivAt_const s η)
        (fun s hs he => by
          have h1 := hyj s (ht0.trans hs.1)
          have he' : x s j = η := he
          rw [he', sub_self, mul_zero] at h1
          show -x s j + max (y G ε δ θ (x s) j) 0 < 0
          rw [max_eq_right h1, he']; linarith)
      exact this (right_mem_Icc.2 ht)
    have hdec : ∀ t, t0 ≤ t → x t j ≤ x t0 j * Real.exp (-1 * (t - t0)) := by
      intro t ht
      have := lower_exp (u := fun s => -x s j)
        (u' := fun s => -(-x s j + max (y G ε δ θ (x s) j) 0)) (a := t0) (b := 0) (c := 1)
        one_pos hcont0.neg (fun s hs => (hD j s (ht0p.trans hs)).neg)
        (fun s hs => by
          have h1 := hyj s (ht0.trans hs.le)
          have h2 := hinv s hs.le
          have h3 : y G ε δ θ (x s) j ≤ 0 := h1.trans
            (mul_nonpos_of_nonneg_of_nonpos (by linarith) (by linarith))
          rw [max_eq_right h3]; linarith) ht
      simp only [zero_div, sub_zero, zero_add] at this
      linarith
    have hlim : Tendsto (fun t => x t0 j * Real.exp (-1 * (t - t0))) atTop (𝓝 (x t0 j * 0)) := by
      apply Tendsto.const_mul
      apply Real.tendsto_exp_atBot.comp
      exact (tendsto_atTop_add_const_right atTop (-t0) tendsto_id).const_mul_atTop_of_neg
        (by norm_num)
    rw [mul_zero] at hlim
    refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hlim ?_ ?_
    · filter_upwards [eventually_ge_atTop (0:ℝ)] with t ht using hnn t ht j
    · filter_upwards [eventually_ge_atTop t0] with t ht using hdec t ht
  · -- otherwise `x_j > η` forever; derive a contradiction
    exfalso
    push Not at hcase
    set ρ := (δ + ε) / 2 with hρ
    have hρp : 0 < ρ := by positivity
    set ζ := ρ * η / (1 + ρ) with hζ
    have hζp : 0 < ζ := by positivity
    have hζe : ζ * (1 + ρ) = ρ * η := by rw [hζ]; field_simp
    -- Step 2: `x_k` catches up
    obtain ⟨T2, hT2, hcatch⟩ : ∃ T2, T ≤ T2 ∧ ∀ t, T2 ≤ t → x t j - x t k ≤ ζ := by
      set D := |x T j - x T k| + 1 with hDd
      have hDp : 0 < D := by positivity
      have hbound : ∀ t, T ≤ t → x t j - x t k ≤ D * Real.exp (-(ε / 2) * (t - T)) := by
        intro t ht
        have hBd : ∀ s, HasDerivAt (fun s => D * Real.exp (-(ε / 2) * (s - T)))
            (D * (Real.exp (-(ε / 2) * (s - T)) * (-(ε / 2)))) s := by
          intro s
          have h1 : HasDerivAt (fun s : ℝ => -(ε / 2) * (s - T)) (-(ε / 2)) s := by
            simpa using ((hasDerivAt_id s).sub_const T).const_mul (-(ε / 2))
          exact h1.exp.const_mul D
        have := image_le_of_deriv_right_lt_deriv_boundary (f := fun s => x s j - x s k)
          (f' := fun s => (-x s j + max (y G ε δ θ (x s) j) 0)
            - (-x s k + max (y G ε δ θ (x s) k) 0)) (a := T) (b := t)
          (B := fun s => D * Real.exp (-(ε / 2) * (s - T)))
          (((hC j).sub (hC k)).mono fun s hs => hT.le.trans hs.1)
          (fun s hs => ((hD j s (hT.trans_le hs.1)).sub
            (hD k s (hT.trans_le hs.1))).hasDerivWithinAt)
          (by
            have := le_abs_self (x T j - x T k)
            simp only [sub_self, mul_zero, Real.exp_zero, mul_one]; linarith)
          hBd
          (fun s hs he => by
            have hs0 : 0 ≤ s := hT.le.trans hs.1
            have hk0 := hnn s hs0 k
            have hj0 := hnn s hs0 j
            have he' : x s j - x s k = D * Real.exp (-(ε / 2) * (s - T)) := he
            have hep : 0 < D * Real.exp (-(ε / 2) * (s - T)) :=
              mul_pos hDp (Real.exp_pos _)
            have hdom := y_dom (θ := θ) hδ hε hj hjk hne (x s) (hnn s hs0)
            show (-x s j + max (y G ε δ θ (x s) j) 0) - (-x s k + max (y G ε δ θ (x s) k) 0)
              < D * (Real.exp (-(ε / 2) * (s - T)) * (-(ε / 2)))
            have hR : D * (Real.exp (-(ε / 2) * (s - T)) * (-(ε / 2)))
                = -(ε / 2) * (x s j - x s k) := by rw [he']; ring
            rw [hR]
            have hdp : 0 < x s j - x s k := he' ▸ hep
            rcases le_or_gt (y G ε δ θ (x s) j) 0 with h | h
            · rw [max_eq_right h]
              have := le_max_right (y G ε δ θ (x s) k) 0
              nlinarith
            · rw [max_eq_left h.le]
              have := le_max_left (y G ε δ θ (x s) k) 0
              have h5 : 0 ≤ δ * x s k := mul_nonneg hδ.le hk0
              have h6 : 0 ≤ ε * x s k := mul_nonneg hε.le hk0
              nlinarith)
        exact this (right_mem_Icc.2 ht)
      have hlim : Tendsto (fun t => D * Real.exp (-(ε / 2) * (t - T))) atTop (𝓝 (D * 0)) := by
        apply Tendsto.const_mul
        apply Real.tendsto_exp_atBot.comp
        exact (tendsto_atTop_add_const_right atTop (-T) tendsto_id).const_mul_atTop_of_neg
          (by linarith)
      rw [mul_zero] at hlim
      obtain ⟨T1, hT1⟩ := eventually_atTop.1 (hlim.eventually (gt_mem_nhds hζp))
      exact ⟨max T T1, le_max_left _ _, fun t ht =>
        (hbound t ((le_max_left _ _).trans ht)).trans (hT1 t ((le_max_right _ _).trans ht)).le⟩
    have hT2p : 0 < T2 := hT.trans_le hT2
    have hkpos : ∀ t, T2 ≤ t → 0 < x t k ∧ x t j ≤ (1 + ρ) * x t k := by
      intro t ht
      have h1 := hcatch t ht
      have h2 := hcase t (hT2.trans ht)
      have h3 : ζ < η := by nlinarith
      refine ⟨by linarith, ?_⟩
      nlinarith
    -- Step 3: Lyapunov function `Φ = log x_j - log x_k + α x_j`
    set c := min ((δ + ε) / 2) ((1 + δ) * (η / M)) with hcdef
    have hcp : 0 < c := lt_min (by positivity) (by positivity)
    set α := c / (2 * ((1 + δ) * M)) with hα
    have hαp : 0 < α := by positivity
    have hαe : α * ((1 + δ) * M) = c / 2 := by rw [hα]; field_simp
    set c' := min (c / 2) (α * η) with hc'
    have hc'p : 0 < c' := lt_min (by linarith) (by positivity)
    set Ψ : ℝ → ℝ := fun t => -(Real.log (x t j) - Real.log (x t k) + α * x t j) - c' * t with hΨ
    have hjpos : ∀ t, T2 ≤ t → 0 < x t j := fun t ht => hη.trans (hcase t (hT2.trans ht))
    have hΨd : ∀ t, T2 < t → HasDerivAt Ψ
        (-((-x t j + max (y G ε δ θ (x t) j) 0) / x t j
          - (-x t k + max (y G ε δ θ (x t) k) 0) / x t k
          + α * (-x t j + max (y G ε δ θ (x t) j) 0)) - c') t := by
      intro t ht
      have ht0 := hT2p.trans ht
      have h1 := (hD j t ht0).log (hjpos t ht.le).ne'
      have h2 := (hD k t ht0).log (hkpos t ht.le).1.ne'
      have h3 := (hD j t ht0).const_mul α
      have h4 : HasDerivAt (fun t : ℝ => c' * t) c' t := by
        simpa using (hasDerivAt_id t).const_mul c'
      exact (((h1.sub h2).add h3).neg).sub h4
    have hΨc : ContinuousOn Ψ (Ici T2) := by
      have hjC : ContinuousOn (fun s => x s j) (Ici T2) := (hC j).mono (Ici_subset_Ici.2 hT2p.le)
      have hkC : ContinuousOn (fun s => x s k) (Ici T2) := (hC k).mono (Ici_subset_Ici.2 hT2p.le)
      exact ((((hjC.log fun t ht => (hjpos t ht).ne').sub
        (hkC.log fun t ht => (hkpos t ht).1.ne')).add (continuousOn_const.mul hjC)).neg).sub
        (by fun_prop)
    have hmono : MonotoneOn Ψ (Ici T2) := by
      apply monotoneOn_of_deriv_nonneg (convex_Ici T2) hΨc
      · intro t ht
        rw [interior_Ici] at ht
        exact (hΨd t ht).differentiableAt.differentiableWithinAt
      · intro t ht
        rw [interior_Ici] at ht
        have ht' : T2 < t := ht
        rw [(hΨd t ht').deriv]
        have ht0 : 0 ≤ t := (hT2p.trans ht').le
        have ha := hcase t (hT2.trans ht'.le)
        have haM := hM t ht0 j
        obtain ⟨hb, hr⟩ := hkpos t ht'.le
        have ha0 := hjpos t ht'.le
        have hy1 := hyj t (hT2.trans ht'.le)
        have hdom := y_dom (θ := θ) hδ hε hj hjk hne (x t) (hnn t ht0)
        have e1 : (-x t j + max (y G ε δ θ (x t) j) 0) / x t j
            = -1 + max (y G ε δ θ (x t) j) 0 / x t j := by field_simp
        have e2 : (-x t k + max (y G ε δ θ (x t) k) 0) / x t k
            = -1 + max (y G ε δ θ (x t) k) 0 / x t k := by field_simp
        rw [e1, e2]
        have c1 : c' ≤ c / 2 := min_le_left _ _
        have c2 : c' ≤ α * η := min_le_right _ _
        rcases le_or_gt (y G ε δ θ (x t) j) 0 with h | h
        · rw [max_eq_right h]
          have h1 : 0 ≤ max (y G ε δ θ (x t) k) 0 / x t k :=
            div_nonneg (le_max_right _ _) hb.le
          have h2 := mul_le_mul_of_nonneg_left ha.le hαp.le
          simp only [zero_div, add_zero]
          linarith
        · have h1 := ratio_est hδ hε hε1 hη ha haM hb hr hy1 h hdom
          rw [max_eq_left h.le]
          have h2 : -x t j + y G ε δ θ (x t) j ≤ (1 + δ) * M := by nlinarith
          have h3 := mul_le_mul_of_nonneg_left h2 hαp.le
          rw [hαe] at h3
          rw [← hcdef] at h1
          linarith
    -- but `Φ` is bounded below
    have hbd : ∀ t, T2 ≤ t → Ψ t ≤ -(Real.log η - Real.log M) - c' * t := by
      intro t ht
      have ht0 : 0 ≤ t := hT2p.le.trans ht
      have h1 : Real.log η ≤ Real.log (x t j) :=
        Real.log_le_log hη (hcase t (hT2.trans ht)).le
      have h2 : Real.log (x t k) ≤ Real.log M := Real.log_le_log (hkpos t ht).1 (hM t ht0 k)
      have h3 : 0 ≤ α * x t j := mul_nonneg hαp.le (hjpos t ht).le
      simp only [hΨ]; linarith
    set A := -(Real.log η - Real.log M) with hA
    set t1 := T2 + (|A| + |Ψ T2| + 1) / c' with ht1
    have hq : 0 < (|A| + |Ψ T2| + 1) / c' := by positivity
    have hle : T2 ≤ t1 := by linarith
    have h1 := hmono (mem_Ici.2 le_rfl) (mem_Ici.2 hle) hle
    have h2 := hbd t1 hle
    have h3 : c' * t1 = c' * T2 + (|A| + |Ψ T2| + 1) := by rw [ht1]; field_simp
    have h4 := le_abs_self A
    have h5 := neg_abs_le (Ψ T2)
    have h6 : 0 < c' * T2 := mul_pos hc'p hT2p
    linarith

/-- Statement in the CTLN legal range, as in the sources. -/
theorem proper_source_dies_legal (hθ : 0 < θ) (hδ : 0 < δ) (hε : 0 < ε)
    (hlegal : ε < δ / (δ + 1)) {j : ι} (hj : ∀ i, ¬ G i j) (hprop : ∃ k, k ≠ j ∧ G j k)
    (hx : IsTrajectory G ε δ θ x) (h0 : ∀ i, 0 ≤ x 0 i) :
    Tendsto (fun t => x t j) atTop (𝓝 0) := by
  obtain ⟨k, hne, hjk⟩ := hprop
  have : δ / (δ + 1) < 1 := by rw [div_lt_one (by linarith)]; linarith
  exact proper_source_dies hθ hδ hε (hlegal.trans this) hj hjk hne hx h0

end
end CTLN

#print axioms CTLN.proper_source_dies_legal
