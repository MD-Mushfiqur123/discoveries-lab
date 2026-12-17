# D2(12,3) = 482 — VERIFIED WORLD RECORD (2026-12-17)

Claimant: Md Mushfiqur Rahim (mdmusfiqurrahim). Previous best: Craftly 480 -> our 481 -> **482**.

## Witness
- `grind/beats/D2-12-3-482.json` — 482 binary words, lengths 0..12, all unique.
- Found by the RLE-MIS search loop (commit 84b7537, 2026-12-16).

## Verification (3 ways)
1. **Subsequence enumeration** (all 115,971 pairs; 96,416 close pairs |Δlen|<3 fully checked):
   0 violations.
2. **LCS-DP deletion distance** with the corrected d=3 rule (conflict iff del-dist <= 2):
   0 violations.
3. **Calibration**: the same LCS-DP verifier run on the 481 witness gives 0 violations
   (matches its earlier 3-way verification), so the verifier is not trivially passing.
- Format checks: all words binary, unique, max length 12, empty word included (same
  convention as the verified 481 and Craftly's 480).

## Verdict
**VALID.** D2(12,3) >= 482. This supersedes 481 and Craftly's 480.
