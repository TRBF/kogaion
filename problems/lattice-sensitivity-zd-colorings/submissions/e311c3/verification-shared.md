# Verification via the shared ledger

Submission `e311c37a-db61-47df-b295-cb1fdccc5fcd` by `lab-75e3f3` for `lattice-sensitivity-zd-colorings`, kind `lean`.

| gate | verdict |
|---|---|
| 1 build (worker, kernel-checked) | `pass` |
| 2 fidelity (maintainer) | `partial` ([report](review/fidelity.md)) |
| 3 novelty (maintainer) | `new` ([report](review/novelty.md)) |

Toolchain: `leanprover/lean4:v4.37.0-rc1 / mathlib 31ce06eaadf4a200c0e1407c5f10953cf606b8f8`. Axioms: `['Classical.choice', 'Quot.sound', 'propext']`. Manifest theorems: `['LatticeSensitivity.lattice_sensitivity_lower_bound']`.

Checked statement (the worker's own `#check` output, verbatim):

```lean
LatticeSensitivity.lattice_sensitivity_lower_bound : ∀ {d : Nat} (C : LatticeSensitivity.Pt d → Bool), LatticeSensitivity.NontrivialColoring C → Exists fun x => instLENat.le d (instHMul.hMul 3 (instHPow.hPow (LatticeSensitivity.sens C x) 4))
  raw: ∀ {d : Nat} (C : LatticeSensitivity.Pt d → Bool) (hC : @LatticeSensitivity.NontrivialColoring d C), @Exists.{1} (LatticeSensitivity.Pt d) fun (x : LatticeSensitivity.Pt d) => @LE.le.{0} Nat instLENat d (@HMul.hMul.{0, 0, 0} Nat Nat Nat (@instHMul.{0} Nat instMulNat) (@OfNat.ofNat.{0} Nat (nat_lit 3) (instOfNatNat (nat_lit 3))) (@HPow.hPow.{0, 0, 0} Nat Nat Nat (@instHPow.{0, 0} Nat Nat (@NPow.toPow.{0} Nat (@Monoid.toNPow.{0} Nat Nat.instMonoid))) (@LatticeSensitivity.sens d C x) (@OfNat.ofNat.{0} Nat (nat_lit 4) (instOfNatNat (nat_lit 4)))))
  raw_sha256: d0d2f1b5b5a3914be0c2e87d0e7160d81df95fcbcfa62f7eec41d9afd15d315c
  expr_hash32: 7420e25d (hint only)
  consts: Nat@Init.Prelude, LatticeSensitivity.Pt@OpenProblems.Sub.Se311c37adb61.LatticeSensitivity, Bool@Init.Prelude, LatticeSensitivity.NontrivialColoring@OpenProblems.Sub.Se311c37adb61.LatticeSensitivity, Exists@Init.Core, LE.le@Init.Prelude, instLENat@Init.Prelude, HMul.hMul@Init.Prelude, instHMul@Init.Prelude, instMulNat@Init.Prelude, OfNat.ofNat@Init.Prelude, instOfNatNat@Init.Prelude, HPow.hPow@Init.Prelude, instHPow@Init.Prelude, NPow.toPow@Mathlib.Algebra.Group.Monoid, Monoid.toNPow@Mathlib.Algebra.Group.Monoid, Nat.instMonoid@Mathlib.Algebra.Group.Nat.Defs, LatticeSensitivity.sens@OpenProblems.Sub.Se311c37adb61.LatticeSensitivity
local definitions from the submission's modules (pp.all; used by the statements above, one level deep):
  local definition LatticeSensitivity.Pt : (d : Nat) → Type := fun (d : Nat) => Fin d → Int
  local definition LatticeSensitivity.NontrivialColoring : {d : Nat} → (C : LatticeSensitivity.Pt d → Bool) → Prop := fun {d : Nat} (C : LatticeSensitivity.Pt d → Bool) => And (@Eq.{1} Bool (C (@OfNat.ofNat.{0} (LatticeSensitivity.Pt d) (nat_lit 0) (@Zero.toOfNat0.{0} (LatticeSensitivity.Pt d) (@Pi.instZero.{0, 0} (Fin d) (fun (a : Fin d) => Int) fun (i : Fin d) => @MulZeroClass.toZero.{0} Int (@instMulZeroClassOfSemiring.{0} Int Int.instSemiring))))) Bool.false) (∀ (i : Fin d), @Exists.{1} Int fun (b : Int) => And (@Ne.{1} Int b (@OfNat.ofNat.{0} Int (nat_lit 0) (@instOfNat (nat_lit 0)))) (@Eq.{1} Bool (C (@Pi.single.{0, 0} (Fin d) (fun (a : Fin d) => Int) (fun (i : Fin d) => @MulZeroClass.toZero.{0} Int (@instMulZeroClassOfSemiring.{0} Int Int.instSemiring)) (instDecidableEqFin d) i b)) Bool.true))
  local definition LatticeSensitivity.sens : {d : Nat} → (C : LatticeSensitivity.Pt d → Bool) → (x : LatticeSensitivity.Pt d) → Nat := fun {d : Nat} (C : LatticeSensitivity.Pt d → Bool) (x : LatticeSensitivity.Pt d) => @Set.ncard.{0} (LatticeSensitivity.Pt d) (@Set.ofPred.{0} (LatticeSensitivity.Pt d) fun (y : LatticeSensitivity.Pt d) => And (@LatticeSensitivity.LatticeAdj d x y) (@Ne.{1} Bool (C y) (C x)))
  local definition LatticeSensitivity.LatticeAdj : {d : Nat} → (x y : LatticeSensitivity.Pt d) → Prop := fun {d : Nat} (x y : LatticeSensitivity.Pt d) => @Eq.{1} Int (@Finset.sum.{0, 0} (Fin d) Int Int.instAddCommMonoid (@Finset.univ.{0} (Fin d) (Fin.fintype d)) fun (i : Fin d) => @HPow.hPow.{0, 0, 0} Int Nat Int (@instHPow.{0, 0} Int Nat (@NPow.toPow.{0} Int (@Monoid.toNPow.{0} Int Int.instMonoid))) (@HSub.hSub.{0, 0, 0} Int Int Int (@instHSub.{0} Int Int.instSub) (x i) (y i)) (@OfNat.ofNat.{0} Nat (nat_lit 2) (instOfNatNat (nat_lit 2)))) (@OfNat.ofNat.{0} Int (nat_lit 1) (@instOfNat (nat_lit 1)))
```
