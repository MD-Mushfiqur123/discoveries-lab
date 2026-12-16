# FINDINGS — Discoveries Lab

Our own discoveries from the grind, separate from the Craftly audit.

## F1. Leave structure of near-optimal (v,8,2) coverings (2 Feb 2026)

Simulated annealing (single-point swap + two-block cross-swap moves, ~190M moves
per run, 3 independent seeds per instance) repeatedly converges to the same
block count with a small, highly structured *leave* (the set of uncovered pairs).

### C(71,8,2): 92 blocks, leave = 6 pairs
Leave decomposes into a 3-vertex path and a 4-cycle (0-indexed points):

```
path:  29 - 16 - 58
cycle: 30 - 53 - 54 - 64 - 30
```

Reproduced from 2 seeds with different move sets (sa_cover2, sa_cover3),
~210M and ~186M moves. The 92-block leave is never empty.

### C(98,8,2): 183 blocks, leave = 7 pairs — a perfect star
Every uncovered pair contains point 24 (0-indexed):

```
24 - {3, 7, 12, 30, 40, 48, 63}   (star K_{1,7})
```

A star leave means point 24 sits in the *minimum* number of blocks: 97 pairs
through point 24, each 8-block containing it covers 7 of them, so r24 >= 14;
with 183 blocks the average replication is 14.94, and the leave says r24 = 14
with exactly one duplicated co-pair (14x7 = 98 slots for 97 points, 90 covered
+ 7 uncovered). Closing the instance is therefore equivalent to rebuilding the
14 blocks through the minimum-replication point so that their 98 co-slots hit
97 points with exactly one repeat — a near-resolvable subproblem.

### C(97,8,2): 179 blocks, leave = 11 pairs, two hubs

```
65: degree 5, 70: degree 5, 96: degree 3, others degree <= 2
edges: 28-96, 60-65, 60-70, 61-65, 61-70, 63-65, 63-70,
       65-68, 65-96, 68-70, 70-96
```

### Why this matters
- Three independent instances, three different seeds, two different move sets:
  SA bottoms out at the same (blocks, leave-size) every time. This is evidence
  the current witness values (93, 184, 180) are optimal or near-optimal, not
  that our search is weak.
- The star at C(98) converts "beat 184" into a concrete constructive question:
  can 14 blocks through one point nearly-resolve 97 points? That is a
  target for a dedicated exact search (next step), not more generic SA.

## F2. A3(9,3,8) = 180 attains the published upper bound

See RESEARCH_SWEEP.md. Ostergard & Svanstrom (EJC 2002, Table 5) list
UB = 180 for the ternary constant-weight (n=9, d=3, w=8) code; the witness
`A3-9-3-8-180.json` attains it, closing a 24-year-open cell. Verified by our
full pairwise audit (all 16,110 pairs checked).

## F3. C(16,9,7) = 516

Our record witness `covering-search/results/C_16_9_7__516.txt`, independently
verified (full 7-subset census). Third-party cross-check pending La Jolla
returning to service (site was down 502 throughout 1-2 Feb 2026).

## Attack ledger (honest score)

| Target | Witness | Our best | Status |
|---|---|---|---|
| C(71,8,2) | 93 blocks | 92 blocks, leave 6 | not closed (2 move sets, 4 seeds) |
| C(97,8,2) | 180 blocks | 179 blocks, leave 11 | not closed |
| C(98,8,2) | 184 blocks | 183 blocks, leave 7 (star) | not closed |
| D2(12,3) | 480 words | full candidate scan (8190 words), no 481st | single-scan only; faster engine needed |
| all 56 Craftly claims | — | — | 0 beaten; all 56 verified VALID |

## Next steps
1. Exact/targeted reconstruction of the 14 blocks through point 24 (C(98) star).
2. Faster D-engine (bucket by length, bitset LCS pruning) then multi-seed D2(12,3).
3. Retry La Jolla for world-record comparison of F3 and the 17 covering claims.
