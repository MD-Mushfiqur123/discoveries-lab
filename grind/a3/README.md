# A3(10,5,6) hunt — support-reduction engine (own design)

Target: beat Craftly's A3(10,5,6) = 96. Beat means a witness of >= 97 valid
ternary words (length 10, exactly 6 nonzero positions, values 1/2, pairwise
Hamming distance >= 5), verified by 2 independent methods before any claim.

## Mathematical core (verified this session)

- Every valid code has at most 2 words per support (the 6 nonzero positions).
  Proof: two words with the same support conflict iff their value vectors
  differ in <= 4 of 6 positions, so same-support words need value distance
  >= 5, and a binary code of length 6 with min distance 5 has at most 2 words.
- Cross-support conflict rule: for supports A, B with s = |A∩B| shared
  positions and a_dis differing values on them,
  Hamming = 2(6-s) + a_dis. So s <= 3 is always safe; s = 4 conflicts iff
  a_dis = 0; s = 5 conflicts iff a_dis <= 2.
- Therefore the whole search space reduces to: 210 supports, each
  empty / single value / one of 224 distance>=5 value pairs.

## Engines

- `a3_sa.c` — simulated annealing + ILS restarts over the reduced space
  (~250k moves/s single core, ~90x the Python prototype). Seeds xorshift
  from the tag. Writes `best_<tag>.json` (word list) only when
  `total_conf() == 0` (valid state).
- `a3_hunt.py` — original full-space ILS (13,440-node conflict graph,
  bitset MIS + kick/refill), kept for diversity.

## Build & run

```bash
gcc -O3 -march=native -o a3_sa_c a3_sa.c -lm
./a3_sa_c 14400 c1            # seconds, tag
python3 a3_hunt.py 14400 w1   # seconds, tag
```

## Witness rule (absolute)

`best_<tag>.json` files are candidates only. A claim of A3(10,5,6) >= 97
requires the full C(97,2) = 4656-pair audit by 2 independent methods
(exact pairwise Hamming + an independent checker), 0 conflicts.
