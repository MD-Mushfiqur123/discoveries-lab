# Research Notes — A₃(8,3,5) Hunt (2025-12-18 session)

Target: Craftly claim A₃(8,3,5) = 176. Beat needs a witness of size **177**.
Definition: ternary words, length n=8, constant weight w=5 (values 1/2), min Hamming distance d=3. Space = C(8,5)×2⁵ = **1,792** words. Conflict iff Hamming ≤ 2.

Notation check: A₃(n,d,w) follows Östergård–Svanström; the earlier session table entry "A3(8,3,5), space 1,792" fixes (n,d,w)=(8,3,5), w=5 — NOT w=3 (w=3 gives space 448; that wrong graph was built first and discarded).

## 1. Literature (EJC 2002, verified)

- Östergård & Svanström, "Ternary Constant Weight Codes", EJC 9(1), #R41, 2002. DOI 10.37236/1657. Table of exact values/bounds for n ≤ 10.
- Table 3 (paper): **A₃(8,3,5) ≥ 161** — C₇-cyclic code, 23 orbit representatives × 7 shifts.
- We reconstructed the 161-word code from the printed orbit reps (`a835_161.py`) and independently verified: 161 words, all weight 5, min Hamming distance = 3, 0 violations. Saved as `seed_a835_161.json`.
- Paper's Table 5 (main bounds table) entry for (8,3,5) could NOT be fetched (PDF fetch truncated before Section 5). Open item: confirm the published upper bound for (8,3,5). If published UB = 176, then 177 overturns a published UB; if UB > 176, Craftly's 176 is only their own search result. Either way a verified 177 is a genuine improvement of the published lower bound 161.
- Johnson-type UBs computed by us (Theorems 9/10 of the paper) are weak (~198) for these parameters; Corollary 13 (distance-counting) does not rule out M=177. So no published proof blocks 177.

## 2. Graph and engines

- Conflict graph: N=1,792, pairs = 1,604,736, conflicts = 40,320, **45-regular** (hand-checked: same-support ≤2 value mismatches = 15 partners; share-4-supports all-match values = 30 partners; total 45). Symmetric, no self-bits. Built by `a3835.py` → `a3835.adj` (d2graph binary format: uint32 N, uint32 W64, N×W64 uint64 LE adjacency) + `a3835.adj.words`.
- Structure: words = (support, value-pattern); supports = 56 groups of 32.

## 3. Search results (lower bounds found, machine-checked candidates)

| Method | Best size | Note |
|---|---|---|
| d2mis ILS from scratch | 159 | plateau |
| d2mis ILS from 161-seed | 164 | plateau, 1.3M iters no gain |
| **a8kick SA (support-kick + random refill)** | **171** | 3 workers live, 4h budget |

- Plateau 164 broken by SA with structured kicks: drop all chosen words of 1–2 random supports, or 1–30 random drops, refill mixing random free takes (70%) with min-degree greedy (30%).
- a8kick = `a8kick.c` (this branch, grind/a3/). ~1.3M iters/25s/core on this graph.
- Current bests saved as `best_a8k1/2/3.json` (candidates only — NOT claims).

## 4. BUG FOUND (honesty record): exactmis pruning bound is unsound

- `exactmis.c` bounds MIS by the number of greedy **color classes of the conflict graph**. This is backwards: color classes of the conflict graph are independent sets; an independent set can take many vertices from one class (star graph K1,4: 2 colors, MIS = 4 → valid branches pruned).
- Correct usage for MIS: color the complement (clique cover), or use a different bound.
- Consequence: any exactmis output must NOT be used as an optimality proof. No published claim ever used exactmis results (D2(12,7) subA sealing was done by exhaustive 1-swap/2-swap Python scans — unaffected). exactmis processes were stopped; keep the tool only as a heuristic.

## 5. Next steps for the paper / hunt

1. Fetch Östergård–Svanström Table 5 row (8,3,5) (retry full PDF, or Bogdanova Serdica 26 (2000) 5–12 tables for d=3).
2. SA grind to ≥176; if 177 witness found: 2-method audit (independent pairwise Hamming checker + fresh engine recheck) before any claim.
3. Fallback construction path: orbit-based hybrid (C₇-cyclic skeleton like the published 161 + SA on value patterns).
4. Paper 1 material from this session: published-LB table verification method, SA-with-structured-kicks algorithm, unsound-bound cautionary note, exact graph statistics.

## 6. UPDATE — published bounds confirmed (Bogdanova, Serdica Math. J. 26 (2000) 5-12)

Fetched and read: G. Bogdanova, "New bounds for the maximum size of ternary constant weight codes", Serdica Math. J. 26 (2000), 5-12. Table 3.1 (d=3), w=5 block (columns OCR-reordered; sane order = Lower, Upper, lexicode size):

| n | LB | UB | her lexicode |
|---|----|----|--------------|
| 5 | 3 | 4 | 4 |
| 6 | 15 | 24 | 24 |
| 7 | 47 | 84 | 70 |
| **8** | **106** | **224** | **148** |

- So published chain: Bogdanova 2000 LB 148 (lexicode) → Östergård–Svanström EJC 2002 LB **161** (C₇-cyclic) → Craftly 176 (own search, unpublished?) → **our SA 171 (live)**.
- No published UB below 177 is known to us: Bogdanova UB = 224; Johnson-type ≈ 198; Corollary 13 does not exclude M=177. **A verified 177 witness = new published-record lower bound.**
- Fetched via https://www.math.bas.bg/serdica/2000/2000-005-012.pdf
