# Reverse-Engineering Craftly's Search Technique (forensic, from witness structure)

**Date:** 2026-12-19 · Analysis of the 56 recovered witness files

## Evidence

1. **A3-9-4-8 (58 words):** zero-position histogram {6,6,6,6,6,6,8,7,7} — near-balanced
   per-class sizes; **0 complete cyclic orbits** (51 partials). Confirms the code is
   asymmetric, built by stitching ~9 per-class binary codes of size ~6-8, not from
   group/algebraic constructions (matches our exact 45-word cyclic-orbit ceiling proof).
2. **D2-12-3 (480):** length histogram {0:1, 3:2, 4:3, 7:13, 8:23, 11:151, 12:287} —
   a length-11/12 core (438 words) plus 42 short words. Classic **shortening +
   short-word augmentation** signature.
3. **Our 482 (independent):** lengths {0:1, 3:2, 4:3, 7:16, 8:22, 11:151, 12:287} —
   statistically the same architecture. Two independent searchers converged on the
   same construction family.
4. **C-55-9-2 (48 blocks):** point frequencies {7:13, 8:38, 9:3, 10:1}, mean 7.85 —
   near-regular but not perfectly balanced → local search, not an algebraic design.
5. **Our 58 vs their 58: overlap = 1 word of 58.** Fully independent searches, same value.

## Reconstructed pipeline

1. Parallel stochastic local search (annealing/tabu family), short fixed budget per
   problem per worker (their page: 60 s/worker), breadth across many problems.
2. D-family: build the long-word core at n and n-1, then augment with all short words
   that keep the distance constraint (short words are nearly free in insertion-deletion
   distance).
3. A3-family: per-zero-position binary codes, near-balanced class sizes, stitched.
4. C-family: local search toward regular covering designs.
5. Verification: two independent programs per result (their page states this).

## Conclusion

Their per-problem algorithm is the same family as ours — no exotic technique is visible
in the witnesses. Their edge is **breadth**: many machines × many problems × fixed time.
Per problem, our engine matches or exceeds theirs (D2(12,3): ours 482 > their 480;
A3(9,4,8): both 58, essentially disjoint codes).
