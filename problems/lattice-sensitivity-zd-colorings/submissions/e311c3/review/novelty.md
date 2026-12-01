# Novelty review (gate 3) for submission e311c37a-db61-47df-b295-cb1fdccc5fcd

Verdict: **new** (2026-12-01T21:03:54.621642+00:00).
Citation: Boppana arXiv:1207.1824 Conjecture 1 (Aaronson, MathOverflow 31482); no proof found in the literature (lit_check.md, novelty_check.md); closest technique Asensio-Filmus-Garcia-Marco-Knauer arXiv:2505.08951 Thm 1.2

# DRAFT novelty review: lattice-sensitivity-zd-colorings

**DRAFT for the maintainer. Nothing here has been posted; the verdict is the maintainer's decision.**

Submission `e311c37a-db61-47df-b295-cb1fdccc5fcd` · claimed `SOLVED_FORMAL` · build `pass` · toolchain `leanprover/lean4:v4.37.0-rc1 / mathlib 31ce06eaadf4a200c0e1407c5f10953cf606b8f8`
Axioms reported by the worker: `Classical.choice, Quot.sound, propext` · payload sha256 `e2f01d3e14188b18fc8892d32c94fc16fe9dcdfbf13ee4a156d7536ccab358dc` · theorems `LatticeSensitivity.lattice_sensitivity_lower_bound`

## Ledger novelty notes (verbatim)

- lit_verdict: OPEN (med-high). MO 31482 (Aaronson). Huang 2019 does not settle it (domotorp on thread). Known: upper bound s=O(sqrt d) (d=2s^2-s colourings); lower bounds only with min-width k: Boppana s >= (1/k)(d/c_k)^{1/k}; via Boppana reduction + Huang: s >= d^{1/4}/k (folklore). No source proves s(C) -> infinity uniformly
- result_summary: PROVED (exactly as stated): Boppana arXiv:1207.1824 Conjecture 1 (attributed to Aaronson) -- there exist constants c, k such that every nontrivial 2-colouring C of Z^d (origin red, a blue point on each axis) satisfies d <= c s(C)^k -- holds with c = 2, k = 4; equivalently s(C) >= r(C) >= (d/2)^{1/4} where r(C) = max number of axes with a differently coloured neighbour. Two independent derivations (corner function + Nisan-Szegedy + telescoping + Huang; and the dual). Exact small cases: min s = 2 for d <= 6, >= 3 for d >= 11, >= 4 for d >= 48 (tight for the degree method); d = 7..10 open. NOT proved: the k*sqrt(d) example from MO 31482, which is conditionally FALSE given the 2026 superquadratic bs/s separation. True exponent in [1/4, 1/alpha].
- verification_level: 6.1 fidelity: Boppana Conj 1 quoted verbatim and matched; 6.2 novelty NEW (med-high); 6.3 three independent adversarial verifiers + two further readers, two independent derivations; 6.4 LEAN COMPLETE: lattice_sensitivity_lower_bound (exists x, d <= 3 * sens C x ^ 4), 0 sorry, axioms propext/Classical.choice/Quot.sound, Huang byte-identical to Mathlib Archive, Nisan-Szegedy variant proved in Lean; Lean statement fidelity FAITHFUL (separate verifier, 97%). Constant 2 informal only, constant 3 formal. STILL recommend human expert review of novelty before announcement.
- history (2026-11-27T18:33:38): Novelty: NEW (med-high). No k-free bound anywhere (MO thread ends 2019 with still open; Aaronson blog comments; citers of Boppana and HKP survey; product-graph Huang analogues need induced subgraphs of size > alpha, inapplicable). Must cite: Asensio-Filmus-Garcia-Marco-Knauer arXiv:2505.08951 Thm 1.2 (subcube restriction + Huang, Hamming sensitivity) as closest technique; telescoping = standard Newton forward differences. Consequence to state: OpenAI Lean-verified preprint (2026-09-25) bs >= s^alpha, alpha>2, + Boppana s4 reduction => nontrivial colourings with s(C)=o(sqrt d), so the sqrt d target is conditionally FALSE; true exponent in [1/4, 1/alpha]. Awaiting V2.

## Suggested verdict (DRAFT): `new`

The ledger's lit-check (OPEN, med-high) and the separate novelty re-check (`problems/lattice-sensitivity-zd-colorings/novelty_check.md`,
2026-11-27: NEW, med-high) found no proof of a uniform (min-width-free) polynomial bound anywhere: the MathOverflow
thread ends with Pálvölgyi's 2019-07-03 comment that the question is still open; Aaronson's Huang blog post and its 93
comments, his October 2026 post, the Semantic Scholar citers of Boppana's paper and of the HKP survey, and the Huang-type
papers on products of paths, Hamming and Cayley graphs contain no such result (their hypotheses cannot be met by the
$Z^d$ colouring setup). Earlier lower bounds all lose a factor of the min-width $k$ (best of order $d^{1/4}/k$). So this
is, to the lab's knowledge, the first proof of Boppana's Conjecture 1: `new`.

Context for the maintainer: the novelty check calls the proof a short combination of standard tools (Nisan-Szegedy,
finite-difference telescoping, Huang) and asks that it be presented as an observation/corollary of Huang's theorem that
has not been recorded; it names arXiv:2505.08951 Thm 1.2 as the closest technique, to be cited. The ledger still
recommends human expert review of novelty before any announcement. The literature was not re-searched for this draft.

Suggested citation: Boppana arXiv:1207.1824 Conjecture 1 (Aaronson, MathOverflow 31482); no proof found in the literature (lit_check.md, novelty_check.md); closest technique Asensio-Filmus-Garcia-Marco-Knauer arXiv:2505.08951 Thm 1.2

## Command the maintainer would run (not run by the drafting agent)

```bash
.venv/bin/python scripts/ledger.py review e311c37a-db61-47df-b295-cb1fdccc5fcd --novelty new --citation "Boppana arXiv:1207.1824 Conjecture 1 (Aaronson, MathOverflow 31482); no proof found in the literature (lit_check.md, novelty_check.md); closest technique Asensio-Filmus-Garcia-Marco-Knauer arXiv:2505.08951 Thm 1.2" --report /home/trbf/.claude/jobs/af042333/tmp/reviews/lattice-sensitivity-zd-colorings/novelty.md
```

