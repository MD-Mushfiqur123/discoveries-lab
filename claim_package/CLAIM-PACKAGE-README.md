# Insertion-Deletion Code Records — Claim Package

By **Md Mushfiqur Rahim**. All witnesses re-verified on 2026-12-23 with multiple
independent methods before packaging.

## Records (new best-known public lower bounds)

| Problem | Ours | Previous published best | Improvement | Verifiers |
|---|---|---|---|---|
| D2(12,3) | **482** | 360 (Baker–Flack–Houghten 2008) | +122 (+33.9%) | 3 methods |
| D3(10,5) | **195** | 187 (Baker–Flack–Houghten 2008) | +8 | 3 methods |
| A3(8,3,5) | **174** | 161 (published table) | +13 | 2 methods |

Also included: `D3-10-5-188` (superseded by 195, first beat of the 187 bound).

Notation: `Dq(n,d)` = variable-length insertion-deletion correcting code over
alphabet q, longest word length n, minimum insertion-deletion distance d.
`A3(n,d,w)` = fixed-length constant-weight ternary code, length n, minimum
Hamming distance d, weight w. These are **lower bounds**, not optimality proofs;
upper bounds remain open.

## Witness files

- `witness/D2-12-3-482.json` — 482 binary words, maxlen 12, ID-distance ≥ 3
- `witness/D3-10-5-195.json` — 195 ternary words, maxlen 10, ID-distance ≥ 5
- `witness/D3-10-5-188-superseded.json` — 188 words (earlier record)
- `witness/A3-8-3-5-174.json` — 174 ternary words, length 8, weight 5, Hamming ≥ 3
- `witness/replicates/` — 7 further independent discoveries of D3(10,5)=195 by
  separate search jobs (different seeds), each independently verified

## Verification (final re-check 2026-12-23)

| Witness | Method 1 | Method 2 | Method 3 | Result |
|---|---|---|---|---|
| D2-12-3-482 | LCS-DP (`verify_LCS_DP.py`) | subsequence enumeration (`verify_subseq_enum.py`) | independent edit-distance DP (`verify_indep_editdp.py`) | all VALID, min dist 3 |
| D3-10-5-195 | LCS scroll DP (`src/d3_verify.py`) | edit-distance DP (`verify_indep_editdp.py`) | bounded recursive search (`verify_bounded_search.py`) | all VALID, min dist 5 |
| D3-10-5-188 | same three | | | all VALID |
| A3-8-3-5-174 | `a3_verify.py` (Hamming + weight) | independent Hamming checker (`verify_bounded_search.py`) | — | VALID, min Hamming 3, weight 5 exact |

Example: `python3 verifiers/verify_LCS_DP.py witness/D2-12-3-482.json 12 3`

## Source engines (`src/`)

- `d2tabu.c` — binary variable-length tabu search (D2 records)
- `d3_verify.py`, `d2_verify.py` — independent witnesses checkers
- `mk_graph_d3.c` — ternary conflict-graph builder (full symmetric scan)
- `a9tabu.c` — graph tabu search for A3/D3 hunts
- `a10tabu.c` — n=10 ternary engine (D3(10,5) records)

## Context

The 2008 tables of Baker, Flack and Houghten (Congressus Numerantium 186,
65–80; live version at cosc.brocku.ca/~shoughten/insdel.html) held these lower
bounds until now. A web sweep on 2026-12-23 found no public improvement of
these cells. Statements are limited to "new best-known public lower bound";
unpublished work may exist. Houghten's table email (houghten@brocku.ca) is the
official channel for table updates.
