# D2(12,7) beat attempt — notes

Target: beat Craftly's claim D2-12-7 = 16 binary words, insertion-deletion
distance >= 7, lengths <= 12. Goal: a verified 17-word code.

## Findings so far

1. Craftly's 16-word witness is VALID (independent Python LCS-DP verifier,
   `d2_verify.py`, all 120 pairs).
2. **The 16-code is extension-maximal**: `extend_check.py` exhaustively tested
   all 8190 candidate words (lengths 1..12) against the seed — not a single
   word is compatible with all 16 (`NOEXT`). So 17 requires replacing at
   least one seed word.

## Engine

`d2tabu.c` — bitset-accelerated tabu/penalty annealing:

- Full universe compatibility graph (8190 x 8190 bits, 8.4 MB) built once;
  every conflict query is a popcount (~10^6+ moves/s effective).
- Seed-loaded start (Craftly's 16 + 1 random word), freeze epochs: a random
  1/3 of seed words are freed and rebuilt each 30 s cycle (sawtooth T).
- When cost <= 2: **exhaustive 2-swap repair** via bitset intersection —
  if any pair of replacements finishes the code, it is found instantly.
- When cost == 1 and 2-swap fails: **guided 3-swap** (free one more slot,
  cascade of AND-masks).

## Status

- Local (3 seeds x 2 min): search consistently reaches cost = 1 (one
  conflicting pair) but no FOUND yet. The 2-swap repair being exhaustive
  and failing means these valleys need >= 3-word rebuilds.
- Hunt continues on GitHub Actions (`d2-hunt` workflow, 20 jobs x 350 min,
  self-chaining 24/7). Any FOUND is verified in-job by `d2_verify.py`
  before commit.

## Honesty

No beat claim until a witness passes `d2_verify.py` (method 1) plus an
independent second check. Craftly's 16-word witness is valid; unknown is
whether 17 exists.
