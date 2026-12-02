# Lean statement-fidelity check: kamatchi-arumugam-distance-antimagic

File checked: `lean/OpenProblems/OpenProblems/DistanceAntimagic.lean` (byte-identical to
`problems/kamatchi-arumugam-distance-antimagic/lean/DistanceAntimagic.lean`).
Sanity file (new, separate): `problems/kamatchi-arumugam-distance-antimagic/lean/Sanity.lean`.

## Verdict: FAITHFUL

## 1. Rebuild and axioms (re-run independently)
- `lake build OpenProblems.DistanceAntimagic`: success. Full `lake build`: success (18313 jobs).
- `lake env lean OpenProblems/DistanceAntimagic.lean`: no errors, only style-linter warnings.
- `#print axioms DistanceAntimagic.kamatchi_arumugam_conjecture_false` -> `[propext, Classical.choice, Quot.sound]`
  (the same for `weakSidon_bound`).
- grep for `sorry|admit|axiom|native_decide|unsafe|implemented_by|opaque|extern|set_option|macro|elab|csimp`:
  the only matches are in prose comments. No `axiom` declarations, no custom tactics or elaborators.

## 2. Definitions compared with the statement (AimPL 1.45)
- `IsDistanceAntimagicLabeling G f := Set.BijOn f Set.univ (Set.Icc 1 (Fintype.card V)) ∧ Injective (nbrSum G f)`.
  This matches "label the vertices with {1,...,|V(G)|}" (a bijection V -> {1..|V|}, in ℕ, so no
  truncation issue: the codomain set is explicit) and "distinct vertices u,v have distinct
  neighbour-label sums" (injectivity over all of V).
- `nbrSum G f v = ∑ w ∈ univ.filter (G.Adj v ·), f w`. This is the open neighbourhood (SimpleGraph is
  loopless, so v is not included). The `classical` decidability instance is irrelevant: Finset.filter is
  extensional in the predicate, and the lemmas used (`nbrSum_pair`) are proved by `ext`/`simp`, which is
  independent of the instance.
- `TwinFree G := ∀ u v, G.neighborSet u = G.neighborSet v → u = v`: "all vertices have distinct
  neighbourhoods", read as open neighbourhoods. That is the right reading for distance antimagic (the
  sum is taken over open neighbourhoods).
- Main theorem: `∃ (V : Type) (_ : Fintype V) (G : SimpleGraph V), G.Connected ∧ TwinFree G ∧ ¬ IsDistanceAntimagic G`.
  With `pp.explicit` it elaborates to `@IsDistanceAntimagic V x G`, where `x` is the bound Fintype instance,
  so the instance is consistent. The witness supplies `inferInstance` for `SKV 60`, and
  `card_SKV60 : Fintype.card (SKV 60) = 1830` is proved against that same instance. Since Fintype is a
  subsingleton for `card`, there is no instance mismatch in any case.
- Negation: the conjecture says "DA iff twin-free". The "only if" direction is trivial; I proved it as
  `twins_not_DA` in Sanity.lean using exactly these definitions. So the negation is the existence of a
  twin-free graph that is not DA, which is what the theorem states. Connectedness is an extra property, so
  the statement is strictly stronger.
- Non-vacuity of the witness: V = SKV 60 is nonempty (card 1830). Twin-freeness and connectedness are
  proved, not assumed. `SK n` adjacency is exactly the subdivision of K_n.

## 3. Sanity checks (Sanity.lean, compiles, axioms standard)
- `P4_DA : IsDistanceAntimagic (pathGraph 4)`: labels 1,2,3,4 give sums 2,4,6,3. So the definition can be
  satisfied; it is not vacuously false.
- `P4_twinFree : TwinFree (pathGraph 4)`.
- `P3_not_DA`: P3 has twins (its two ends), so it is not DA, via `twins_not_DA`.
- `twins_not_DA`: the trivial direction holds generally with these definitions.

## 4. weakSidon_bound
Hypotheses: N ≤ 1860, a strictly increasing on [0,60), 1 ≤ a i ≤ N, and a weak Sidon condition on index
pairs with x≠y. All of them are discharged in `not_distanceAntimagic_SK60` from the labeling: injectivity
and range come from BijOn, and the weak Sidon property comes from the injectivity of nbrSum on the
subdivision vertices together with `nbrSum_pair`. There are no extra hidden hypotheses. The arithmetic is
339 pairs, at most 60 bad, so at least 279 good with distinct positive differences. That gives
279·280 ≤ 2·21·1829 = 76818, but 279·280 = 78120, a contradiction, and the kernel checks it. It is also
consistent with known asymptotics: weak Sidon sets in [1,N] have size about sqrt(N) ≈ 42.8 < 60.

## Issues
None found that affect fidelity. Minor: the file triggers style-linter warnings only.
