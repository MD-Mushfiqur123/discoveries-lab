#!/usr/bin/env python3
"""Independent verifier #1: LCS dynamic program over all pairs.

Usage: python3 verify_LCS_DP.py [witness.json]
Asserts: pairwise insertion-deletion distance >= 3, and reports the code size.
Shares no code with verify_subseq_enum.py (method 2).
"""
import json, sys, itertools

def lcs(a, b):
    prev = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        ai = a[i - 1]
        cur = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            cur[j] = prev[j - 1] + 1 if ai == b[j - 1] else max(cur[j - 1], prev[j])
        prev = cur
    return prev[len(b)]

path = sys.argv[1] if len(sys.argv) > 1 else "witness/D2-12-3-482.json"
words = json.load(open(path))
n = len(words)
bad = []
for a, b in itertools.combinations(words, 2):
    if len(a) + len(b) - 2 * lcs(a, b) < 3:
        bad.append((a, b))
print(f"VERIFIER-1 (LCS DP): {n} codewords, {n*(n-1)//2} pairs checked")
print(f"violations = {len(bad)}")
print("verdict:", "VALID — min insertion-deletion distance >= 3" if not bad else f"INVALID {bad[:5]}")
sys.exit(0 if not bad else 1)
