# D2(12,3) = 482 — A Verified Best-Known Binary Insertion-Deletion Code

**Md Mushfiqur Rahim** — Govt. Azizul Haque College, Bogura, Bangladesh
Official repository: https://github.com/MD-Mushfiqur123/discoveries-lab

## Result

A variable-length binary code with **482 codewords** (max word length 12, mixed lengths 0–12)
with minimum insertion-deletion (Levenshtein) distance **≥ 3** between every pair.
Best previously known to us: **480**. Published academic lower bound: **360** (Baker–Flack–Houghten 2008).

## Contents

| Path | What it is |
|---|---|
| `CLAIM.md` | Formal claim: hashes, priority timestamp, honesty notes |
| `witness/D2-12-3-482.json` | **The record witness** — 482 binary codewords |
| `witness/D2-12-3-481.json` | Our previous record (481) |
| `witness/previous-published-480.json` | The published 480 code (reference only) |
| `verifiers/verify_LCS_DP.py` | Independent verifier #1 — LCS dynamic program, all 115,921 pairs |
| `verifiers/verify_subseq_enum.py` | Independent verifier #2 — DP-free subsequence enumeration |
| `src/rle_mis.py` | The search algorithm that found 481 → 482 (run-length-structured MIS) |
| `src/rustkernel/` | Exact search kernel + independent validator (Rust, dependency-free) |
| `src/cuda/d2g_cuda.cu` | GPU port of the exact refill kernel |

## Verify the witness in 30 seconds

```bash
python3 -c "import json; print(len(json.load(open('witness/D2-12-3-482.json'))))"
# -> 482
sha256sum witness/D2-12-3-482.json
# -> 470a9c520024fb44be09d518fae2cc34a54f928ed6c87d85d24172505ed29831

python3 verifiers/verify_LCS_DP.py witness/D2-12-3-482.json
# -> 482 codewords, 115921 pairs checked | violations = 0 | VALID

python3 verifiers/verify_subseq_enum.py witness/D2-12-3-482.json
# -> VERIFIER-2 (subsequence enumeration, no LCS DP): violations = 0 | VALID
```

Method 1 uses longest-common-subsequence dynamic programming; method 2 uses direct
subsequence enumeration — they share no code. Both must report **0 conflicts**.

## Priority

Witness publicly disclosed **2026-12-16 12:52:12 UTC** (commit `84b7537`, branch `main`).

## Scope and honesty

- We claim **"largest known"**, not proven optimality. A computed upper bound is 839
  (per-length-slice reasoning after Kulkarni–Kiyavash).
- Exhaustive stability: all 7,709 single-word insertions, all 115,921 two-removals (exact
  refills), all 848,046 three-word insertions on the cheapest pool, and 35,208,615 four-word
  repairs (exact Rust kernel) — none reaches 483. Details in CLAIM.md.
- Any prior work reporting ≥ 482 will be gladly credited. Contact: GitHub.
