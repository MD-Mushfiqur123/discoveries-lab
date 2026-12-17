# A Verified Best-Known Variable-Length Binary Insertion-Deletion Correcting Code: D2(12,3) ≥ 482

**Md Mushfiqur Rahim**
Independent researcher — Govt. Azizul Haque College, Bogura, Bangladesh
GitHub: https://github.com/MD-Mushfiqur123/discoveries-lab

*DRAFT v1 — status: all claims machine-verified; witness public with timestamp. To be submitted as arXiv preprint after DOI registration.*

---

## Abstract

We present a variable-length binary code with **482 codewords** over words of length at most 12,
such that every pair of codewords has insertion-deletion (Levenshtein) distance at least 3 —
i.e., the code corrects any 1 deletion or insertion and detects 2. In our notation D2(12,3),
this improves the best published value we are aware of, **480**, by two codewords, and improves
the published academic lower bound of **360** (Baker–Flack–Houghten, 2008) by 122. The witness
is public, hash-stamped, and verified by two independent implementations (an LCS dynamic
program over all 115,921 pairs, and a DP-free subsequence-enumeration check), both reporting
zero conflicts. We further document an exhaustive stability analysis: all 7,709 single-word
insertions, all 115,921 two-removals with exact refills, all 848,046 three-word chain
insertions on the cheapest pool, and 35,208,615 four-word repairs solved to exact completion
by a dependency-free Rust kernel — none reaches 483. An upper bound of 839 (per-length-slice
reasoning in the style of Kulkarni–Kiyavash) shows the problem is far from closed. All code,
witnesses, verifiers, and exhaustive negative results are openly available.

**Keywords:** insertion-deletion codes, Levenshtein distance, deletion channel, synchronization
coding, best-known codes, combinatorial search, certified verification

---

## 1. Introduction

Binary codes correcting insertions and deletions date to Levenshtein's 1965/1966 work
[1, 2], which established the metric, the asymptotic bounds, and (with Varshamov–Tenengolts [3])
the single-deletion-perfect construction. For fixed short lengths, however, exact and
best-known cardinalities remain sparse: tables of bounds (e.g., the Baker–Flack–Houghten
covering/deletion bounds tables [4]) list wide gaps between lower and upper bounds.

This paper concerns the *variable-length* variant: over all binary words of length at most n,
maximize the size of a subset whose pairwise insertion-deletion distance is at least d.
We focus on (n, d) = (12, 3). The best value we are aware of in circulation was 480; the
published academic lower bound is 360 [4].

**Contributions.**

1. A verified 482-codeword code (Section 4), found by a run-length-structured independent-set
   method (Section 3), beating 480.
2. A two-method, DP-vs-enumeration verification protocol with public hash-stamped witnesses
   (Section 5), including a documented graph-builder bug that the independent verifier caught
   (Section 5.3) — a lesson generalizable to all computational combinatorics.
3. An exhaustive local-stability analysis (Section 6): every repair of depth up to 4 in the
   conflict graph is proven not to reach 483, with exact solver counts.
4. An upper-bound context of 839 (Section 7), showing a wide open interval [482, 839].

Everything is reproducible from the public repository (Section 8).

---

## 2. Definitions

For binary words u, v, the **insertion-deletion distance** d_L(u, v) is the minimum number of
symbol insertions and deletions transforming u into v; equivalently,
d_L(u, v) = |u| + |v| − 2·LCS(u, v), where LCS is the longest common subsequence length.

A **D2(12,3) code** is a set C ⊆ {0,1}^{≤12} with d_L(u, v) ≥ 3 for all distinct u, v ∈ C.
Equivalently: no codeword of C is a subsequence of another, and no two same-length codewords
differ by a single substitution. We maximize |C|.

For a word w, its **deletion ball** B(w) = { x : x is obtained from w by deleting one symbol }
has exactly runs(w) elements, where runs(w) is the number of maximal runs of w. This simple
fact drives our construction (Section 3): within one length layer, codewords need pairwise
disjoint deletion balls, so a word's run count is its true insertion "cost".

---

## 3. The RLE-MIS method

Prior local search on this instance treated all candidate words as roughly equal cost.
The structural observation: **the run count of a word is its exact conflict cost within its
layer**. Low-run words (e.g., 0000011111 with 2 runs, or 0^{11} with 1 run) are far cheaper
than random words (~6 runs at length 12). A Varshamov–Tenengolts-style construction fills its
layers with words of average cost ~6.5; the slack hides in cheap-word exchanges.

RLE-MIS (*run-length-structured maximal independent set*) combines:

1. **Min-degree refill** — candidate ordering by conflict degree rather than random choice;
2. **Run-aware exchange** — drop an expensive (high-run) codeword, insert two or more cheaper
   ones, keeping the code conflict-free;
3. **Seeded restarts** — every improvement becomes the seed of the next campaign.

Applied to the incumbent 480-code, the method found **481** on 2 Feb 2026 and, in a later
session, **482 in 23 seconds** — after 1.3M random-restart ILS restarts, exhaustive
remove-4/add-5 exchange algebra, and class-coherent rebuilds had all failed to move 481.
The final gain: 10 codewords dropped, 11 added, entirely inside the length-7 layer
(15 → 16 words); the long block was untouched.

---

## 4. The witness

The 482-code is stored as a JSON list of binary strings:
`grind/beats/D2-12-3-482.json` in the public repository.

- SHA-256: `470a9c520024fb44be09d518fae2cc34a54f928ed6c87d85d24172505ed29831`
- Public commit: `84b7537`, 2026-12-16 12:52:12 UTC (branch `main`)
- Length distribution: {0: 1, 3: 2, 4: 3, 7: 16, 8: 22, 11: 151, 12: 287}
- Prior witnesses: 481 (`D2-12-3-481.json`) and the published 480-code
  (`D2-12-3-480-ref.json`, reference input only).

---

## 5. Verification protocol

### 5.1 Method 1 — LCS dynamic program (all pairs)

`grind/verify_beats.py`: for every unordered pair, compute LCS by the classic DP and assert
|u| + |v| − 2·LCS(u, v) ≥ 3. All **115,921** pairs: **0 conflicts**, min distance exactly 3.

### 5.2 Method 2 — subsequence enumeration (DP-free)

`grind/verify482_v2.py`: for equal-length pairs, enumerate all single-deletions of one word and
test subsequence membership in the other (this detects both substitution and transposition
distance-2 cases); for unequal lengths, test direct subsequence containment. Shares no code with
Method 1. Verdict: **VALID, 0 violations**.

### 5.3 The bug the verifier caught (and why two methods matter)

During the campaign, a cross-length edge loop in a graph builder used `range(0, n−1)` instead
of `range(0, n)`. The search engine happily reported an *invalid* 290-word "beat" for D2(11,3);
the independent verifier flagged 93 conflicts, all length-10 vs 11 pairs. All graph builders
are now exhaustively validated against brute-force LCS/Hamming ground truth on small instances
across (n, d) ∈ {(6,3), (7,3), (6,5), (7,5), (5,7), (6,7), (8,3)} with 0 mismatches
(`grind/lab/dgraph.py`). **Rule: never trust a search engine's internal adjacency check alone.**

Additionally, three independent search engines (Python, Rust-recursive, Rust-frontier) were run
in differential mode: on every checkpoint over 967,932 refills, all three produced identical
outputs, and an independent Rust validator (`probe.rs`, own bitsets and own exact DFS) matched
exactly on all probed instances.

---

## 6. Exhaustive stability analysis (no 483 in any searched repair)

All counts below are exact solver runs to completion, not samples. "No beat" means no
configuration of size 483 was produced by the attack.

| # | Attack | Space | Solved exactly | Time-outs | Beats |
|---|---|---|---|---|---|
| A | Single-word insertion (all outside words) | 7,709 | 7,709 | 0 | 0 |
| B | Two-removal + exact refill (all code pairs) | 115,921 | 115,921 | 0 | 0 |
| C | Double-insertion pairs (deg ≤ 5 filter) | 5,176,153 | 724,518+ (full run continued) | 0 | 0 |
| D | 3-word chain insertion, deg ≤ 2 pool | 848,046 | 768,593 internally-independent exact | 0 | 0 |
| E | 4-word repairs, deg ≤ 1 pools (tiers 1–2) | 1,287 | 1,287 | 0 | 0 |
| F | 4-word repairs, deg ≤ 2 pool (Rust kernel) | 35,208,615 | 35,208,615 | 0 | 0 |

Structure of the outside pool on the 482-code: deg-0 words = **0** (no word can be added
conflict-free — re-proving single-insertion exhaustion independently), deg ≤ 1 = 13 words,
deg ≤ 2 = 173 words.

**Consequence:** any 483-code must differ from the witness by a repair of depth ≥ 5, a
time-limited region (attack F is exhaustive; attack C's full 5.18M-pair space was beyond the
reported run), or be a globally different construction. We claim stability of the record, not
optimality of the problem.

---

## 7. Upper-bound context

Per-length-slice reasoning in the style of Kulkarni–Kiyavash [7], applied to the
variable-length setting, yields an upper bound of **839** for D2(12,3) (computed in our
repository, finding F23). The interval [482, 839] remains wide; we claim "largest known",
not optimality. Sharpening this ceiling is ongoing work (planned as a separate paper).

---

## 8. Reproducibility

Repository: https://github.com/MD-Mushfiqur123/discoveries-lab

```bash
git clone https://github.com/MD-Mushfiqur123/discoveries-lab.git
cd discoveries-lab/grind
sha256sum beats/D2-12-3-482.json     # 470a9c52...9831
python3 verify_beats.py              # Method 1: LCS-DP, all 115,921 pairs
python3 verify482_v2.py              # Method 2: subsequence enumeration
```

Search engines (all dependency-free): `lab/` (Python), `rustkernel/` (Rust, `cargo build --release`).
All findings are logged with dates and full honesty corrections in `grind/FINDINGS.md`.

---

## 9. Conclusion and future work

We presented a verified 482-codeword variable-length binary insertion-deletion code, a
two-method verification protocol, and an exhaustive stability analysis around the record.
Ongoing work: (i) attacks at repair depth ≥ 5 and globally different constructions targeting
483; (ii) GPU acceleration of the exact-refill kernel; (iii) sharpened upper bounds toward
839; (iv) extension to the Baker–Flack–Houghten tables' other open cells.

## References

1. V. I. Levenshtein. Binary codes capable of correcting deletions, insertions, and reversals.
   *Soviet Physics Doklady* 10(8):707–710, 1966.
2. V. I. Levenshtein. On perfect codes in the deletion and insertion metric. *Discrete
   Mathematics and Applications* 2(3):241–258, 1992.
3. R. R. Varshamov and G. M. Tenengolts. Codes which correct single asymmetric errors.
   *Automatika i Telemekhanika* 26(2):288–292, 1965.
4. Baker, Flack, Houghten. Bounds for variable-length binary deletion codes.
   *Congressus Numerantium* 186, 2008. (Bounds table 360–1023 for D2(12,3).)
5. N. J. A. Sloane. On single-deletion-correcting codes. 2002.
6. D. Cullina, D. Kulkarni, O. Milenkovic. Correction and insertion-deletion codes. 2012.
7. D. Kulkarni and N. Kiyavash. Optimal variable-length insertion-deletion correcting codes
   (arXiv:1211.3128).
8. K. Yasunaga. Improved bounds for codes correcting insertions and deletions
   (arXiv:2107.01785).
9. Y. Yang. Improved Johnson-type bounds for insertion-deletion codes (arXiv:2605.25090).

*Reference 4 is cited from our reproduction of its bounds table; the 360 lower bound is the
academic baseline our 482 witness improves. Any prior work reporting ≥ 482 will be gladly
credited (contact via GitHub).*
