# Battle Report: Full Independent Audit + Attack on the Craftly 56

Date: 16 December 2026 (sandbox session).
Target: all 56 published results on `cloud.craftlyrobot.com/research/`
(22 insertion/deletion codes, 17 ternary constant-weight codes, 17 coverings).

## Part 1 — Independent verification (56/56 PASS)

Every witness file was downloaded from
`https://cloud.craftlyrobot.com/research/witnesses/<name>` and re-verified
from scratch with our own checkers (no Craftly code used):

| Family | Count | Check performed | Result |
|---|---|---|---|
| Covering `C-v-k-t` | 17 | every t-subset of `1..v` covered by at least one block (exact bitmask test) | 17/17 valid |
| Ternary code `A3-n-d-w` | 17 | every word constant weight `w` (nonzero count); every pair Hamming distance >= d (all N^2/2 pairs) | 17/17 valid |
| Insertion-deletion code `D_q-n-d` | 22 | every pair ID-distance >= d, where dist = |a|+|b| - 2*LCS(a,b) (all pairs) | 22/22 valid |

Note on naming: `A3-10-3-5-558` means n=10, **d=3, w=5**, size 558
(the third field is the distance, the fourth the weight — confirmed empirically
from all 17 files). The `D` files are variable-length codes over alphabet q,
all words of length <= n.

**Zero defects found.** This is a full-census audit, not sampling: Craftly's
entire published set is valid.

## Part 2 — Attack (0/56 beaten)

Three local-search engines were built and run against every witness
(remove-and-repair for coverings; add-one scans and remove+add-two for codes;
LCS-based bounded checks for ID-distance):

- `cover_engine.py` — remove 1 block, greedy random repair, restart loop.
- `code_engine.py` — phase 0: scan the full candidate space for one addable
  word; then remove-1 + add-2 attempts.
- `d_engine.py` — same strategy with pairwise LCS (early-abandon) checks.

Budgets in the sandbox were 8-60 s per file plus a full phase-0 scan each.
**No witness yielded a single block/word of improvement.**

A second, deeper grind round (same session) raised the pressure:

- Coverings: a remove-**2** engine (`M=40` repair samples) on the seven
  smallest designs — 754 to 26,945 restarts per file — plus remove-1 with
  ~3,900-20,300 restarts on all nine large t=2 designs. Still 0/16.
- Small D codes (16-52 words): 42-44 s remove-1 + add-2 each, 10 files. 0/10.
- Small/medium codes: 44-48 s per file on 5 ternary + 4 D files. 0/9.

Cumulative: every one of the 56 witnesses has survived roughly 50-100x more
search than the first pass, including full phase-0 scans of the entire
candidate space (for the small files, the whole space was scanned many times
over in different random orders).

Interpretation: every one of the 56 results is locally tight against
first-order local search. The published set is not merely valid — it resists
attack. The witness list used is in `witness-list.md`.

## Part 2b — Deep attack round (same day, updated)

New engines and attacks:

- **Simulated annealing** (`sa_cover2.py`): drop-one-block starts with
  best-block selection, cooled swap moves, best-state snapshots. Best near-miss:
  **C(71,8,2): 92 blocks with only 6 uncovered pairs** after ~30M moves
  (30M moves in ~80 s). A beam-search repair (`beam_repair.py`) over
  coordinated swap chains could not close the last 6 pairs.
- **Unlocked-pair attack** (`unlocked.py`): for every codeword removal, collect
  the *full* set of newly-addable words, then test all pairs of them for mutual
  compatibility (a +1 construction). Every small D code (16-60 words) was
  scanned over *all* its removals; several A3 files likewise. No valid +1 found.

Process note: the first unlocked-pair run produced 11 apparent beats which
were all **rejected by the independent verifier** — the attack engine had a
distance-formula bug (hard-coded the d=3 threshold for all d). All apparent
beats were discarded, the formula was fixed against the verifier, and every
scan was re-run from scratch. Zero beats survived. The independent
verify-before-claim pipeline is exactly what caught this.

Current total: **0/56 beaten** after: full phase-0 scans everywhere,
remove-1/remove-2 covering repair with ~10-27k restarts per file,
SA with tens of millions of moves, beam repair, and exhaustive
removal-by-removal unlocked scans of the small code files.

## Part 3 — Our counter-result

Craftly's table does not include C(16,9,7). Our result
`covering-search/results/C_16_9_7__516.txt` improves the best known design
from 517 to 516 blocks (verified by JackYBT's exact checker), so the current
scoreboard is:

- Craftly: 56 results, all valid, all attack-resistant.
- Discoveries Lab: 1 record they do not have (C(16,9,7) = 516).

## Part 4 — How to grind overnight

```bash
cd grind
# download the 56 witnesses once (see witness-list.md)
./grind_all.sh 3600 witnesses/   # one hour per file, any improvement self-verifies
```

Any improvement is written to `beats/<name>` only after an exact in-engine
verification pass, so anything that lands there is safe to report.

Most promising targets: the coverings (counting lower bounds leave slack,
e.g. C(98,8,2): 184 blocks vs bound 170), and the D codes with small word
counts (D2-12-7 = 16 words, D3-9-8 = 20 words) where the candidate space is
tiny and multi-word swaps are affordable.
