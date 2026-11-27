# Lit check: triangle-into-n-congruent-triangles (Erdős #634)

Checked 2026-11-27 by lit-checker.

```
VERDICT: PARTIALLY SOLVED. The prime case, including N=19, is solved. Full characterisation is open, but
         small N has been pushed out to a few hundred by AI-assisted, unrefereed work.
         The problem as scoped by the scout ("decide N=19") is SOLVED.
```

## Exact statement

erdosproblems.com/634 ($25), verbatim: "Find all $n$ such that there is at least one triangle which can be cut
into $n$ congruent triangles." Source: Soifer [So09c], "Is there anything beyond the solution?" (2009), 47–50.
This is the **"some triangle"** version. Mirror images are allowed, and tilings need not be edge-to-edge
(Beeson's convention). The "every triangle" version is the trivial square case. The related problem that asks
which triangles admit only square tilings is #633, and it is SOLVED (Beeson–Laczkovich–Zhang, arXiv:2604.03609,
site status "solved" 2026-04-06).

Site page (fetched 2026-11-27): status "open", last edited 30 Dec 2025, 0 comments, 2 proof claims. It still says
"it is not known if 19 has this property". The site has **not** been updated for the 2026 work below.

## CITATION(S)

- M. Beeson, G. Roşu, "Tiling a triangle into a prime number of congruent triangles", arXiv:2607.23453
  (v1 26 Jul 2026; v4 10 Nov 2026). **Theorem 42 / Cor. 43:** for prime N, some triangle can be N-tiled iff N=2,
  N=3, or N≡1 (mod 4). So 19, 23, 31, 43, … are impossible. "All the proofs in this paper have been formalized in
  Lean." An earlier version relied on incorrect proofs for two shapes; these were retracted and replaced in
  v2–v4. Not refereed.
- V. Bonfioli, github.com/ElVec1o/erdos_634_proof (release v3.2, 12 Sep 2026; README state 12 Oct 2026).
  Independent Lean 4 development. Its own description is "Not refereed… not audited by anyone outside the project".
  It claims:
  - the prime theorem, VERIFIED-internal (`PrimeCharacterization.prime_tile_count_iff`);
  - **every N ≤ 104 decided** (Lean `Frontier34Wrap.tileCount_iff_le_104`);
  - **every N ≤ 200 decided** (`Spectrum200g.tileCount_iff_le_200g`). Above 104 this is not human-audited.
  Stated answer for N ≤ 104: N is a tile count iff N ∈ {k², 3k², 6k², k²(a²+b²), 7m² or 11m² with m≥2,
  k²·s for s ∈ {28,44,63,77,84,88,99,126}}. Up to 200, add 143 and 189. 132, 135, 154, 156, 161 and 184 are
  excluded.
- D. Paliy, github.com/DenisUkranian/erdos-634-tilings (ChatGPT-assisted, unrefereed; pushed 2026-11-27).
  Census claims **every N ≤ 283 decided (141 positive, 142 negative); "next undecided count is 284"**
  (research/2026-11-19). The only other named open instances are the specific semiprime boards N = 3431 and
  N = 5063, which are "OPEN" as of 21–26 Nov 2026.
- J. P. Harries, "No triangle can be cut into nineteen congruent triangles" (GitHub jphme/math-problems, GPT-5.6-pro
  assisted). This is a proof claim on the site (2026-07-24) for all primes p≡3 mod 4, p>3. Beeson–Roşu say
  earlier AI-generated proofs "relied on the incorrect proofs" of the two retracted shapes, so this claim is suspect
  on its own. The question is moot given Beeson–Roşu v4 and Bonfioli.
- R. J. George, proof claim (2026-07-17; github Robertboy18/erdos-634-lean). Claims N=19, N=46 and primes ≡3 mod 4
  are impossible, conditional on literature results passed as explicit Lean hypotheses.

## WHAT REMAINS OPEN

- The full characterisation of admissible N. Composite and squarefree N are genuinely irregular: 28, 44, 63, 77,
  88, 99, 143 (=11·13), 207, 280, 330 and 4830 are tile counts, while 7, 11, 14, 21, 22, 70, 132 and others are not.
  Beeson–Roşu §9 show squarefree non-sum-of-two-squares N do occur (143, 330, 4830).
- **Smallest open N:**
  - With the AI-assisted unrefereed census taken at face value (Paliy): **N = 284**.
  - Using only Lean-kernel-checked (but externally unaudited) results (Bonfioli): ≤ 200 is decided, so the smallest
    open N is in 201–284.
  - Using only Beeson's own papers: many N in the hundreds are marked "?" in tables (e.g. 136, 280, 306, 465 in the
    isosceles-α table of arXiv:1206.2229v6 §14.3). Paliy has since decided 136 and 280.
- Each fixed N is decidable in principle. Beeson–Zhang commensurability (arXiv:2604.01314) plus the area/tiling
  equations reduce each N to finitely many (tile, target) pairs. Each pair is a finite jigsaw search (Beeson
  1206.2229 §15; Paliy notes Tarski decidability as well). So a single N is "a finite computation", but the search
  sizes are large.

## BEST KNOWN BOUNDS / PARTIAL RESULTS (chronological)

- Snover–Waiveris–Williams 1991 (Discrete Math 91:193–200): reptiles occur only for N = n², n²+m², 3n².
- Laczkovich 1995 (Discrete Math 140:79–94) and 2012 (DCG 48:330–372): shape classification of tilings. If the tile
  has incommensurable angles, the shapes fall into finitely many families: 3α+2β=π, γ=2π/3, and so on.
- Soifer 2009: N = n², 2n², 3n², 6n², n²+m² all occur.
- Beeson: no 7-tiling and no 11-tiling (arXiv:1811.09723, 2018/19). Paper series arXiv:1206.1974 (isosceles;
  accepted by *Integers*; v9 Oct 2026, Lean-verified), 1206.2229 (3α+2β=π; v6 16 Nov 2026), 1206.2230 and
  1812.07014 (equilateral: N>3 is never prime; v4 Nov 2026). **1206.2228 ("Triangle Tiling V") is WITHDRAWN.**
  Its "Theorem 1 is wrong", so its 2012 claims of "no 14-, 19-, 31-, 41-tiling" are void.
- Zhang, arXiv:2512.22696 (Dec 2025–Apr 2026): constructions for the 2π/3 cases, giving N = m²ab etc. This is
  [Zh25] on the site.
- Beeson–Zhang, arXiv:2604.01314 (Apr 2026): non-right, non-similar, incommensurable-angle tiles have commensurable
  sides.
- Beeson–Laczkovich–Zhang, arXiv:2604.03609: solves #633. They call #634 "in our opinion much harder".
- Beeson, arXiv:2607.19572 "No prime tiling of an isosceles triangle": WITHDRAWN (Lemma 9 wrong). The theorem was
  then proved by Bonfioli.
- Beeson–Roşu 2026: prime case closed, as above.

## QUERIES RUN (all 2026-11-27)

- curl erdosproblems.com/634, /forum/discuss/634, /forum/thread/634/proof-claims, /history/634,
  /forum/proof-claims/{69,130}/comments. WebFetch got a 403, so curl with a browser UA was used.
- WebSearch: "Beeson triangle tiling congruent triangles N=19 arXiv"; "\"congruent triangles\" tiling triangle prime
  4k+3 impossible 2026 arXiv"; "Zhang 2025 arXiv tiling equilateral triangle congruent triangles n^2ab Erdős 634".
  **All three were refused (session WebSearch budget exhausted); no results.**
- arXiv export API au:Beeson_M: HTTP 429 (rate-limited, no results).
- arXiv listing search "Beeson triangle" (all fields), which returned 11 papers (listed below).
- arXiv abs + PDF full text: 2607.23453, 2607.19572, 2604.01314, 2604.03609, 2512.22696, 1812.07014, 1206.2229,
  1206.1974, 1206.2228, 1206.2230.
- grep of the full texts for open/smallest/undecided/specific N (14, 15, 21, 22, 28, 30, 33).
- GitHub READMEs: ElVec1o/erdos_634_proof, ElVec1o/formalizing-triangle-tiling-in-lean, jphme/no19tiling,
  Robertboy18/erdos-634-lean, DenisUkranian/erdos-634-tilings (README, STATUS.md, research/2026-11-19/README.md).
- teorth/erdosproblems data/problems.yaml (entries 633 and 634).
- Beeson talk slides (michaelbeeson.com/research/talks/TriangleTilingSlides.pdf, Jan 2019).
- Not done: Google Scholar, zbMATH or Semantic Scholar forward citations for 634 specifically (Semantic Scholar was
  rate-limited); MathOverflow; Tao, Kalai and other blogs. Forward-citation coverage relies on the arXiv author
  listing and the cross-citations inside the 2026 papers, which cite each other densely.

## SOURCES CHECKED

- erdosproblems.com/634: statement as above. Status open; 19 listed as unknown; not updated since Dec 2025.
- erdosproblems.com/forum/thread/634/proof-claims: 2 claims (Harries, George), both "primes ≡3 mod 4 impossible",
  AI-assisted, 0 comments.
- erdosproblems.com/forum/discuss/634: 0 comments; comments suspended.
- arXiv:2607.23453 (Beeson–Roşu): prime case settled, Lean-formalised. Also gives squarefree tilings 143, 330, 4830.
- arXiv:2607.19572: withdrawn; Beeson says Bonfioli proved the theorem.
- arXiv:1206.2228: withdrawn; old 14/19/31/41 non-existence claims are void.
- arXiv:1206.2229v6: the 3α+2β=π case. Triquadratic 28-tiling; tables with "?" entries (136, 280, 306, 465).
  Section 15 says each N is decidable by finite search.
- arXiv:1206.1974v9: isosceles case. 2019-era statements ("45 least unknown" for the γ=2α tile; "no 2π/3 tilings
  for N<33") are now superseded.
- arXiv:1812.07014v4: equilateral target, N>3 not prime.
- arXiv:2512.22696 (Zhang): 2π/3 constructions and conjectures 1–5.
- arXiv:2604.01314 (Beeson–Zhang): commensurable sides.
- arXiv:2604.03609 (Beeson–Laczkovich–Zhang): solves #633 and remarks that #634 is "much harder".
- Bonfioli erdos_634_proof README: all N≤200 decided in Lean (unaudited beyond 104). Lists corrections to Beeson's
  "Triangle Tiling III" Theorem 14.
- Paliy erdos-634-tilings: census through 283, next undecided 284. N=3431 and 5063 are OPEN.
- jphme/no19tiling: deprecated repo; 6-page AI-assisted proof of the prime case.
- Robertboy18/erdos-634-lean: conditional Lean proof for 19, 46 and primes ≡3 mod 4.
- teorth/erdosproblems YAML: 634 "open" (last_update 2025-08-31); 633 "solved" (2026-04-06).

## NOTES

- The scout's tractability premise ("deciding N=19 by computer search") is **dead**. 19 is ruled out by Beeson–Roşu
  (Lean) and independently by Bonfioli (Lean), with two more AI-assisted claims on top.
- This is a crowded, fast-moving area. At least four groups (Beeson/Roşu/Zhang/Laczkovich, Bonfioli, Paliy,
  plus Harries and George) have pushed small-N decisions with heavy AI and Lean use since July 2026. The frontier
  moved from about 104 to 200 to 283 within weeks. Any small-N computational attack would compete directly with
  Paliy's active repo, pushed today, 2026-11-27.
- Do not trust the site status. The erdosproblems page still says "19 unknown" after these results.
- Warning about the literature: several Beeson results have been retracted (1206.2228, 2607.19572, Triangle
  Tiling III Theorem 14). Cite only the current versions.
