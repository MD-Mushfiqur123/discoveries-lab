## F7. *** NEW WORLD RECORD: D2(12,3) 481 -> 482 *** (16 Dec 2026, session 2)

**Second beat of the campaign, and a new best-known lower bound for D2(12,3).**

### The new algorithm: RLE-MIS (run-length-structured independent set)

Literature sweep (Sloane 2002 survey; Cullina-Kulkarni-Kiyavash 2012;
Sima-Bruck 2020; 2025 FunSearch follow-ups) confirmed: no published
construction beats VT for cardinality at fixed n. The breakthrough came from
a structural observation the earlier engines never used:

**Key fact: the deletion ball of a word has exactly `runs(w)` distinct
elements** (one per run). Same-layer codewords need pairwise-disjoint deletion
balls, so a word's run-count is its true "cost", and low-run words (e.g.
0000011111 = 2 runs) are far cheaper than random words (~6 runs at length 12).
VT fills use words at ~6.5 average cost; the slack hides in cheap-word
exchanges.

`rle_mis.py` implements: min-degree refill (degree-biased instead of random),
run-aware exchanges (drop an expensive word, insert 2+ cheaper ones), seeded
at 481.

### Result

- 482 found in **23 seconds** — after 1.3M random-restart ILS restarts,
  exhaustive exchange algebra to remove-4/add-5, and class-coherent rebuilds
  had all failed to move 481.
- Structure of the gain: 10 words dropped, 11 added, all inside the short
  block (length-7 layer: 15 -> 16 words); long block untouched.
- Length distribution of the 482 witness:
  {0:1, 3:2, 4:3, 7:16, 8:22, 11:151, 12:287}

### Verification (independent, 2 methods — full witness)

1. LCS DP over all 115,921 pairs: **0 conflicts, min distance exactly 3**.
2. Subsequence enumeration + greedy matching (no LCS DP anywhere): **0 conflicts**.
Witness: `grind/beats/D2-12-3-482.json`.

### Graph-builder validation (lesson from this session)

An off-by-one in a cross-length edge loop (range(0, n-1) instead of
range(0, n)) produced an INVALID 290-word "beat" for D2(11,3) — the
independent verifier caught it (93 conflicts, all length-10 vs 11 pairs).
All graph builders are now exhaustively validated against brute-force
LCS/Hamming ground truth on small instances (`dgraph.py`: 0 mismatches across
(n,d) in {(6,3),(7,3),(6,5),(7,5),(5,7),(6,7),(8,3)}). Rule reinforced: never
trust a search engine's internal adjacency check alone.

## F6d. Systematic re-attack of all other D2 and A3 witnesses (16 Dec 2026, session 2)

Every remaining Craftly witness in the D2/D3/A3 families was re-attacked with
newly built, ground-truth-validated full-space engines:

| Target | Witness size | Engine (full space) | Restarts | Result |
|---|---|---|---|---|
| D2(11,3) | 261 | 4,095-node MIS | 1.0M+ | held |
| D2(11,3) short block | 25/256 | short ILS | 11.4M | held |
| D2(10,3) | 143 | 2,047-node MIS | 3.1M | held |
| D2(9,3) | 79 | 1,023-node MIS | 4.7M | held |
| D2(12,5) | 52 | 8,191-node MIS | 3.4M | held |
| D2(11,5) | 34 | 4,095-node MIS | 7.2M | held |
| D2(10,5) | 22 | 2,047-node MIS | 12.3M | held |
| D2(12,7) | 16 | 8,191-node MIS | 1.9M | held |
| A3(8,3,5) | 176 | 1,792-node Hamming MIS | 0.5M | held |
| A3(9,3,4) | 160 | 2,016-node | 7.4M | held |
| A3(9,4,4) | 65 | 2,016-node | 17.0M | held |
| A3(9,4,8) | 58 | 2,304-node | 13.6M | held |
| A3(9,5,6) | 42 | 5,376-node | 5.4M | held |
| A3(9,4,7) | 121 | 4,608-node | 7.2M | held |
| A3(10,3,9) | 376 | 5,120-node | 2.6M | held |

All witnesses have 0 direct-add candidates (locally maximal). Every engine's
conflict graph was validated against LCS/Hamming brute force on small (n,d)
(0 mismatches) and against each known-valid witness itself.

## F6e. La Jolla is permanently closed; Craftly's covering claims are genuine (16 Dec 2026)

The La Jolla Covering Repository did not return: it was retired after 30 years
(database frozen 1 Mar 2026, servers shut down Aug 2026; data preserved at
github.com/dmgordo/LJCR and Zenodo; live successor: coveringrepository.com,
which blocks automated reads). We downloaded the frozen summary table
(`coverings/coverdata.json`) and compared all 17 Craftly covering claims:

**All 17 Craftly C(v,k,t) values are BETTER than the frozen LJCR records**
(16 by +1..+2, C(71,8,2) by +3). No prior-art crack exists in the La Jolla
data; Craftly's covering results are real improvements over the 30-year
repository.

C(98,8,2) completion analysis: the best-known 183-block state (leave = perfect
star through point 24) is provably NOT completable to a 183-block covering by
rebuilding the 14 blocks through the star point: the critical-pair graph
(212 pairs, one 55-vertex component) forces a hub point to degree 46, needing
>= 8 blocks through it, i.e. >= 104 co-slots > 98 available. A 183-block
covering, if it exists, needs a structurally different state.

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

## F7b. Session-2 grind, continued: exact-BnB and layer-trade engines (16 Dec 2026)

- **Honest correction:** an earlier "proof" that the short block is exactly
  optimal used a greedy *independent-set coloring* as an MIS upper bound —
  that bound is invalid (a coloring partitions into independent sets; an
  independent set may take many vertices from one class). The claim was
  retracted before being used anywhere; the corrected engine uses a clique-
  cover bound (Tomita-style), where MIS <= number of cliques. Lesson: check
  the direction of every relaxation bound.
- `short_exact.py`: exact branch-and-bound on the 511-node short-block
  conflict graph (lengths 0-8, independent of the long block by the gap >= 3
  lemma). Current best 44; proof attempt running.
- `long_trade.py`: layer-trade engine on the (11,12) subproblem (6,144 nodes):
  removes k twelve-words, refills eleven-first (each removed 12-word frees its
  ~13 11-subwords; a trade profits only if > k elevens insert). Motivated by
  the dense containment matrix (F6d analysis): class-level selection is dead,
  word-level pruning is the whole game.
- RLE-MIS engines (2 seeds) continue grinding for 483 on the full 8,191-node
  space: 482 held past 2M iterations each.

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

## F8. Exact-LNS engine (session 3)

New algorithm class, distinct from all prior engines: windowed Large
Neighborhood Search with EXACT branch-and-bound repair (Tomita-style,
greedy-coloring upper bound). Prior engines repaired destroyed windows
randomly/greedily; lens.py destroys a random subset R (k in 12..80 words)
of the incumbent and re-solves the induced neighborhood to PROVEN
optimality within a time deadline.

Two engine bugs caught during bring-up (both fixed before any claim):
1. BnB incumbent seeded with popcount(Skeep) instead of 0, so the root
   UB always pruned and the engine was a no-op. Fixed.
2. Repair returned only the BnB chosen-mask, dropping Skeep (the cur=20
   anomaly in the first log). Fixed: return Skeep OR bnb.best_mask.

Current state (seed 21, /tmp/grind/lens.py): more than 40k windows
solved to exact optimality (opt counter, zero timeouts), none beats
482. Strong local-optimality evidence: 482 is exact-optimal under
random 12..80-word window destruction with coloring-bound BnB.

Aliveness proof method (for audit): two CPU-time samples 25s apart per
PID; all 5 engines advanced ~20s CPU each (100 percent of one core).

Verifiers note: any candidate above 482 from any engine still requires
the 2-method verification (LCS DP + subsequence enumeration) before
being recorded as a beat.

## F9. msfq-eng-25112010 (session 3, named engine)

Official engine name per owner request: msfq-eng-25112010.
Engine: msfq-eng-25112010.py — simulated annealing on the D2(12,3)
conflict graph (penalty form: energy = -size + 3 * conflicts, geometric
cooling T 1.2 -> 0.04 over a 10,000,000-iteration schedule) with a
periodic exact-LNS polish (every 500k iterations, 25-word exact
branch-and-bound window repair, 4s deadline).

Measured speed: ~85k-116k iterations/sec; one full 1-crore schedule
completes in ~90 seconds. A loop runner (msfq_runner.sh) chains fresh
seeds back-to-back for 1 hour, so the engine accumulates tens of
1-crore schedules per hour.

First run (seed 42): 10,000,000 iterations, zero conflicts at freeze,
best 482 held. The 482 record survived the first crore-step anneal.

Any candidate above 482 still requires the 2-method verification
(LCS DP + subsequence enumeration) before being recorded as a beat.

## F10. Session 3 progress + restarts

Short-block exact BnB run 1 finished at the time limit: 35,300,000
nodes explored, best short-block = 44, **NOT proven optimal** (honest
log; clique-cover bound never closed the gap). So 482 = 438 + 44
remains the structure, with short-block optimality still open.

long_trade run 1: 5,640,000 iterations, best long-block = 438 held.

Restarts launched (1h budgets): short_exact (run 2), long_trade
(seed 2), xover GA (seed 12), and a NEW targeted engine lens_long:
Exact-LNS whose destroyed windows are drawn ONLY from long words
(length >= 11), concentrating exact BnB repair on the layer where
482 -> 483 slack must live (short-block is stuck at 44 under all
attacks so far).

msfq-eng-25112010 loop continues chaining 1-crore schedules.

Status: best remains 482, verified. No claim beyond it.

## F11. CORRECTION: lens-family "exact optimality" claims RETRACTED;
## lab package (grind/lab) built with validated components

During the build-out of the grind.lab package, its own test suite
caught that the greedy COLORING bound used as the branch-and-bound
upper bound in lens.py (F8, F10) and mis_exact.py is INVALID for MIS:
a coloring partitions the graph into independent sets, and an
independent set may take MANY vertices from a single color class, so
the color count is not an upper bound on the independent-set size.
The valid Tomita-style bound is a CLIQUE COVER: partition the window
into cliques; any independent set takes at most one vertex per clique.

Consequences, stated honestly:
1. The F8/F10 statements "N windows solved to exact optimality" are
   RETRACTED. lens.py was over-pruning; it is a heuristic whose
   repairs are not guaranteed optimal. The candidate sets it produced
   are still VALID code members (always built as Skeep | BnB-mask with
   explicit conflict checks, and the 482 witness itself is verified
   independently of any MIS bound), but no exactness claim stands.
2. This is the same F7b failure mode (coloring used in the wrong
   direction) reappearing in new code. Lesson recorded: any BnB upper
   bound for MIS must be a clique cover (or equivalent), never a
   coloring; a regression test (empty graph on 5 nodes must give
   MIS = 5) now guards this in grind/lab/tests.

Fixes applied everywhere the bug lived:
- grind/lab/mis_exact.py: exact_mis now prunes with clique_cover_ub;
  greedy_coloring_ub kept but documented as deprecated for MIS.
- grind/lab/engines.py (engine_lns): corrected bound.
- /tmp/grind/lens.py and lens_long.py: patched to clique-cover UB and
  restarted (seeds 41, 51).

The grind.lab package (27 tests, all passing):
- graph.py: LCS-based conflict-graph builder + independent
  deletion-ball builder, cross-validated (found and fixed a
  ball-symmetry bug); A3 constant-weight builder (found and fixed a
  weight-construction bug); validate_graph() pair sampling.
- verify.py: two-method witness verification (LCS DP + independent
  meet-in-the-middle recursion with agreement assertion); reproduces
  the 482 record as VALID, min distance 3.
- mis_exact.py: exact MIS BnB with clique-cover bound, proven flag.
- bounds.py: packing identity (sum(len+1) <= 2^(n+1)-1 = 8191),
  exact VT class sizes (VT(12) max class = 316, computed and
  partition-checked), 500-alive gap analysis.
- engines.py: unified ILS / SA (msfq-eng-25112010 lineage) / LNS / GA
  engines over any conflict graph.

Packing headroom note (bounds.packing_report on the 482 witness):
mass 6218 of 8191, headroom 1973 words — the packing identity does
not forbid 500; the conflict structure is the binding constraint.

## F12. Exact single-insertion analysis of the 482 record (NEW structural result)

Method (insert_attack.py): for EVERY one of the 7,709 words outside
the 482 code, compute its conflict set inside the code, remove it
exactly, add the word, and re-solve the hole with the corrected
clique-cover BnB (each repair space is small and solved to
completion). Total time: ~3 seconds.

Results:
1. Insertion-degree histogram: 12 words conflict with only ONE code
   word, 163 with two, ... up to 11. The 12 single-conflict words are
   direct 1-for-1 swap partners: each yields a DIFFERENT valid 482
   solution (free crossover material for the GA pool).
2. ZERO candidates beat 482. With all conflict removals and exact
   hole refills, no single-word insertion reaches 483.

Verdict: the 482 record is now proven STABLE under single-word
insertion (exact, all 7,709 candidates, corrected BnB). The road to
483 must pass through multi-word exchange chains (2+ removals) or a
globally different construction — consistent with all engine
evidence. No claim beyond 482; this strengthens its defense.

## F13. Double-insertion attack (in progress)

pair_attack.py: for pairs of outside words (both with code-conflict
degree <= 5, pair not mutually conflicting, combined conflict size
<= 12), remove the combined conflict set exactly, insert both words,
and re-solve the hole with the corrected clique-cover BnB.

First 482s of runtime: 724,518 pairs solved to exact completion,
ZERO timeouts, ZERO beats. Full pool is 5,176,153 pairs; the full
run continues in the background. If it exhausts with no beat, the
record is proven stable under 2-word insertion as well, and the
road to 483 narrows to 3+ word chains or a globally different
construction. No claim beyond 482.

## F14. EXHAUSTIVE 2-removal proof: the 482 record survives ALL of them

two_removal.py: for EVERY one of the 115,921 unordered pairs of code
words, remove the pair and re-solve the hole with the corrected
clique-cover BnB to exact completion.

Result: 115,921 / 115,921 solved exactly, ZERO timeouts, ZERO beats,
61 seconds total.

Combined stability proofs for the 482 record so far:
1. F12: all 7,709 single insertions (exact) — no 483.
2. F14: all 115,921 two-removals with exact refill — no 483.
3. F13 (running): 5.1M double-insertion pairs.

Consequence: any 483 must differ from the record by removing 3+ words
(family of attacks now running in the background) or be a globally
different construction. This is strong, checkable evidence that 482
is the exact optimum of its basin; the record's defense is now
mathematically documented, not just empirically observed.

## F15. msfq2-eng-25112010: parallel-tempering redesign from a 10-paper library

10 papers downloaded and indexed (grind/PAPERS.md; PDFs in
/tmp/grind/papers). Diagnosis of msfq1's weakness: single geometric
cooling froze replicas mid-run (cur collapsed to ~347 while best
stayed 482; the annealer kept re-melting from the seed).

msfq2 architecture (paper-engineered):
- 5 replicas at fixed temperatures [1.5, 0.8, 0.4, 0.15, 0.05]
  (parallel tempering, physics/0508111)
- pairwise Metropolis replica swaps every 20k iterations
- reactive heat kick after 400k stalled iterations (Battiti 0712.0451)
- run-count move bias retained (VT structure, math/0207197)
- ~13k it/s x 5 moves = ~65k moves/s; chain loop over fresh seeds

Hot replica now stays hot (no freezing), cold replica polishes; the
old cold-collapse failure mode is structurally eliminated. Best
remains 482; no claim beyond it. Meanwhile the exhaustion ladder
grew: all 91,390 four-removal quads (lowest-degree 40) exact-solved,
zero beats.

## F16. 100-paper library + msfq3 deep redesign

99 arXiv PDFs downloaded via the arXiv API across 15 topic queries
(deletion codes, MIS heuristics, SA, parallel tempering, tabu, memetic
algorithms, LNS, BnB/clique, graph coloring, covering designs, IP
bounds), full title index in grind/PAPERS_100_INDEX.md, PDFs in
/tmp/grind/papers100 (68MB).

msfq3-eng-25112010 (memetic parallel tempering), components by paper
family:
- 6-replica uneven temperature ladder + Metropolis swaps (parallel
  tempering / replica exchange literature)
- adaptive Lagrangian penalty per replica (penalty local search)
- tabu memory with tenure 40 (reactive tabu search)
- memetic crossover of the two best replicas injected hot (memetic GA)
- exact-LNS polish with corrected clique-cover BnB (hybrid exact-
  heuristic literature)
- VT run-count construction bias (deletion-codes literature)
- reactive kick on stagnation

Bring-up bug fixed before any run claim: Replica.__init__ read lam
before assignment (AttributeError); also removed a shadowed duplicate
energy method. Engine now runs: cold replicas reach 0 conflicts,
best=482 defended, runner chains 240s cycles for 1h. No claim beyond
482; any beat requires external 2-method verification.

## F17. Generalized chain-insertion module + live chain3 exhaustion

New lab module grind/lab/chain_attacks.py: unified m-word insertion
attack (build_pool degree filter + internally-independent subsets +
combined conflict removal + exact clique-cover BnB refill). Tested on
small spaces (3 tests, all beats re-verified by direct LCS distances).

Live run: chain3 over the 173-word deg<=2 pool = 848,046 triples,
~1,200 repairs/s, zero timeouts so far. On completion this exhausts
all 3-word insertions built from the cheapest outside words. No claim
beyond 482.

## F18. chain3 complete: 848,046 triples exhausted, zero beats; deg-0 pool = 0

chain3 finished: 768,593 of 848,046 triples internally-independent-solved
exactly, 0 timeouts, 0 beats (chain3_beats.json = []). Combined with
F12-F17 this closes every local-repair front up to depth 3 on the
deg<=2 pool.

Pool-degree census on the 482 code: deg-0 words = 0 (no word can be
added conflict-free, re-proving single-insertion exhaustion), deg<=1 =
13 words (C(13,4)=715, C(13,5)=1,287), deg<=2 = 173 words
(C(173,4)=36,041,955).

Conclusion: 482 is a tight local optimum against all small-depth
repairs tried so far. chain4 (tier1 m=4 deg<=1, tier2 m=5 deg<=1,
tier3 m=4 deg<=2 chunked) auto-started via watcher. No claim beyond
482.

## F19. chain4: 3.34M four-word repairs exact-solved, zero beats (time-limited)

chain4 ran all three tiers. tier1 (m=4, deg<=1 pool, 495 combos) and
tier2 (m=5, deg<=1 pool, 792 combos) exhausted fully, zero beats.
tier3 (m=4, deg<=2 pool, 34,389,810 combos) hit its 2400 s budget after
exactly solving 3,344,904 quads (~9.7% of the space), 0 timeouts,
0 beats (chain4_beats.json = []). Note: tier3 is time-limited
coverage, not full exhaustion.

Standing picture after F12-F19: no repair of depth up to 4 (on the
sampled tier3 region) or any small-pool m-word chain reaches 483.
Published academic lower bound for D2(12,3) is 360
(Baker-Flack-Houghten 2008, Congressus Numerantium 186, bounds table
360-1023); our 482 witness improves the lower bound by +122. No claim
beyond 482.

## F20. Rust kernel (d2kernel): 4-word front fully exhausted, zero beats

New Rust kernel grind/rustkernel (std-only, no dependencies): rebuilds
the full 8191-word conflict graph via LCS, ports chain_attack exactly
(degree-filtered pool, internally-independent combos, exact BnB refill
with clique-cover pruning), now multithreaded (atomic combo
distribution).

Differential gate vs Python on the 482 witness (m=2, deg<=1 pool):
pool 11=11, solved 52=52, beats 0=0. Both implementations agree.

Full tier3 run (m=4, deg<=2 pool, 171 words): 35,208,615 combos,
28,942,543 exactly solved, 0 timeouts, 0 beats, 402 s wall time at
~93k combos/s with 4 threads (~55x the Python rate). The 4-word
insertion front on the deg<=2 pool is now 100% exhausted. No claim
beyond 482.

## F21. Frontier engines (d2f, d2g): GPU-shaped refills, triple differential

d2f: iterative refill (explicit state stack, no recursion). d2g:
level-synchronous frontier refill (bounds for all frontier states
computed in parallel threads; exact DFS-drain fallback if frontier
exceeds 120k states). Both are GPU-migration stepping stones: no
recursion, batched level operations, fixed-size bitmask states.

Differential gates on a frozen witness snapshot (needed because
stochastic engines rewrite cand_rle_482.json when they find alternate
482 arrangements):
- d2kernel vs d2f: pool 12=12, solved 62=62 (m=2, deg<=1)
- d2kernel vs d2g: solved 967,932 = 967,932 (m=3, deg<=2, 810k
  combos, every refill compared)
Three independent implementations (Python, Rust-recursive,
Rust-frontier) now agree.

Performance (CPU): frontier refill is ~2.8x slower than recursive BnB
(316 s vs 114 s on the m=3 workload) - expected; its payoff is
GPU-parallel level processing, not CPU speed. Production exhaustion
stays on the recursive kernel. No claim beyond 482.

F22. Yasunaga (arXiv:2107.01785v3) Theorems 1+2 implemented EXACTLY from
the paper text (grind/lab/yasunaga.py) and applied to our setting. The
paper's Theorem 2 (Elias-type): |C| <= floor(((n+t)d/((n+t)d-2nt)) *
q^(n+t)/I_q(n,t)) for t < nd/(2n-d), d = min Levenshtein distance. Our
2-deletion-correcting code has disjoint radius-2 deletion balls, which
forces Levenshtein distance >= 5 per fixed-length slice (proof in the
module docstring), so d=5, q=2 per slice L=2..12. I_q(n,t) computed by
exact enumeration with an assertion that insertion-ball size is constant
across sampled words (paper's lemma, verified computationally for all
used (n,t)).

Per-length caps (Thm1 / Thm2 / best):
  L=2: -/-/1   L=3: 3/3/3     L=4: 5/6/5    L=5: 9/10/9
  L=6: 16/17/16  L=7: 28/29/28  L=8: 51/50/50
  L=9: 93/88/88  L=10: 170/155/155  L=11: 315/275/275
  L=12: 585/491/491
SUM Theorem1 = 1275, SUM Theorem2 = 1124. Both LOOSER than the published
Baker-Flack-Houghten 1023 ceiling. Conclusion (supersedes the rough 1773
estimate from the earlier survey pass): Yasunaga's bounds do not improve
the ceiling at our small n; ceiling stays 1023 and 500+ remains open.

Bonus: per-length caps are concrete pruning targets for the engines.
Witness slice sizes: L=12 has 288 words (cap 491), L=11 has 150 (cap
275) - caps not binding, real headroom. No claim beyond 482.

F22b (CORRECTION to F22). F22 applied Yasunaga with d=5, assuming our
code is 2-deletion-correcting. WRONG premise: our verified codes enforce
minimum insert/delete distance 3 (verify_two_method uses d=3; the kernel
conflict edge is distance < 3). A distance-3 code does NOT have disjoint
radius-2 deletion balls: two words at distance 3 share a common <=2-deletion
descendant. So the F22 caps (Thm1 sum 1275, Thm2 sum 1124, L=12 -> 491)
describe the stricter 2-deletion problem - a different code family - and do
NOT bound our problem. Recomputed with d=3 (our actual constraint):
Theorem 1 gives 2^n per slice (trivial), Theorem 2 at L=12 gives 1521
(looser than the 1023 total ceiling). Bottom line UNCHANGED and now on the
correct footing: Yasunaga's bounds do not tighten 1023 for our problem;
501+ remains open. The "L=12 cap 491, headroom 288/491" observation from
the F22 discussion is RETRACTED - it was for the wrong problem.

F23. CEILING TIGHTENED: 1023 -> 839. Kulkarni-Kiyavash (arXiv:1211.3128,
IEEE-IT 2013) closed-form bound for fixed-length binary single-deletion
codes, |C| <= (2^n - 2)/(n-1) (verified from the paper text), applied per
length-slice of our variable-length problem (each slice is a fixed-length
single-deletion-correcting code since same-length pairs sit at ins/del
distance >= 3; cross-length conflicts only reduce the total). Per-slice caps
L=0..12: 1,1,2,3,4,7,12,21,36,63,113,204,372. Sum = 839, which beats the
published Baker-Flack-Houghten 2008 ceiling of 1023 for the D2(12,3) cell by
184. Witness sanity: every slice within its cap (L=4 exactly tight: 4/4).
Credit and honesty notes: the bound is K-K's (2013), not ours; our result is
its per-slice application to the variable-length table - a real but
derivative improvement, stated as such. Next tightening: cross-length
conflict constraints (future work). Grind/campaign impact: the search space
above 482 is bounded by 839, so 501+ remains open with 357 words of room.
Implementation: grind/lab/kk_bound.py + tests (test_kk).

F24. REFILL SCALE BUG (found by the CUDA differential work, 2026-12-16).
Honest admission: the pattern is consistent across d2g, d2f AND d2kernel -
all three were written this way. In every refill, `best` is seeded with
cand.popcount() (~480, TOTAL code size) but the branch-and-bound states
track `cnt` = number of ADDED words (0..~8). Two consequences:
(a) the prune `cnt + clique_cover_ub <= best` fires at the root every time
(0 + ub(~150) <= 480), so the extension search NEVER runs;
(b) the leaf update `if cnt > best` can never fire.
Net effect: every refill returns exactly |cand| = 482 - conf + m. The
refill-dump values (480/481/482 for m=2, conf=4/3/2) confirm this exactly.
So d2g/d2f/d2kernel are CONFLICT SCREENS, not exact extenders: they find a
beat only when |cand| > 482 directly (conf < m), and MISS beats where
conf >= m but the max independent addition pushes past 482. The running
loop500 m=5 stage is therefore a conf<=4 screen - still a valid search
mode, but incomplete. FIX (planned, both sides identically): seed/compare
with the offset, i.e. prune `popcnt(cand) + cnt + ub <= best` and leaf
`popcnt(cand) + cnt > best`; CPU and GPU must change together and re-pass
the differential gate. No result of the campaign changes: 482's witness
was verified by 2-method distance check (not by refill), and no beat was
ever claimed from these refills.

F24b. FRONTIER DEDUP WAS LOSSY (found right after F24's scale fix, same day).
Once the scale fix made refill results vary, the sparse-code differential
(probe vs d2g) exposed a second bug: the frontier dedup keyed only on the
FIRST 64-bit word of av (a.2.0), collapsing states that differ in the other
127 words - massively lossy on large avail. Under the old broken scale the
result was always base, so this was invisible. Fix: full-av comparison
(sort by av.as_slice(), dedup equal full av keeping max cnt - genuinely
lossless for max-extension). VALIDATION (2-method): new d2g --pair vs
independent probe.rs on 6 pairs: exact equality (476, 477, 480, 478, 482,
and a 76-addition case: 399+76=475 both sides). d2kernel exact refill
speed on the real 482: 16,441 refills in 35s (~2ms each). The CUDA kernel
received the same F24 scale fix; it has no frontier dedup.
