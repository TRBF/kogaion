import Mathlib.Data.List.Sort

/-!
# Executable certificate checker

Plain structural recursion on `ℕ`/`List`, with all bulk data packed into natural numbers and
written with the raw `Nat` primitives (`Nat.shiftRight`, `Nat.land`, `Nat.xor`, `Nat.beq`,
`Nat.blt`, ...) so that the kernel (`decide +kernel`) evaluates it with GMP acceleration and
without unfolding type-class instances.  The same code is also evaluated by `native_decide`.
-/

namespace HypercubeFactorization

/-- Base certificate data.
* `aPacked`: label vectors `a_i ∈ [0, 2^m)`, 16 bits each;
* `tauPacked`: `τ(y, i)` (colour of the base edge `{y, y ⊕ a_i}`) at bit offset `6 (64 y + i)`;
* `sigPacked`: `σ(y, c)` (the label of colour `c` at `y`; an untrusted hint) at offset
  `6 (64 y + c)`. -/
structure Data where
  m : ℕ
  d : ℕ
  aPacked : ℕ
  tauPacked : ℕ
  sigPacked : ℕ

def Data.a (D : Data) (i : ℕ) : ℕ := Nat.land (Nat.shiftRight D.aPacked (Nat.mul 16 i)) 65535
def Data.tau (D : Data) (y i : ℕ) : ℕ :=
  Nat.land (Nat.shiftRight D.tauPacked (Nat.mul 6 (Nat.add (Nat.mul 64 y) i))) 63
def Data.sig (D : Data) (y c : ℕ) : ℕ :=
  Nat.land (Nat.shiftRight D.sigPacked (Nat.mul 6 (Nat.add (Nat.mul 64 y) c))) 63

/-- 64-bit slot `y` of the packed array `P`. -/
def slot (P y : ℕ) : ℕ := Nat.land (Nat.shiftRight P (Nat.mul 64 y)) 18446744073709551615

/-- Overwrite slot `y` of `P` with `w` (meaningful for `w < 2^64`). -/
def setSlot (P y w : ℕ) : ℕ := Nat.xor P (Nat.shiftLeft (Nat.xor (slot P y) w) (Nat.mul 64 y))

/-- Bit `z` of `V`. -/
def bit (V z : ℕ) : Bool := Nat.beq (Nat.land (Nat.shiftRight V z) 1) 1

/-- Reduce a vector against a list of vectors (an echelon basis sorted decreasingly):
replace `v` by `v ⊕ b` whenever this decreases it. -/
def reduce : List ℕ → ℕ → ℕ
  | [], v => v
  | b :: B, v => reduce B (let w := Nat.xor v b; cond (Nat.blt w v) w v)

/-- Sorted (decreasing) insertion. -/
def ins (r : ℕ) : List ℕ → List ℕ
  | [] => [r]
  | b :: B => cond (Nat.blt b r) (r :: b :: B) (b :: ins r B)

/-- DFS state: potentials `P` (packed, 64 bits per base vertex), visited set `V` (bitset),
stack, basis `B` of cycle labels and its length `nB`. -/
structure St where
  P : ℕ
  V : ℕ
  st : List ℕ
  B : List ℕ
  nB : ℕ

/-- Process colour `s` at vertex `y` (potential `v`): follow the edge of colour `s`
(label `i = σ(y,s)`, re-checked against `τ`) to `z = y ⊕ a_i`; set the potential of `z` if
`z` is new, otherwise record the cycle label `v ⊕ e_i ⊕ pot(z)` in the basis. -/
def stepColour (D : Data) (y v : ℕ) (σ : St) (s : ℕ) : St :=
  let i := D.sig y s
  let z := Nat.xor y (D.a i)
  cond (Nat.beq (D.tau y i) s && Nat.blt i D.d && Nat.blt y (Nat.pow 2 D.m))
    (cond (bit σ.V z)
      (let g := Nat.xor (Nat.xor v (Nat.pow 2 i)) (slot σ.P z)
       cond (Nat.beq g 0 || Nat.beq σ.nB (Nat.sub D.d D.m)) σ
        (let r := reduce σ.B g
         cond (Nat.beq r 0) σ { σ with B := ins r σ.B, nB := Nat.succ σ.nB }))
      { σ with P := setSlot σ.P z (Nat.xor v (Nat.pow 2 i)), V := Nat.lor σ.V (Nat.pow 2 z),
               st := z :: σ.st })
    σ

def foldS (D : Data) (y v : ℕ) : List ℕ → St → St
  | [], σ => σ
  | s :: S, σ => foldS D y v S (stepColour D y v σ s)

def dfs (D : Data) (S : List ℕ) : ℕ → St → St
  | 0, σ => σ
  | fuel + 1, σ =>
    match σ.st with
    | [] => σ
    | y :: rest =>
      cond (bit σ.V y)
        (dfs D S fuel (foldS D y (slot σ.P y) S { σ with st := rest }))
        (dfs D S fuel { σ with st := rest })

def initSt : St := { P := 0, V := 1, st := [0], B := [], nB := 0 }

/-- `allR p lo n = p lo && p (lo+1) && ... && p (lo+n-1)`. -/
def allR (p : ℕ → Bool) : ℕ → ℕ → Bool
  | _, 0 => true
  | lo, n + 1 => p lo && allR p (Nat.succ lo) n

/-- Check one colour set `S`: the base `S`-subgraph is connected (all `2^m` vertices visited)
and every kernel generator `e_f ⊕ a_f` (`m ≤ f < d`) reduces to `0` against the cycle-label
basis. -/
def checkTriple (D : Data) (S : List ℕ) : Bool :=
  let σ := dfs D S (Nat.succ (Nat.pow 2 D.m)) initSt
  Nat.beq σ.V (Nat.sub (Nat.pow 2 (Nat.pow 2 D.m)) 1) &&
  allR (fun f => Nat.beq (reduce σ.B (Nat.xor (Nat.pow 2 f) (D.a f))) 0) D.m (Nat.sub D.d D.m)

/-- Check all triples `s1 < s2` with fixed `s2 < s3`. -/
def checkPair (D : Data) (s3 s2 : ℕ) : Bool := allR (fun s1 => checkTriple D [s1, s2, s3]) 0 s2

/-- Check all triples `s1 < s2 < s3` with largest element `s3`. -/
def checkTop (D : Data) (s3 : ℕ) : Bool := allR (checkPair D s3) 0 s3

/-- Check all triples with largest element in `[lo, lo + n)`. -/
def checkRange (D : Data) (lo n : ℕ) : Bool := allR (checkTop D) lo n

/-- Global structural checks: normal form `a_i = 2^i` for `i < m`, `a_i < 2^m`,
`τ` consistent (`τ(y ⊕ a_i, i) = τ(y, i)`), `τ(y, ·)` takes values `< d` and is injective
(certified by the inverse `σ`). -/
def checkGlobal (D : Data) : Bool :=
  Nat.blt 0 D.d && Nat.ble D.m D.d && Nat.ble D.d 64 &&
  allR (fun i => Nat.beq (D.a i) (Nat.pow 2 i)) 0 D.m &&
  allR (fun i => Nat.blt (D.a i) (Nat.pow 2 D.m)) 0 D.d &&
  allR (fun y => allR (fun i =>
    Nat.blt (D.tau y i) D.d && Nat.beq (D.tau (Nat.xor y (D.a i)) i) (D.tau y i) &&
    Nat.beq (D.sig y (D.tau y i)) i) 0 D.d) 0 (Nat.pow 2 D.m)

end HypercubeFactorization
