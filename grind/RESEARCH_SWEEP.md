# Research Sweep: Craftly's Claims vs Published World Tables

Date: 16 December 2026. Method: web search + primary-source lookup
(Östergård & Svanström 2002 PDF fetched and read; Houghten tables fetched
directly from cosc.brocku.ca; hectorfarahani/covering-designs cloned).

## 1. Ternary constant-weight codes (A3) vs Östergård–Svanström (EJC 2002)

Their Table 5 gives exact values and bounds for all A3(n,d,w) with n ≤ 10,
which covers every one of Craftly's 17 A3 claims.

| Craftly claim | Published bounds (2002) | Verdict |
|---|---|---|
| A3(10,3,5) = 558 | 522 – 664 | inside, no prior beat |
| A3(10,3,6) = 948 | 876 – 1343 | inside |
| A3(10,3,7) = 1218 | 960 – 1834 | inside |
| A3(10,3,8) = 797 | 760 – 900 | inside |
| A3(10,3,9) = 376 | 325 – 400 | inside |
| A3(10,4,5) = 232 | 204 – 288 | inside |
| A3(10,4,7) = 394 | 380 – 420 | inside |
| A3(10,5,6) = 96 | 75 – 120 | inside |
| A3(8,3,5) = 176 | 161 – 214 | inside |
| A3(9,3,4) = 160 | 153 – 166 | inside |
| A3(9,3,5) = 340 | 336 – 403 | inside |
| A3(9,3,6) = 484 | 411 – 642 | inside |
| **A3(9,3,8) = 180** | **171 – 180** | **matches published UB → closes a 24-year gap; exact value now 180** |
| A3(9,4,4) = 65 | 63 – 72 | inside |
| A3(9,4,7) = 121 | 120 – 126 | +1 over published LB |
| A3(9,4,8) = 58 | 56 – 63 | inside |
| A3(9,5,6) = 42 | 40 – 48 | inside |

No published lower bound exceeds any Craftly A3 claim → no prior-art crack.
Notable: A3(9,3,8) = 180 attains the 2002 upper bound; the witness we
verified independently settles this entry exactly.

## 2. Insertion-deletion codes (D) vs Houghten (2008 tables, mirrored at MathBases)

Houghten's tables are explicitly variable-length (n = longest codeword), so
Craftly's comparisons were fair. Spot bounds relevant to Craftly's claims:

| Craftly claim | Houghten bounds | Verdict |
|---|---|---|
| D2(12,3) = 480 | 360 – 1023 | LB improvement 360→480, legitimate |
| D2(12,7) = 16 | 15 – 35 | inside |
| D2(12,5) = 52 | 45 – 175 | inside |
| D3(9,8) = 20 | 18 – 67 | inside |
| D3(6,4) = 60 | 55 – 112 | inside |

All 22 D claims fall inside the published bound intervals; none is beaten by
a published lower bound. MathBases is the same Houghten data (same author),
so no second source exists there.

## 3. Coverings vs other 2026 hunters

- **hectorfarahani/covering-designs** (GPU local search, 23 improvements,
  records stood 14–30 years): zero parameter overlap with Craftly's 17
  covering claims (their targets are C(29..76, ...) with different (v,k,t)).
- **JackYBT/improved-covering-designs**: zero overlap (checked earlier).
- **numaro.tech** four improvements: t=4/7/8 rows only — no overlap.
- La Jolla live repository: down (bad gateway) during this sweep; the frozen
  March 2026 archive remains our baseline. A live check remains open when
  the site returns.

## Conclusion of the sweep

- 0 of 56 claims can be cracked by prior art: every Craftly value sits at or
  above the published lower bounds in all three families.
- One positive finding FOR Craftly: A3(9,3,8) = 180 hits the published upper
  bound exactly — their witness, which we independently verified, closes a
  gap that had been open since 2002.
- The remaining crack routes are: live La Jolla comparison (site down), and
  beating their lower bounds computationally (ongoing).
