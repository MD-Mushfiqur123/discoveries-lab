# A3(8,3,5): Craftly 176 Stability Ladder (machine-verified, 2026-12-18)

Seed: Craftly's verified 176-witness (grind/a3/craftly-A3835-176-witness.json).
Question: can we reach 177 by removing k words and adding k+1 (a "lift")?
Facts: 1616 non-code words. Zero words are conflict-free (no single add).
Conflict-list distribution of non-code words: 1:4, 2:68, 3:166, 4:314, 5:487, 6:448, 7:129.

Exhaustive results (each rung fully enumerated, no sampling):

| Rung            | Space searched      | Result |
|-----------------|---------------------|--------|
| drop1 + add2    | 176                 | FAIL — no 177 |
| drop2 + add3    | C(176,2) = 15,400   | FAIL — no 177 |
| drop3 + add4    | all triples of positions; need 4 cands with clist ⊆ U | FAIL — ZERO triples have pool >= 4 |
| drop4 + add5    | C(176,4) = 38,630,900 | FAIL — ZERO quads have pool >= 5 |
| drop4 + add6    | same run            | FAIL — ZERO quads have pool >= 6 |
| drop5 + add6    | C(176,5) = 1,328,902,960 | FAIL — ZERO quints have pool >= 6 |
| any set S, |U|<=7 | clique-DFS, 1.5M nodes | FAIL — bestgain=0 |
| any set S, |U|<=8 | clique-DFS, 9.4M nodes | FAIL — bestgain=0 |
| any set S, |U|<=9 | clique-DFS, 56.7M nodes | FAIL — bestgain=0 |
| any set S, |U|<=10 | clique-DFS | RUNNING (a8clique10) |

General form: a lift = compatible set S of non-code words, drop U = union of
their conflict lists; new size = 176 - |U| + |S|. Beat needs |S| > |U|.
The union-budget clique-DFS (a8clique.c) covers ALL drop-k rungs at once.
BUG NOTE: first clique-DFS run had `int keep = U[0]` truncation (u64 -> 32
bits) which corrupted backtracking state and produced a FALSE "FOUND 177";
the independent Python verification caught it (union was 8, not 6). Fixed to
uint64_t; the verified result is FAIL at budgets 7/8/9.

Key structural fact: for a drop-set U, any addable word must have its entire
conflict list inside U (cands.py / small_cands.json: 238 words with |clist|<=3).
The ladder shows Craftly's 176 is an extremely tight local optimum: even
4-word lifts have no feasible pool. Each failed rung is evidence (not proof)
that A3(8,3,5) = 176 may be exact.

Tools: swap177b.py (drop1/drop2 rungs), swap3add4.py (drop3 rung),
mkcands.py + a8lift.c (drop4 rung, C engine), a8lift5.c (drop5 rung).
All deterministic; graph space = C(8,5)*2^5 = 1792 words, conflict = Hamming < 3.
