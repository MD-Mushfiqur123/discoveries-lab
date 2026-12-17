# Level-1 attacks: q-ary variable-length ID codes

Targets (Craftly claims vs published bounds, Houghten live table 2008):

| target | Houghten bound | Craftly | beat needs |
|---|---|---|---|
| D2(12,7) | 15-35 | 16 | 17+ |
| D3(9,8)  | 18-67 | 20 | 21+ |
| D3(7,6)  | 21-37 | 22 | 23+ |
| D3(7,5)  | 24-43 | 26 | 27+ |

Space: all q-ary words of length 0..n INCLUDING the empty word
(Houghten's convention; confirmed by matching D2(4,2)=21 and D2(2,2)=5
exactly with our engine). Conflict iff ins/del distance
|u|+|v|-2*LCS(u,v) <= d-1.

## Pipeline

- `d2graph q n R out.adj` — builds the full conflict graph by pairwise
  banded-LCS with early abandon; writes bitset adjacency + `.words` file.
- `mis2 out.adj seconds tag` — ILS max-independent-set (kick + greedy
  min-degree refill + restarts); saves `best_<tag>.json` (candidate only).

## Validation performed

- D2(4,2) small instance: our exact/ILS result = 21 = Houghten table.
- D2(2,2): our analysis = 5 = Houghten table (empty word included).
- Craftly's D2-12-7-16 witness: 0 pairwise violations by 2 methods
  (independent Python LCS-DP and our C graph) — witness is valid.

## Honesty rule

best_<tag>.json is a CANDIDATE. Any beat claim (17/21/23/27+) requires
the full C(M,2) pairwise audit by 2 independent methods before it is made.
