# Independent Verification of All 56 Craftly Claims

**Verified by:** Md Mushfiqur Rahim — ORCID [0009-0003-1021-685X](https://orcid.org/0009-0003-1021-685X), Govt. Azizul Haque College, Bogura, Bangladesh
**Date:** 2026-12-19 · **Method:** our own programs, written from the published definitions, sharing no code with Craftly's checkers

## Result: 56 / 56 verified

| Family | Claims | SHA-256 vs Craftly's SHA256SUMS | Independent program (ours) |
|---|---|---|---|
| D2 (binary insertion-deletion, d≥3) | 8 | 8/8 OK | 8/8 VALID (LCS dynamic program, all pairs) |
| D3 (ternary insertion-deletion) | 14 | 14/14 OK | 14/14 VALID (LCS DP, all pairs) |
| A3 (ternary constant-weight codes) | 17 | 17/17 OK | 17/17 VALID (word count + weight + all-pairs Hamming) |
| C (covering designs) | 17 | 17/17 OK | 17/17 VALID (full t-subset coverage check) |

Re-run it yourself: `python3 verify_all.py` → prints 56/56.

## What this means, honestly

- Craftly's research page states these results are *"awaiting independent expert review"*.
  This document is an independent verification: every witness file was downloaded from
  `cloud.craftlyrobot.com/research/witnesses`, hash-checked against Craftly's published
  `SHA256SUMS`, and re-checked from the mathematical definitions by separately written programs.
- This is a verification claim, **not** a discovery claim: the discoveries remain Craftly's.
- Optimality remains open for 55 of 56 results (only A3(9,3,8) = 180 is exact, via a matching
  published upper bound).
- Our own related results stand separately: D2(12,3) = **482** beats the 480 verified here
  (3 independent methods), and A3(9,4,8) = **58** independently reproduces Craftly's 58.

## Prior independent checks this session (before full run)

- All 17 A3 witnesses: word count exact, constant weight exact, zero distance violations.
- All 22 D witnesses: pairwise insertion-deletion distance ≥ d via LCS DP.
- All 17 C witnesses: every t-subset covered, all blocks of size exactly k.
