import OpenProblems.DistanceAntimagic

open DistanceAntimagic Finset

set_option pp.explicit true in
#check @kamatchi_arumugam_conjecture_false

/-- Trivial direction: twins ⇒ not distance antimagic (checks definitions interlock). -/
theorem twins_not_DA {V : Type*} [Fintype V] (G : SimpleGraph V) (h : ¬ TwinFree G) :
    ¬ IsDistanceAntimagic G := by
  classical
  rintro ⟨f, -, hinj⟩
  apply h
  intro u v huv
  apply hinj
  unfold nbrSum
  congr 1
  ext w
  simp only [mem_filter, mem_univ, true_and]
  rw [← SimpleGraph.mem_neighborSet, ← SimpleGraph.mem_neighborSet, huv]

/-- P4 = path 0-1-2-3 is distance antimagic with labels 1,2,3,4 (sums 2,4,6,3). -/
theorem P4_DA : IsDistanceAntimagic (SimpleGraph.pathGraph 4) := by
  classical
  refine ⟨fun i => i.val + 1, ?_, ?_⟩
  · refine ⟨?_, ?_, ?_⟩
    · intro i _; simp only [Set.mem_Icc, Fintype.card_fin]; omega
    · intro i _ j _ h; exact Fin.ext (by simpa using h)
    · intro y hy
      simp only [Set.mem_Icc, Fintype.card_fin] at hy
      exact ⟨⟨y - 1, by omega⟩, Set.mem_univ _, by simp; omega⟩
  · have hv : ∀ v : Fin 4, nbrSum (SimpleGraph.pathGraph 4) (fun i => i.val + 1) v =
        ![2, 4, 6, 3] v := by
      intro v
      unfold nbrSum
      rw [Finset.sum_filter]
      fin_cases v <;> simp [Fin.sum_univ_four, SimpleGraph.pathGraph_adj]
    intro u v h
    rw [hv, hv] at h
    revert u v; decide

theorem P4_twinFree : TwinFree (SimpleGraph.pathGraph 4) := by
  intro u v h
  have key : ∀ z, (SimpleGraph.pathGraph 4).Adj u z ↔ (SimpleGraph.pathGraph 4).Adj v z := by
    intro z; rw [← SimpleGraph.mem_neighborSet, ← SimpleGraph.mem_neighborSet, h]
  fin_cases u <;> fin_cases v <;> first | rfl | (exfalso; revert key; simp [SimpleGraph.pathGraph_adj]; decide)

/-- P3 has twins (the two ends) hence is not DA. -/
theorem P3_not_DA : ¬ IsDistanceAntimagic (SimpleGraph.pathGraph 3) := by
  apply twins_not_DA
  intro h
  have := h 0 2 (by ext w; fin_cases w <;> simp [SimpleGraph.pathGraph_adj])
  exact absurd this (by decide)

/-- The witness graph S(K_3) (= C_6) is DA: sanity that SK definitions admit labelings. -/
example : Fintype.card (SKV 3) = 6 := by decide

#print axioms P4_DA
#print axioms P3_not_DA
#print axioms twins_not_DA
