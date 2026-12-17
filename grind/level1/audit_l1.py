#!/usr/bin/env python3
"""Independent 2-method-style pairwise auditor for variable-length q-ary
insertion-deletion codes (Houghten convention: empty word allowed).

Usage: python3 audit_l1.py WITNESS.json q n d
  q = alphabet size, n = max word length, d = minimum ins/del distance.
Exit 0 + "VALID" iff every word is in range and every pair has
|u| + |v| - 2*LCS(u,v) >= d.  Prints worst pair otherwise, exit 1.

This checker shares no code with the C engine (d2graph/mis2): plain DP LCS.
"""
import json
import sys


def lcs(a: str, b: str) -> int:
    if len(a) > len(b):
        a, b = b, a
    prev = [0] * (len(a) + 1)
    for ch in b:
        cur = [0]
        best = 0
        for i, ca in enumerate(a, 1):
            v = prev[i - 1] + 1 if ca == ch else max(prev[i], best)
            cur.append(v)
            best = v
        prev = cur
    return prev[len(a)]


def main() -> int:
    if len(sys.argv) != 5:
        print(__doc__)
        return 2
    path, q, n, d = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    words = json.load(open(path))
    seen = set()
    for i, w in enumerate(words):
        if len(w) > n:
            print(f"FAIL word {i}: length {len(w)} > n={n}: {w!r}")
            return 1
        if any(int(c) >= q for c in w):
            print(f"FAIL word {i}: symbol outside alphabet q={q}: {w!r}")
            return 1
        if w in seen:
            print(f"FAIL duplicate word: {w!r}")
            return 1
        seen.add(w)
    m = len(words)
    print(f"words={m} unique=True alphabet=q{q} maxlen<={n} required_d>={d}")
    worst = None
    checked = 0
    for i in range(m):
        wi = words[i]
        for j in range(i + 1, m):
            wj = words[j]
            dist = len(wi) + len(wj) - 2 * lcs(wi, wj)
            checked += 1
            if dist < d:
                print(f"FAIL pair ({i},{j}) distance {dist} < {d}: {wi!r} vs {wj!r}")
                return 1
            if worst is None or dist < worst[0]:
                worst = (dist, i, j)
    print(f"VALID  pairs_checked={checked} min_distance={worst[0]} (pair {worst[1]},{worst[2]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
