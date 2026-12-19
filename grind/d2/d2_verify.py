#!/usr/bin/env python3
"""Independent verifier for binary insertion-deletion codes.
Usage: python3 d2_verify.py WITNESS.json [D] [MAXLEN]
Prints VALID size=N or INVALID reason.
"""
import sys, json

w = json.load(open(sys.argv[1]))
D = int(sys.argv[2]) if len(sys.argv) > 2 else 7
MAXLEN = int(sys.argv[3]) if len(sys.argv) > 3 else 12

bad = [x for x in w if not isinstance(x, str) or len(x) < 1 or len(x) > MAXLEN or set(x) - {'0', '1'}]
if bad:
    print(f'INVALID bad words (len or alphabet): {bad[:3]}')
    sys.exit(1)
if len(set(w)) != len(w):
    print('INVALID duplicate words')
    sys.exit(1)

def lcs(a, b):
    prev = [0]*(len(b)+1)
    for i in range(1, len(a)+1):
        cur = [0]*(len(b)+1)
        ai = a[i-1]
        for j in range(1, len(b)+1):
            if ai == b[j-1]:
                cur[j] = prev[j-1] + 1
            elif cur[j-1] > prev[j]:
                cur[j] = cur[j-1]
            else:
                cur[j] = prev[j]
        prev = cur
    return prev[len(b)]

for i in range(len(w)):
    for j in range(i+1, len(w)):
        d = len(w[i]) + len(w[j]) - 2*lcs(w[i], w[j])
        if d < D:
            print(f'INVALID pair {i},{j} dist={d} < {D}: {w[i]!r} {w[j]!r}')
            sys.exit(1)
print(f'VALID size={len(w)} D={D}')
