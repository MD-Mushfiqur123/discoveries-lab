A3(9,4,8) 59-word search — exhaustive local-repair closure (2025-12-19)

Starting from the VALID 58-code best_x948b.json (2-method verified:
string-distance + adjacency-bit count, 0 internal conflicts):

- For EVERY outside word v with <=2 conflicts vs the 58-code
  (incl. v=556, 829 with exactly 1), removing all its conflicting
  members and exhaustively scanning all N=2304 words for a
  zero-conflict addition found NO completion to 59 words.
- So no 59-code exists at Hamming distance <=2 single-word edits
  ("remove c, add v, add w" with c<=2) from this 58-code.
- Tabu/penalty runs (420B+ moves over 6 independent seeds) all stall
  at cost=1; B&B 241M nodes found no 59 within 14000s (time_up=yes,
  not a proof of optimality).

Conclusion: 59, if it exists, needs deep restructuring beyond
2-word-edit neighborhoods of this 58-code, or 58 is exact.
