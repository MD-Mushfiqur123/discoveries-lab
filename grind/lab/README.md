# grind.lab — combinatorial code search laboratory

Research toolkit for the D2(12,3) deletion-code record campaign and
the Craftly claim attacks. Every component is cross-validated by the
test suite (`lab/tests/test_all.py`, 27 tests): two independent LCS
implementations, two independent graph builders, and regression tests
that guard known past mistakes (the coloring-as-UB trap).

## Modules

- `graph.py` — conflict-graph builders. `build_d2_graph(n, d)` for the
  binary variable-length space (8,191 words for n=12, empty word
  included), `build_a3_graph(n, w, k)` for ternary constant-weight
  spaces (Hamming metric), plus `validate_graph()` which samples pairs
  and cross-checks against direct distance calls.
- `verify.py` — two-method witness verification. Method 1: rolling-row
  LCS DP over all pairs. Method 2: independent meet-in-the-middle LCS
  recursion with an agreement assertion between the two
  implementations. `python -m grind.lab.verify witness.json` prints a
  JSON verdict. RULE: no beat claim without a VALID verdict here.
- `mis_exact.py` — exact maximum independent set via branch-and-bound
  with a clique-cover upper bound (the only valid direction), hard
  caps on time/nodes, and an honest `proven` flag.
- `bounds.py` — computable bounds: the deletion-ball packing identity
  `sum(len+1) <= 2^(n+1)-1` (8,191 for n=12), exact VT class sizes,
  cross-layer feasibility sampling, and a 500-alive gap analysis.
- `engines.py` — unified search engines over any conflict graph:
  ILS, simulated annealing (the `msfq-eng-25112010` lineage),
  exact-LNS with clique-cover BnB repair, and pool-crossover GA.

## History of caught bugs (why the tests look like this)

1. F7b: greedy coloring used as an MIS upper bound — invalid
   direction. Regression: empty graph on 5 nodes must return MIS = 5.
2. F11: the same trap reappeared in lens.py; fixed with
   `clique_cover_ub` and a validity test comparing the UB against
   brute-force MIS on random subgraphs.
3. Ball-graph symmetry bug and an A3 weight-construction bug, both
   caught by cross-validation tests during the lab build.

## Usage

```bash
cd grind
python3 -m unittest lab.tests.test_all          # 27 tests
python3 -m lab.verify beats/D2-12-3-482.json    # verify the record
python3 -m lab.show_bounds                      # (see bounds.py)
```
