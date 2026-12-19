#!/usr/bin/env python3
"""Exhaustive extension check: can the seed code be extended by one more word?
Usage: python3 extend_check.py SEED.json D MAXLEN [TARGET]
Prints EXT-FOUND <word> if a compatible word exists (and seed size < TARGET), else NOEXT.
"""
import sys, json, itertools

seed = json.load(open(sys.argv[1]))
D = int(sys.argv[2])
MAXLEN = int(sys.argv[3])
TARGET = int(sys.argv[4]) if len(sys.argv) > 4 else len(seed) + 1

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

def ok(w):
    return all(len(w)+len(s)-2*lcs(w, s) >= D for s in seed)

if len(seed) >= TARGET:
    print('NOEXT seed already at target')
    sys.exit(0)
for L in range(1, MAXLEN+1):
    for bits in itertools.product('01', repeat=L):
        w = ''.join(bits)
        if ok(w):
            print('EXT-FOUND ' + w)
            sys.exit(0)
print('NOEXT')
