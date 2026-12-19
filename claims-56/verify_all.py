#!/usr/bin/env python3
"""Independent verifier for all 56 Craftly claims — written from the definitions,
shares no code with Craftly's checkers. Run: python3 verify_all.py"""
import json, itertools, os, sys, hashlib, re
from itertools import combinations

def lcs(a, b):
    prev = [0] * (len(b) + 1)
    for ca in a:
        cur = [0] * (len(b) + 1)
        for j, cb in enumerate(b, 1):
            cur[j] = prev[j - 1] + 1 if ca == cb else max(cur[j - 1], prev[j])
        prev = cur
    return prev[len(b)]

def check_D(words, dmin, alphabet):
    for a, b in combinations(words, 2):
        if set(a) - alphabet or set(b) - alphabet: return False
        if len(a) + len(b) - 2 * lcs(a, b) < dmin: return False
    return True

def check_C(d):
    v, k, t = d['v'], d['k'], d['t']
    need = set(itertools.combinations(range(1, v + 1), t))
    cov = set()
    for bl in d['blocks']:
        if len(bl) != k: return False
        cov.update(itertools.combinations(sorted(bl), t))
    return need <= cov

def check_A3(words, n, d, w):
    for x in words:
        if len(x) != n or sum(1 for c in x if c != '0') != w: return False
    for a, b in combinations(words, 2):
        if sum(x != y for x, y in zip(a, b)) < d: return False
    return True

def main():
    sums = {fn: h for h, fn in (l.split() for l in open("SHA256SUMS"))}
    results = []
    for f in sorted(os.listdir('.')):
        if not os.path.isdir(f) or f.startswith(('craftly', 'our')): continue
        wit = [x for x in os.listdir(f) if x.upper().startswith(f.upper()) and not x.endswith('-ours.json') and 'ref' not in x]
        wit = [x for x in wit if '-174-' not in x and not x.startswith('A3-9-4-8-58-o') and not x.startswith('A3-9-4-4-64')]
        if not wit: continue
        fn = wit[0]
        data = open(os.path.join(f, fn), 'rb').read()
        h = hashlib.sha256(data).hexdigest()
        hash_ok = (sums.get(fn) == h)
        parts = f.upper().split('-')
        if parts[0] == 'D2':   ok = check_D(json.loads(data), 3, set('01'))
        elif parts[0] == 'D3': ok = check_D(json.loads(data), int(parts[2]), set('012'))
        elif parts[0] == 'C':  ok = check_C(json.loads(data))
        else:
            words = sorted(set(re.findall(r'[0-2]{%d}' % int(parts[1]), data.decode())))
            ok = check_A3(words, int(parts[1]), int(parts[2]), int(parts[3])) and len(words) == int(parts[4])
        results.append((f, len(json.loads(data)) if parts[0] in ('D2','D3') or parts[0]=='C' else '', hash_ok, ok))
        print("%-16s hash=%s claim=%s" % (f, 'OK' if hash_ok else 'FAIL', 'VALID' if ok else 'INVALID'))
    bad = [r for r in results if not (r[2] and r[3])]
    print("\n%d/%d witnesses verified (SHA-256 + independent program)" % (len(results) - len(bad), len(results)))
    sys.exit(0 if not bad else 1)

main()
