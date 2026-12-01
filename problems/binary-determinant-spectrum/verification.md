# Verification summary: binary-determinant-spectrum (2026-12-01)

**Claim verified:** the set {|det B| : B ∈ {0,1}^{11×11}} equals exactly the Orrick–Solomon conjectured set
[0,738] ∪ [740,765] ∪ [767,769] ∪ [771,774] ∪ [776,777] ∪ [779,780] ∪ [783,786] ∪ [788,789] ∪ [792,793] ∪ {795} ∪ [797,798] ∪ [800,801] ∪ {805, 807, 810, 816} ∪ [818,819] ∪ {825} ∪ [832,833] ∪ {837, 840, 848, 864, 873, 882, 891, 896, 945, 972, 1024, 1053, 1215, 1458}
(812 values including 0). Equivalently, the normalized determinant spectrum of 12×12 ±1 matrices is this set; A013588(11) = 739 and A089472(11) = 1623.

**Status: PARTIAL.** The source question asks for the spectrum for every order and calls it open "for n = 11, 13, and larger". This settles the case n = 11 only (0-1 order 13 and above remain open), so it is a special case of the listed problem. It is a computer-assisted result and needs expert review.

## 6.1 Statement fidelity
- V1 (`verification_V1.md`): MATCHES. The reduction R = [[1,1^T],[1,J−2B]], det R = (−2)^11 det B, is checked. The signed spectrum is S ∪ (−S) (row swap). The archived spectrum12.html (Wayback 2020-01-17) list equals `compute/conj.py` token for token: 811 positive values plus 0, and 647 gap values in [739,1457].
- V3 (`verification_V3.md`): independently parsed the list from lit_check.md and from the archive, with the same result.
- Scope caveat above: this is the n = 11 case of a question about all n.

## 6.2 Novelty (`novelty_check.md`)
NEW (medium-high confidence).
- OEIS A013588 still says "a(11) ≥ 739 needs verification", and A089472 lists a(11) ≥ 1623. Neither has been edited since 2023.
- Orrick 2005 §2 explicitly left even ±1 orders untreated. Orrick (MO Q18547, 2010) says the spectrum is known only for 0-1 n ≤ 10 and n = 12.
- No later proof, forum claim, or AI-assisted claim was found.

**Credit (must appear in any write-up):**
- The Gram-candidate method with the threshold at the first gap: Orrick 2005 §6 and Brent–Orrick–Osborn–Zimmermann 2011 §8.
- The two-parity-class congruence structure at even order: classical (Ehlich 1964; Chasiotis–Kounias–Farmakis 2018 at order 22).
- The lower bound (realization of every conjectured value): Orrick–Solomon 2009 and Zivkovic 2006.

What is new is the completed order-12 enumeration and the certified non-decomposition.

## 6.3 Independent adversarial review (3 verifiers, none saw the solving process)
| Verifier | Scope | Verdict |
|---|---|---|
| V1 | Line-by-line audit of Lemmas 0–4, the symmetry breaking (S)/(L), the pruning bound, the floating-point margin, the frame-search soundness; code audit of `gram.c`/`decomp.c`; run logs (all 7 patterns `# done`, no job split, no timeout); rebuilt binary gives byte-identical output; 253 random high-det matrices matched by an exact signed-permutation test; Glucose4 totalizer SAT on 24 representatives (UNSAT) | **CORRECT** |
| V2 | **Independent enumerator and decomposer** written from scratch without reading `compute/` code. Different class layout, a min-Schur-residual vertex order instead of lex-max canonicity, and a different bound (Hadamard on the Schur complement with Gershgorin/Frobenius/tr G^4 eigenvalue bounds). Validated on ±1 orders 8, 9, 10. At T = 739: same 97 values, same 24 non-conjectured values, same 1,155 invariant classes (118 for a = 1). All 8,439 of its non-conjectured candidates are non-decomposable. | **CONFIRMED down to T = 739** |
| V3 | Witnesses: own Fraction/modular checker, 812/812 correct. Non-decomposition: exact recheck of all 7,455 candidates; nauty canonical forms give 49 classes. Own Sinz-counter SAT encoding with sound column-only symmetry breaking. CaDiCaL plus drat-trim: **49/49 class representatives and 7,455/7,455 candidates UNSAT, all `s VERIFIED`**. Controls: 600/600 SAT on random RR^T, and the n = 10, v = 132 negative control is UNSAT and verified. | **CONFIRMED (Parts A, B)** |

**Points raised and how they are resolved:**
- V1: the relaxation inequality b^T M^{-1} b ≥ b_P^T M_PP^{-1} b_P was stated without proof. V1 supplied one: b^T M^{-1} b = max_y (2b^T y − y^T M y), and the claim follows by restricting y to vectors supported on P. This proof is included in `writeup.tex`.
- V1: "only one enumerator implementation". Resolved by V2's independent enumerator.
- V2 and V1: no checkable certificate for the non-decomposition. Resolved by V3's DRAT proofs.
- V3: it did not check enumeration completeness (out of its scope). Completeness is covered by V1's audit and V2's independent enumeration.
- Remaining trust base:
  - the completeness argument for the Gram enumeration (audited by V1, independently re-implemented by V2; no machine-checked proof);
  - correctness of two independently written C enumerators;
  - drat-trim;
  - exact integer arithmetic in Python/C.
- **Tool note (V3):** `tools/cadical/build/cadical` 3.1.0 sometimes prints invalid satisfying assignments: about 2–4% of SAT runs in the default configuration (also with `--congruence=false`). `--plain` and kissat are fine. Exit codes were always correct, and every UNSAT used here is DRAT-checked, so the verdict is unaffected. Do not extract models from this binary without checking them against the clauses.

## 6.4 Formal verification
Not done: `lean: false` in `tools/manifest.json`. In its place the result has an independent re-implementation (V2) plus checkable certificates for the decisive non-decomposition step (V3, DRAT) and for the lower bound (explicit witness matrices). The enumeration's completeness carries no formal certificate.
