#!/usr/bin/env python3
"""
Covering-design improvement engine: remove-blocks + greedy repair local search.

Usage: python3 attack.py V K T DESIGN_FILE [TIME_LIMIT_SECONDS]
Starts from an existing (v,k,t) covering, repeatedly removes blocks and repairs
the uncovered t-subsets, keeping any net reduction. Writes the best design found
to best_design.txt. Verified outputs should be checked with check_covering.py.
"""
import itertools, random, time, sys
from math import comb
random.seed(20261216)

import sys
V,K,T = map(int, sys.argv[1:4])
path = sys.argv[4]
mask_of = lambda c: sum(1<<p for p in c)

blocks = []
for line in open(path):
    p = line.split()
    if p: blocks.append(tuple(int(x)-1 for x in p))
print('loaded blocks:', len(blocks))

nines = list(itertools.combinations(range(V), K))
NN = comb(V, T)               # universe size = number of t-subsets
FULL = (1<<NN) - 1

cand = {}                     # 9-set mask -> universe bitmask (7-set indices it covers)
sevens = list(itertools.combinations(range(V), T))
for j, s7 in enumerate(sevens):
    bit = 1 << j
    s = mask_of(s7)
    outside = [p for p in range(V) if not (s >> p & 1)]
    for add in itertools.combinations(outside, K-T):
        m = s | mask_of(add)
        if m in cand: cand[m] |= bit
        else: cand[m] = bit

def cover_of(ms):
    c = 0
    for m in ms: c |= cand[m]
    return c

cur = [mask_of(b) for b in blocks]
assert cover_of(cur) == FULL
best_len = len(cur); best = cur[:]
t0 = time.time()
LIMIT = 240
improvements = 0

def try_single_removal():
    global cur, cover, best_len, best, improvements
    order = cur[:]; random.shuffle(order)
    for b in order:
        others = 0
        for m in cur:
            if m != b: others |= cand[m]
        U = FULL ^ others
        if U == 0:                       # redundant block
            cur.remove(b); cover = cover_of(cur); improvements += 1
            return True
        for m, cm in cand.items():
            if m != b and (cm & U) == U:
                cur.remove(b); cur.append(m); cover = cover_of(cur); improvements += 1
                return True
    return False

print("Phase A: single-block removal chain...", flush=True)
while time.time() - t0 < LIMIT and try_single_removal():
    if len(cur) < best_len:
        best_len = len(cur); best = cur[:]
print(f"after Phase A: {len(cur)} blocks (best {best_len}), {time.time()-t0:.0f}s", flush=True)

print("Phase B: pair removal + greedy repair (lateral moves allowed)...", flush=True)
stuck = 0
while time.time() - t0 < LIMIT:
    ms = cur[:]; random.shuffle(ms)
    r1, r2 = ms[0], ms[1]
    rest = [m for m in cur if m != r1 and m != r2]
    others = 0
    for m in rest: others |= cand[m]
    U = FULL ^ others
    inuse = set(rest)
    cands = [(m, cm) for m, cm in cand.items() if m not in inuse]
    c1 = max(cands, key=lambda kv: (kv[1] & U).bit_count())[0]
    U2 = U & ~cand[c1]
    if U2 == 0:
        cur = rest + [c1]; improvements += 1
    else:
        c2 = max(cands, key=lambda kv: ((kv[1] & U2).bit_count(), kv[1] & U == 0))[0]
        if (cand[c2] & U2) == U2 and len(rest) + 2 <= len(cur):
            cur = rest + [c1, c2]
    cover = cover_of(cur)
    if cover != FULL:
        cur = best[:]; cover = cover_of(cur); stuck += 1; continue
    if len(cur) < best_len:
        best_len = len(cur); best = cur[:]; improvements += 1; stuck = 0
        print(f"  NEW BEST: {best_len} blocks at {time.time()-t0:.0f}s", flush=True)
    else:
        stuck += 1
        if stuck > 400:                    # restart from best with perturbation
            cur = best[:]
            for m in random.sample(cur, 3): cur.remove(m)
            stuck = 0

print(f"FINAL: best {best_len} blocks (start {start_n}, LB {lb}), improvements {improvements}, {time.time()-t0:.0f}s", flush=True)
out = '/tmp/best_virgin.txt'
with open(out, 'w') as f:
    for m in best:
        f.write(' '.join(str(p+1) for p in range(V) if m >> p & 1) + '\n')
print("witness written:", out, flush=True)
