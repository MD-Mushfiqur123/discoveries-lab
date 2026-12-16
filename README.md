# discoveries-lab

Personal research lab: attacking combinatorial design records
(covering designs, constant-weight codes, insertion-deletion codes).

## Contents

- `covering-search/` — covering design attacks.
  - `results/C_16_9_7__516.txt` — **our record: C(16,9,7) = 516 blocks**
    (previous best 517, verified by an exact third-party checker).
  - `data/virgin_targets.csv` — 1,352 un-attacked (v,k,t) targets mined from
    the frozen La Jolla archive.
  - `attack.py` — generalized remove-and-repair engine.
  - `check_covering.py` — exact covering checker.
- `grind/` — full audit + attack of all 56 Craftly results.
  - `BATTLE_REPORT.md` — results: 56/56 verified valid, 0/56 beaten so far.
  - `cover_engine.py`, `code_engine.py`, `d_engine.py` — the three engines.
  - `grind_all.sh` — overnight runner for laptop grinding.
  - `witness-list.md` — the 56 witness filenames.
