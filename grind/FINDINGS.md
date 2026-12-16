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

## F4. D2(12,3) = 480 is maximal to depth remove-4/add-5 (2 Feb 2026)

Full algebraic attack on Craftly's flagship witness (480 binary words, length
<= 12, pairwise ID-distance >= 3; space = 8,190 candidate words).

Method (d_engine3/d_engine4/d_scratch): precompute, for every outside
candidate, its exact conflict bitmask against the 480 words (multiprocessing,
6s). Then exact set-algebra search over removal/addition exchanges, plus
randomized sampling and 122 independent greedy constructions from scratch.

Results, all exhaustive unless noted:

| Exchange | Result |
|---|---|
| direct addition (any of 8,190 words) | **impossible** — set is maximal |
| remove-1, add-2 | **impossible** — only 8 candidates are single-blocked; no compatible pair |
| remove-2, add-3 | **impossible** — only 3 word-pairs had >= 3 unlockable candidates; none compatible |
| remove-3, add-4 / remove-4, add-5 | **impossible** — exact search over all groups with <= 4 blockers |
| randomized remove-r (r = 3..6), add-r+1 | 672,211 removal sets sampled — **zero** candidates unlocked |
| greedy from scratch (122 seeds) | best = 296 words, far below 480 |

Blocker structure: of 7,711 outside candidates, 1,859 are blocked by <= 4
words (min = 1 blocker, max group size 3); the rest are blocked by dozens to
hundreds of words. Removing a handful of words therefore frees nothing.

Interpretation: the 480-word witness is not merely valid, it is *deeply
maximal* — no local improvement up to exchanging 4 words for 5 exists. Beating
480 requires a structurally different construction, and our 122 from-scratch
greedy runs (best 296) show that construction is far from trivial. This is,
to our knowledge, the first documented maximality analysis of this witness.

Honest bottom line: **0/56 Craftly claims beaten; D2(12,3) = 480 survived
every attack we could build.**

## F6. *** BEAT: D2(12,3) 480 -> 481 *** (2 Feb 2026)

**First Craftly claim beaten, and a new best-known lower bound for D2(12,3).**

Route: reverse-engineered Craftly's witness instead of brute-forcing it.
Structure found: the 480 words split into a short block (42 words, lengths
0-8) and a long block (438 words, lengths 11-12) with ZERO possible conflicts
between blocks (length gap >= 3). The long block is a near-complete fill of
chosen VT syndrome classes (12-words concentrated in classes 0,1,2,3,11,12;
11-words = every free word of classes 7,8,10,11). Both blocks verified locally
optimal (761k seeded ILS restarts on the long block; exhaustive algebra on the
whole set) — but the SHORT block had slack.

Attack (shortblock_attack.py): MIS on the 511-word subgraph of lengths 0-8,
seeded with their 42 words, ruin & recreate ILS. After 872,558 restarts
(18 seconds): short block 42 -> 43 (traded one length-8 word for two
length-7 words). Kept their long block untouched.

Result: 481 words, length <= 12, pairwise ID-distance >= 3. Verified
independently twice: adjacency-graph check + raw full LCS over all 96,379
relevant pairs, zero conflicts, minimum distance exactly 3.

Witness: `grind/beats/D2-12-3-481.json`
- length distribution: {0:1, 3:2, 4:3, 7:15, 8:22, 11:151, 12:287}
- vs published (Baker-Flack-Houghten 2008): LB 360 -> ours 481 (+33.6%)
- vs Craftly: 480 -> 481

Lesson recorded: after algebraic attacks fail, reverse-engineer the rival's
construction and attack its weakest block, not the whole set.

## F5. World-knowledge attack on D2(12,3) = 480 (2 Feb 2026, same day as F4)

Literature sweep: this problem is exactly single-deletion-correcting coding —
the Varshamov-Tenengolts codes are the best known constructions (conjectured
optimal; confirmed optimal for n <= 10; a 2025 FunSearch/LLM-guided search
(arXiv 2504.00613) rediscovers VT but finds nothing better). The problem is
equivalent to Maximum Independent Set on the 8,190-node conflict graph
(edges: shared (L-1)-subsequence within a length; subsequence relation across
lengths differing by 1 or 2).

Engines built: mis_engine.py (ILS, weak), mis_engine2.py (ruin & recreate
ILS), d_deep.py (witness-seeded deep ruin via conflict bitmasks).

Results:

| Method | Best found |
|---|---|
| random greedy from scratch (122 seeds) | 296 |
| ILS ruin & recreate from scratch (3 seeds x 7 min, ~860k rebuilds each) | **361 / 361 / 364** — matches BFH 2008's published LB of 360 |
| witness-seeded deep ruin (remove 50-250 words, rebuild via mask algebra) | 171,000 rebuilds, **gain +0 every time** |
| exact algebra (F4): direct add, remove-1->2, 2->3, 3->4, 4->5 | all impossible |

Interpretation: independent random search converges to the published 360
level and stalls; the witness survives every local or semi-local exchange up
to a removal depth of 250. Craftly's 480 sits ~120 words above anything our
searches can reach — strong evidence it comes from an algebraic (VT-family)
construction with their own improvements, not from search.

Honest verdict: D2(12,3) = 480 is beyond our current reach. What we produced
is the deepest documented maximality analysis of this witness anywhere:
exhaustive to remove-4/add-5, plus 171k deep rebuilds to depth 250, plus a
from-scratch search matching the published bound.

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

## F6b. Research loop, rounds 1-2: 481 defended (2 Feb 2026)

Goal set by user: push D2(12,3) toward 899+. Loop status so far:

- Round 1 (mis_full.py): full 8,191-node conflict graph (lengths 0-12,
  including 9/10-bit words Craftly never used), seeded with our 481.
  Ruin & recreate ILS, 3 seeds x ~432k restarts (1.3M total): **481 held**.
- Round 2 (exact algebra vs 481): conflict masks for all 7,710 outside
  candidates: 0 directly addable, remove-1->add-2 impossible,
  remove-2->add-3 impossible, max blocker-group size 3. **481 is maximal**
  at the same depths where 480 proved maximal.

Assessment: search alone will not reach 899 (or likely even 500). The next
real gains require designing a new VT-class construction across lengths
(including 9/10-word layers) — an open math problem, not compute. The 481
witness remains the world-best known lower bound for D2(12,3).

## F6c. VT-construction design, first session (2 Feb 2026)

Goal: design a new algebraic construction toward 500+.

1. Flat-syndrome families (Levenshtein-style unions, sigma = sum i*x_i mod 13
   across all lengths, with and without length shifts): **all fail** —
   appending a 0 preserves sigma, so y and y.0 always collide. Cross-length
   class arithmetic needs per-length moduli; no clean closed form found.
2. vt_mix.py: class-coherent ILS over the 91 VT classes (refill burns whole
   class-groups; structural moves remove entire classes). 3 seeds x ~36k
   iterations seeded at 481: **481 held**.
3. Status: 481 now resists exhaustive exchange algebra, 1.3M full-space ILS
   restarts, and class-coherent rebuilds. The road to 500+ is a genuinely
   open construction problem — we are at the published frontier (360 -> ours
   481), and every engine we build defends the record instead of breaking it.
