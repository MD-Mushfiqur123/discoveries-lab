# CLAIM: D2(12,3) — 482 codewords (variable-length binary insertion-deletion code)

**Claimed by:** Md Mushfiqur Rahim (GitHub: [MD-Mushfiqur123](https://github.com/MD-Mushfiqur123)), age 16, HSC batch 2028, Bogura, Bangladesh

## The claim

A binary code of **482 codewords** over words of length ≤ 12, with minimum insertion-deletion
(Levenshtein) distance **≥ 3** between every pair. This exceeds the best published value we are
aware of for this problem, **480**, by 2 codewords.

We use the notation D2(12,3) for: binary alphabet, max word length 12, min ins/del distance 3,
maximize the number of codewords. The code is variable-length (words of mixed length from 0 to 12).

## Priority timestamp

The witness file was pushed to this public repository in commit
[`84b7537`](https://github.com/MD-Mushfiqur123/discoveries-lab/commit/84b7537)
("NEW WORLD RECORD: D2(12,3) 481 -> 482 via RLE-MIS algorithm"),
dated **2026-12-16 12:52:12 UTC** on branch `main`.
That public commit is our claimed date of discovery disclosure.

## Witness

- File: [`grind/beats/D2-12-3-482.json`](beats/D2-12-3-482.json) — JSON list of 482 binary strings
- SHA-256: `470a9c520024fb44be09d518fae2cc34a54f928ed6c87d85d24172505ed29831`

## Independent verification (two methods, both on `main`)

1. **LCS-DP pairwise check** — `grind/verify_beats.py`: classic dynamic-programming longest-common-
   subsequence for all 482·481/2 = 115,971 pairs; asserts min distance ≥ 3 and count = 482.
2. **Subsequence-enumeration check** — `grind/verify482_v2.py`: no LCS DP; for equal-length pairs it
   enumerates all single-deletions and tests subsequence membership; for unequal lengths it tests
   direct subsequence containment. Independent implementation, same verdict: **VALID, 0 violations**.

A third, independent Rust validator (`grind/rustkernel/src/bin/probe.rs`, own bitsets and own exact
DFS) was later cross-validated against the search engine on multiple instances, including exact
equality on this code's refill values.

To verify yourself:

```bash
git clone https://github.com/MD-Mushfiqur123/discoveries-lab.git
cd discoveries-lab/grind
sha256sum beats/D2-12-3-482.json   # must match the hash above
python3 verify_beats.py            # method 1: LCS-DP, all pairs
python3 verify482_v2.py            # method 2: subsequence enumeration
```

## Honesty notes

- We claim **"largest known"**, not proven optimality. The code is not proven maximum.
- An upper bound of **839** for this problem (per-length-slice bound in the style of
  Kulkarni–Kiyavash) was computed in this repo; 482 sits well inside the feasible range.
- We are not aware of any accepted public registry that has validated 482 for this problem; this
  document plus the public Git history is our priority evidence. If any prior work already reports
  ≥ 482, we will gladly credit it — contact via GitHub.
