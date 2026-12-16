# HANDOFF — Discoveries Lab (D2(12,3) campaign)

Read this fully before doing anything. Everything needed to continue with
ZERO context loss is in this package.

## Who / where

- User: Md Mushfiqur Rahim, 16, grade 11, Bogura, Bangladesh.
  Reply in Bangla/Banglish, address as "tumi" (NOT "tui").
- GitHub repo: `MD-Mushfiqur123/discoveries-lab`
  (clone path convention: `/workspace/github__MD-Mushfiqur123__discoveries-lab`)
- Working branch: `vibe/lab-setup` — PR #3 is open with all of this work.
- Session date of this work: 2 Feb 2026.

## The big picture

Craftly (cloud.craftlyrobot.com/research, a student team) published 56 claims
improving published bounds: 22 binary insertion/deletion codes (D), 17 ternary
constant-weight codes (A3), 17 covering designs (C). All 56 witnesses were
downloaded and independently verified VALID by us (zero defects). Goal:
beat their claims with our own discoveries.

## RESULTS SO FAR (verified)

0. **BEAT: D2(12,3) 481 -> 482 (NEW WORLD RECORD, session 2)** — found by the
   new RLE-MIS algorithm (`rle_mis.py`: run-count = deletion-ball size =
   true word cost; min-degree refill + run-aware exchanges). Verified 2
   independent ways (LCS DP 115,921 pairs 0 conflicts; subsequence
   enumeration 0 conflicts). Witness: `grind/beats/D2-12-3-482.json`.
   All other D2/A3 witnesses re-attacked with validated full-space engines
   (millions of restarts each): all held. La Jolla permanently closed
   (see FINDINGS F6e): all 17 Craftly covering claims beat the frozen LJCR
   records, so no prior-art crack there. Score vs Craftly: 1/56 beaten (D2-12-3),
   our record 482.
1. **BEAT: D2(12,3) 480 -> 481** — our record, world-best known lower bound
   (published was 360, BFH 2008). Witness: `grind/beats/D2-12-3-481.json`
   = `beats/D2-12-3-481.json` in this package. Verified 3 ways:
   adjacency graph, raw full LCS over 96,379 pairs (0 conflicts),
   min ID-distance exactly 3. Score vs Craftly: 1/56 beaten.
2. **481 is MAXIMAL**: exhaustive algebra — 0 of 7,710 outside candidates
   directly addable; remove-1->add-2, remove-2->add-3 impossible;
   blocker-group sizes max 3. Also survived 1.3M full-space ILS restarts
   (mis_full.py) and class-coherent rebuilds (vt_mix.py).
3. **Negative theorems** (documented in FINDINGS.md F6c): flat-syndrome
   Levenshtein-style unions across lengths all fail, because appending 0
   preserves sigma (y and y.0 always collide).
4. **Structure of Craftly's 480** (reverse-engineered): short block
   (42 words, lengths 0-8) + long block (438 words, lengths 11-12),
   zero possible cross-block conflicts (gap >= 3). Long block = near-complete
   fill of VT syndrome classes (12-words: classes 0,1,2,3,11,12 mod 13;
   11-words: every free word of classes 7,8,10,11 mod 12). The BEAT came from
   improving their weak short block 42 -> 43 (shortblock_attack.py),
   keeping their long block.
5. Covering near-misses (C(71,8,2) 92 blocks/leave 6, C(97,8,2) 179/11,
   C(98,8,2) 183/7-star): leave structures in FINDINGS.md F1.
   La Jolla repository was DOWN (502) all session — retry for world records.
6. Our own earlier record: C(16,9,7) = 516 (in repo `covering-search/`),
   independently verified.
7. A3(9,3,8) = 180 attains the published UB — closes a 24-year gap
   (positive finding FOR Craftly, in RESEARCH_SWEEP.md).

## Score vs Craftly: 1/56 beaten (D2-12-3), 55/56 stand.

## Key files in this package

- `FINDINGS.md` — full research log F1-F6c (READ FIRST)
- `RESEARCH_SWEEP.md` — all 56 claims vs published literature
- `BATTLE_REPORT.md` — earlier attack log
- `witness-list.md` — the 56 witness filenames
- Engines: `d_engine3.py` (exact mask algebra), `d_engine4.py` (systematic
  remove-3/4), `d_deep.py` (deep ruin via masks), `d_scratch.py` (greedy),
  `mis_engine2.py` (ruin&recreate ILS), `mis_seeded.py` (long-block ILS),
  `mis_full.py` (full 8,191-node ILS), `vt_mix.py` (class-coherent ILS),
  `sa_cover3.py`, `shortblock_attack.py` (THE beat engine),
  `loop_runner.py` (overnight auto-promote loop), `verify_beats.py`
  (independent verifier — ALWAYS use before claiming anything),
  `grind_all.sh`
- `beats/D2-12-3-481.json` — OUR WORLD RECORD
- `witnesses/` — all 56 Craftly witnesses + checksums
- `masks/` — precomputed conflict bitmasks (vs 480 and vs 481) and saved
  SA states
- `logs/` — all run logs

## How to continue (next-session playbook)

1. Clone the repo, copy this package's contents into `grind/` (masks, logs,
   witnesses go to `/tmp/grind/witnesses/` if engines expect that path —
   engines read `/tmp/grind/witnesses/` and `beats/`).
2. Verify the 481 record first: run the LCS checker against
   `beats/D2-12-3-481.json` (must report 0 conflicts, min distance 3).
3. Open problems, in promise order:
   a. Push 481 higher (482+): full-space ILS with bigger budgets
      (`mis_full.py <seed> <seconds>`) — slow, each +1 is a new record.
   b. Design new VT-class construction for 500+: the open math problem
      (FINDINGS.md F6c documents what fails). 91 classes, per-length
      class choices; Craftly's mix is the best known example.
   c. Covering near-misses: C(98) star leave (FINDINGS F1) — targeted
      exact reconstruction of the 14 blocks through the min-replication
      point.
   d. Retry La Jolla (ljcr.dmgordon.org) — was down; world-record
      comparisons pending.
4. User's standing goals: beat more of the 56, honest verification ALWAYS
   (two independent methods before claiming), user wants to eventually
   notify Craftly with the audit + record.

## Gotchas (learned the hard way)

- Always verify beats with INDEPENDENT code (a distance-formula bug once
  produced 11 false "wins"; the verifier caught them).
- `pkill -f <pattern>` kills the bash running it if the pattern appears in
  the command line — kill by PID from `ps aux` instead.
- Engines read witnesses from `/tmp/grind/witnesses/` — recreate that path
  from `witnesses/` in this package if missing.
- Empty word "" is part of the space (length 0) — Craftly includes it;
  it conflicts only with length-1/2 words.
- ILS refill bug pattern: deletion-sphere groups must be DEDUPED, else
  self-loop edges corrupt the adjacency graph.
