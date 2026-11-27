# meunier-stable-kneser-chromatic-number

**Slug:** `meunier-stable-kneser-chromatic-number`  
**Source:** AimPL: Albertson conjecture and related problems (AIM workshop problem list), http://aimpl.org/albertson/ (Problem 8.1, Shira Zerbib); Meunier's conjecture (2011).  
**Source type:** AIM workshop problem list (AimPL Albertson conjecture and related problems), Problem 8.1

## Exact statement (verbatim from source, as recorded by scout)

We define generalized Kneser graph $KG_s(n,k)$ by its vertex set containing every size-$k$ subset $K \subset [n]$ with $s\leq |i-j|\leq n-s$ ($\forall i,j\in K$), and its edge set containing every disjoint pair. Is it true that for $n > sk$, the chromatic number $\chi(KG_s(n,k)) = n - sk +s$?

## Notability evidence
Meunier's conjecture (2011) generalising Lovász and Schrijver; many papers (Jonsson, Chen, Frick, Daneshpajouh-Meunier-Mizrahi, Chen-Parker-Zerbib).

## Known partial results (per scout)
True for even s (Chen 2015), s >= 4 and n large (Jonsson), k=2 (Daneshpajouh-Meunier-Mizrahi), and (Chen-Parker-Zerbib, arXiv:2607.12912, Jul 2026) s=3 with n large, and k=s=3.

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open for odd s >= 3 and small n relative to k (e.g. s=3, k>=4, n not large; odd s>=5, n small). As of Jul 2026.

## Tractability notes (per scout)
Specific small open instances (e.g. s=3, k=4, n=13..?) are finite: upper bound by explicit colouring is known, lower bound needs non-colourability with n-sk+s-1 colours, checkable by SAT for small graphs (number of 3-stable 4-subsets of [13] is modest). Full resolution needs topology; computational verification of the remaining small range is plausible and could combine with the 'n large' results if their threshold is explicit.

## Scores (orchestrator, initial)
N = 3, T = 0.2
