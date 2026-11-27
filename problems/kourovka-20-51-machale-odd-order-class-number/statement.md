# kourovka-20-51-machale-odd-order-class-number

**Slug:** `kourovka-20-51-machale-odd-order-class-number`  
**Source:** E. I. Khukhro, V. D. Mazurov (eds.), Unsolved Problems in Group Theory. The Kourovka Notebook, No. 21 (arXiv:1401.0300v50, revised 2 Nov 2026). https://arxiv.org/abs/1401.0300  
**Source type:** Kourovka 20.51 (D. MacHale)

## Exact statement (verbatim from source, as recorded by scout)

\textbf{20.51.}
Is it true that for every odd integer $t > 3$ there exists a finite non-abelian group $G$ of odd order with exactly $t$ conjugacy classes?

## Notability evidence
D. MacHale question (20th issue, 2022); elementary.

## Known partial results (per scout)
Our quick check: every odd t in [5,400] is realized as k(G) for G = (F_q ⋊ C_m) x A with F_q ⋊ C_m a Frobenius group (q odd prime power, m odd, m | q-1, k = m+(q-1)/m) and A abelian of odd order (k multiplies).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Listed as unsolved (no * solution mark, no AI-solution sharp-mark) in the main part of Kourovka Notebook No. 21, arXiv v50 dated 2 Nov 2026. Our computation suggests the answer is 'yes' for all small t.

## Tractability notes (per scout)
Very tractable for computation; for a proof one needs, for every odd t, a construction. Simple Frobenius groups give t = m + (q-1)/m, i.e. need an odd m>=3 with m(t-m)+1 a prime power (Dickson-type, not provable directly), but the family of odd-order groups is much richer (Frobenius with non-cyclic kernels, extraspecial p-groups k=p^{2}+p-1 type formulas, direct products, semidirect products C_{p^a} ⋊ C_m with nonfaithful pieces). A covering construction with a clean number-theoretic argument (e.g. using q = p^k with k varying, or groups of order p^a q^b with explicit k) may well settle it. Good target.

## Scores (orchestrator, initial)
N = 2, T = 0.35
