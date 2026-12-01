# Verification report

**Scope.** This covers check (a), statement fidelity, only. I did not check Steps 1–4, so nothing here certifies the proof. I have no file access, so no report file was written.

**What I could read.** Fetches returned a small model's extracts, so short quotations are verbatim and the rest is close paraphrase.

| Source | Access |
|---|---|
| 2301.12638, OQ 13 | Read in ar5iv, with the CTLN definition. Only v1 is listed. |
| 1804.01487, Conj. 2 | Read in ar5iv, with the CTLN and proper-source definitions. |
| 2209.07583, Conj. 10.2 | **Not read directly.** The PDF exceeds the fetch limit, and the ar5iv and arXiv HTML stop before Ch. 10. I have only a search extract and the abstract. |

## Statement fidelity: MATCHES OQ 13 (nonnegative-state reading)

Conj. 2's first clause also matches. Its second clause is not stated in the theorem, but it follows (issue 2). Conj. 10.2 matches only in its proper-source form.

### Comparison with the sources

| Item | Source | Theorem | Match |
|---|---|---|---|
| Source | "a node with no incoming edges" (2301) | "no incoming edge" | Yes |
| Proper | "at least one outgoing edge, j→k for k≠j" (OQ 13); 1804 agrees | "j→k" | Yes. If k=j, j would have an incoming edge, so k≠j is automatic. |
| Graph | "simple directed graph" (1804); W_ii=0 (2301) | Arbitrary digraph, W_ii=0 | Yes. No further graph restriction. |
| Weights | 0; −1+ε if j→i; −1−δ if not | Same, with the same edge-direction convention | Yes |
| Input | Constant θ>0 at all nodes | Same | Yes |
| Parameters | δ>0, 0<ε<δ/(δ+1) | δ>0, 0<ε<1 | Stronger, since δ/(δ+1)<1 |
| Nondegeneracy | Holds for almost all legal ε, δ | Not assumed | Stronger or equal |
| Conclusion | x_j(t) "tends to zero as t→∞" | x_j(t)→0 | Yes. A full limit, not a liminf or average. |
| Initial conditions | "regardless of initial conditions" | Every x(0)≥0 | Yes for firing rates (issue 1) |
| Parameter quantifier | CTLNs in general | All θ, δ, ε in range | Yes. Not "some parameters" or "small ε". |

### Edge cases
- **n=1:** no proper source exists, so the claim is vacuous.
- **n=2, j→k only:** covered.
- **j with several targets, or k also a source-fed node or sink:** covered, since the statement puts no condition on k beyond j→k.
- **Several proper sources:** covered one at a time.
- **x_j(0)=0 and x(0)=0:** both included.
- **Subgraph version:** 1804 has a separate fixed-point rule for nodes that are proper sources in G|σ. OQ 13 and Conj. 2 do not ask for a dynamic analogue, so nothing is missing.

## Issues found

1. **Initial conditions restricted to x(0)≥0. MINOR.** OQ 13 says "regardless of initial conditions".
   - 1804 types the activity as "x_i(t) ∈ ℝ≥0", and 2301 calls x_i a firing rate and works in the nonnegative orthant. So x(0)≥0 is the natural reading.
   - The theorem does not cover x(0)∈ℝⁿ with negative entries. The write-up should say so.

2. **Conj. 2 has a second clause. MINOR.** It reads "Proper sources always die **and are never active in an attractor of a network**." The theorem proves only the first part, and 1804 gives no formal definition of attractor.
   - Pointwise convergence alone puts every ω-limit set in {x_j=0}. It does not by itself exclude x_j>0 on a larger compact invariant set.
   - Given the theorem and Step 1, the gap closes as follows. Let K be a compact invariant set in the nonnegative orthant.
     - Complete bounded orbits satisfy S≥θ/(1+δ−δ/n), so on K, x_j≤η implies y_j≤0, for a fixed η>0.
     - The α-limit set of any orbit in K is invariant, and by the theorem it contains points with x_j<η. So there are t_m→−∞ with x_j(t_m)≤η.
     - From t_m on, x_j'=−x_j. Hence x_j(0)=x_j(t_m)e^{t_m}→0, and x_j=0 on K.
   - Add this corollary if you claim Conj. 2 in full.

3. **Conj. 10.2 is not proved as displayed. MINOR if disclosed, and it is.** The search extract agrees with the quoted display: j is "a source", with limit 0.
   - The literal version is false. For an isolated j, the point x_j=θ with all others 0 is a fixed point, because y_k=θ−(1+δ)θ<0 for k≠j. It is locally stable.
   - The proper-source reading is therefore the only viable one. Do not claim "Conjecture 10.2" without that qualifier.
   - **Unconfirmed:** the lead-in "We conjecture that **proper** sources die in general". The extract says only that the two related theorems relied on showing that sources die in a particular case and that this is conjectured in general. Check it in the PDF.

4. **"ε<1" wording. MINOR.** The theorem says "in a CTLN" with 0<ε<1, but 1804 reserves the legal range for ε<δ/(δ+1). State it as "for these weights, with 0<ε<1, in particular throughout the legal range".

5. **"Open" status. Not a fidelity defect.** OQ 13 says the general conjecture remains open as of January 2023.
   - My searches found no later proof or counterexample. The October 2025 domination paper (2510.05098) reportedly proves fixed-point results and says it has no precise formulation or proof of the flow of the dynamics.
   - This was not an exhaustive literature search.

## Verdict: CORRECT, for statement fidelity only

The theorem is the original problem OQ 13, not a special case, a weakened limit, or a restricted graph or parameter class. No FATAL or GAP-level mismatch was found. **No verdict is given on the proof.**

## Confidence in verdict (and why)
- **OQ 13: high.** The definitions, weights, parameters and limit were all compared. The residual ambiguity is negative initial states.
- **Conj. 2: high** on the wording. The second clause depends on an undefined notion of attractor.
- **Conj. 10.2: moderate.** I did not read Chapter 10, so its local definitions are unchecked.

**Top issues for the caller:** (1) state the nonnegative-state convention; (2) add the attractor corollary before claiming all of Conj. 2; (3) claim only the proper-source form of Conj. 10.2, and check its lead-in in the PDF.

Sources:
- [arXiv 2301.12638 (ar5iv)](https://ar5iv.labs.arxiv.org/html/2301.12638)
- [arXiv 2301.12638 (abstract)](https://arxiv.org/abs/2301.12638)
- [Same paper (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9915753/)
- [arXiv 1804.01487 (ar5iv)](https://ar5iv.labs.arxiv.org/html/1804.01487)
- [arXiv 2209.07583 (PDF, via search extract only)](https://arxiv.org/pdf/2209.07583)
- [arXiv 2510.05098](https://arxiv.org/html/2510.05098v1)
