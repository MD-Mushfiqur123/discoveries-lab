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
| drop5 + add6    | C(176,5) = 1,859,528,920 | RUNNING (a8lift5) |

Key structural fact: for a drop-set U, any addable word must have its entire
conflict list inside U (cands.py / small_cands.json: 238 words with |clist|<=3).
The ladder shows Craftly's 176 is an extremely tight local optimum: even
4-word lifts have no feasible pool. Each failed rung is evidence (not proof)
that A3(8,3,5) = 176 may be exact.

Tools: swap177b.py (drop1/drop2 rungs), swap3add4.py (drop3 rung),
mkcands.py + a8lift.c (drop4 rung, C engine), a8lift5.c (drop5 rung).
All deterministic; graph space = C(8,5)*2^5 = 1792 words, conflict = Hamming < 3.
