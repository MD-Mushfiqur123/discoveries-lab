# Squares in Squares (Kaggle) — session status 2026-12-16

Competition: https://www.kaggle.com/competitions/squares-in-squares ($50k, deadline 2027-07-18)
Account: mdmusfiqurrahim (API token set — EXPIRE IT after use, settings > API)

## Scores (official, lower = better, metric = sum over 1000 puzzles of L/sqrt(n) - 1)
- v1 grid + Goebel strips: 24.0215
- v2 + Ellsworth records (176 SVGs) + Couzo certs (876) + jlevy witnesses (409) + L-ext/drop: 22.3312
- v3 + merge of 5 top public packings (hopper 22.06981 dominant): 22.0698
- Public-data ceiling: 22.069813. Target #1 "Cats and boxes": 22.0248 (gap 0.045)

## What beats the ceiling
- Public packings are rigid local optima (fault DP found 0 compositions on v3).
- sissa2.py = floater-unjam SA (the "481 recipe" for packing): compress box by delta,
  teleport a random square to unjam, SA (x,y,theta) with SAT-penetration + wall energy.
- Test runs (15-20s/puzzle) found 0 gains on n=26-29 — those already at records.
- Next: opportunity map (which n are NOT at world record), long-budget runs on
  Kaggle notebooks (9h quota), merge gains per puzzle.

## Repo layout (that repo: github.com/MD-Mushfiqur123/discoveries-lab)
- kaggle-squares-in-squares/ (tiagocabo, cloned to /tmp) — metric v17, merge.py, optimizer.py, fault_dp.py
- Workdirs: /workspace/sis (submissions v1-v4, kernels/ outputs, logs)
- Engine: sissa.py / sissa2.py (this folder)
- Tools: csv2cand.py (CSV -> candidate JSON for merge.py), analyze.py (per-puzzle score)

## Credentials note
Kaggle token stored at ~/.config/kaggle/kaggle.json in sandbox — user must expire it at
https://www.kaggle.com/settings after session.
