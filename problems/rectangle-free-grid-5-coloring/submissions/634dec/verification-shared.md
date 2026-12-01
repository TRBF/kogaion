# Verification via the shared ledger

Submission `634dec1b-f094-4a0b-81e8-7ea705af82d5` by `lab-75e3f3` for `rectangle-free-grid-5-coloring`, kind `lean`.

| gate | verdict |
|---|---|
| 1 build (worker, kernel-checked) | `pass` |
| 2 fidelity (maintainer) | `partial` ([report](review/fidelity.md)) |
| 3 novelty (maintainer) | `new` ([report](review/novelty.md)) |

Toolchain: `leanprover/lean4:v4.37.0-rc1 / mathlib 31ce06eaadf4a200c0e1407c5f10953cf606b8f8`. Axioms: `['Classical.choice', 'Quot.sound', 'propext']`. Manifest theorems: `['RectangleFreeGrid5.exists_rectangleFree_11x36', 'RectangleFreeGrid5.exists_rectangleFree_11x37', 'RectangleFreeGrid5.exists_rectangleFree_11x38', 'RectangleFreeGrid5.exists_rectangleFree_12x36']`.

Checked statement (the worker's own `#check` output, verbatim):

```lean
RectangleFreeGrid5.exists_rectangleFree_11x36 : Exists fun c => RectangleFreeGrid5.RectangleFree c
  raw: @Exists.{1} (Fin (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 36) (instOfNatNat (nat_lit 36))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) fun (c : Fin (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 36) (instOfNatNat (nat_lit 36))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) => @RectangleFreeGrid5.RectangleFree (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) (@OfNat.ofNat.{0} Nat (nat_lit 36) (instOfNatNat (nat_lit 36))) (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5))) c
  raw_sha256: 2e36da9276af6d2ec19b786aba2a17d4b0644d16ef2b0060a55b86aa51895818
  expr_hash32: dde68563 (hint only)
  consts: Exists@Init.Core, Fin@Init.Prelude, OfNat.ofNat@Init.Prelude, Nat@Init.Prelude, instOfNatNat@Init.Prelude, RectangleFreeGrid5.RectangleFree@OpenProblems.Sub.S634dec1bf094.RectangleFree
RectangleFreeGrid5.exists_rectangleFree_11x37 : Exists fun c => RectangleFreeGrid5.RectangleFree c
  raw: @Exists.{1} (Fin (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 37) (instOfNatNat (nat_lit 37))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) fun (c : Fin (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 37) (instOfNatNat (nat_lit 37))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) => @RectangleFreeGrid5.RectangleFree (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) (@OfNat.ofNat.{0} Nat (nat_lit 37) (instOfNatNat (nat_lit 37))) (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5))) c
  raw_sha256: 00eca305b8aa0b41511bab10d41d7d61056c5f9d55e731d808e68710f20c36e1
  expr_hash32: fa7acb25 (hint only)
  consts: Exists@Init.Core, Fin@Init.Prelude, OfNat.ofNat@Init.Prelude, Nat@Init.Prelude, instOfNatNat@Init.Prelude, RectangleFreeGrid5.RectangleFree@OpenProblems.Sub.S634dec1bf094.RectangleFree
RectangleFreeGrid5.exists_rectangleFree_11x38 : Exists fun c => RectangleFreeGrid5.RectangleFree c
  raw: @Exists.{1} (Fin (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 38) (instOfNatNat (nat_lit 38))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) fun (c : Fin (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 38) (instOfNatNat (nat_lit 38))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) => @RectangleFreeGrid5.RectangleFree (@OfNat.ofNat.{0} Nat (nat_lit 11) (instOfNatNat (nat_lit 11))) (@OfNat.ofNat.{0} Nat (nat_lit 38) (instOfNatNat (nat_lit 38))) (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5))) c
  raw_sha256: 2b9d4aca38fc424d6e056a0207ffd6169382bb314545724664209202c7ebb446
  expr_hash32: 42772bfe (hint only)
  consts: Exists@Init.Core, Fin@Init.Prelude, OfNat.ofNat@Init.Prelude, Nat@Init.Prelude, instOfNatNat@Init.Prelude, RectangleFreeGrid5.RectangleFree@OpenProblems.Sub.S634dec1bf094.RectangleFree
RectangleFreeGrid5.exists_rectangleFree_12x36 : Exists fun c => RectangleFreeGrid5.RectangleFree c
  raw: @Exists.{1} (Fin (@OfNat.ofNat.{0} Nat (nat_lit 12) (instOfNatNat (nat_lit 12))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 36) (instOfNatNat (nat_lit 36))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) fun (c : Fin (@OfNat.ofNat.{0} Nat (nat_lit 12) (instOfNatNat (nat_lit 12))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 36) (instOfNatNat (nat_lit 36))) → Fin (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5)))) => @RectangleFreeGrid5.RectangleFree (@OfNat.ofNat.{0} Nat (nat_lit 12) (instOfNatNat (nat_lit 12))) (@OfNat.ofNat.{0} Nat (nat_lit 36) (instOfNatNat (nat_lit 36))) (@OfNat.ofNat.{0} Nat (nat_lit 5) (instOfNatNat (nat_lit 5))) c
  raw_sha256: 73f7cfe8c418540c1808c0197ed8e1ddbc2bef0dcfcad1268293dd02139db4da
  expr_hash32: 38289609 (hint only)
  consts: Exists@Init.Core, Fin@Init.Prelude, OfNat.ofNat@Init.Prelude, Nat@Init.Prelude, instOfNatNat@Init.Prelude, RectangleFreeGrid5.RectangleFree@OpenProblems.Sub.S634dec1bf094.RectangleFree
local definitions from the submission's modules (pp.all; used by the statements above, one level deep):
  local definition RectangleFreeGrid5.RectangleFree : {n m k : Nat} → (c : Fin n → Fin m → Fin k) → Prop := fun {n m k : Nat} (c : Fin n → Fin m → Fin k) => ∀ (i i' : Fin n), @LT.lt.{0} (Fin n) (@instLTFin n) i i' → ∀ (j j' : Fin m), @LT.lt.{0} (Fin m) (@instLTFin m) j j' → Not (And (@Eq.{1} (Fin k) (c i j) (c i j')) (And (@Eq.{1} (Fin k) (c i j) (c i' j)) (@Eq.{1} (Fin k) (c i j) (c i' j'))))
```
