import json, random, sys, time
from dgraph import build_graph

n, d = 12, 3
seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 3600
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 11

space, adj = build_graph(n, d)
NS = len(space)
runs = []
for w in space:
    r = 1 if w else 0
    for i in range(1, len(w)):
        if w[i] != w[i-1]: r += 1
    runs.append(r)
deg = [bin(a).count('1') for a in adj]
FULL = (1 << NS) - 1
rng = random.Random(seed)
idx = {w: i for i, w in enumerate(space)}

def bits(m):
    out = []
    while m:
        b = m & -m; out.append(b.bit_length()-1); m ^= b
    return out

def forbidden_of(S):
    f = 0
    for v in bits(S):
        f |= adj[v]
    return f

def refill(S, forbidden):
    while True:
        avail = FULL & ~(forbidden | S)
        if avail == 0: break
        pool = bits(avail)
        if len(pool) > 30:
            pool.sort(key=lambda v: deg[v]*2 + runs[v])
            pool = pool[:15]
        v = pool[rng.randrange(len(pool))]
        S |= 1 << v; forbidden |= adj[v]
    return S

def perturb(S, frac):
    Slist = bits(S)
    k = max(1, int(len(Slist)*frac))
    rng.shuffle(Slist)
    drop = Slist[:k]
    S2 = S
    for v in drop: S2 &= ~(1 << v)
    return refill(S2, forbidden_of(S2))

def crossover(A, B):
    U = A | B
    while True:
        lst = bits(U)
        degU = [(bin(adj[v] & U).count('1'), runs[v], rng.random()) for v in lst]
        mx = max(x[0] for x in degU)
        if mx <= 0: break
        victims = [lst[i] for i, x in enumerate(degU) if x[0] == mx]
        v = victims[rng.randrange(len(victims))]
        U &= ~(1 << v)
    return refill(U, forbidden_of(U))

base = json.load(open('/tmp/grind/cand_rle_482.json'))
seed_mask = 0
for w in base: seed_mask |= 1 << idx[w]
best = bin(seed_mask).count('1'); best_mask = seed_mask
print(f'base {best}', flush=True)

pool = [seed_mask]
import os
if os.path.exists('/tmp/grind/swap_variants.json'):
    for vw in json.load(open('/tmp/grind/swap_variants.json')):
        vm = 0
        ok = True
        for w in vw:
            if w not in idx: ok = False; break
            vm |= 1 << idx[w]
        if ok and vm not in pool:
            pool.append(vm)
    print(f'pool seeded with {len(pool)} variants', flush=True)
t0 = time.time(); it = 0
cur = seed_mask
while time.time() - t0 < seconds:
    it += 1
    mode = rng.random()
    if mode < 0.35 and len(pool) >= 2:
        A = pool[rng.randrange(len(pool))]
        B = pool[rng.randrange(len(pool))]
        cand = crossover(A, B)
    else:
        frac = rng.choice([0.08, 0.12, 0.2, 0.35])
        cand = perturb(cur, frac)
    csz = bin(cand).count('1')
    if csz > best:
        best = csz; best_mask = cand
        words = sorted((space[v] for v in bits(cand)), key=len)
        json.dump(words, open('/tmp/grind/cand_xover.json', 'w'))
        print(f'NEW BEST {best} at it {it} ({time.time()-t0:.0f}s)', flush=True)
    if csz >= best:
        cur = cand
        if csz == best and cand not in pool:
            pool.append(cand)
            if len(pool) > 24:
                pool.pop(rng.randrange(1, len(pool)))
    elif rng.random() < 0.02:
        cur = best_mask
    if it % 5000 == 0:
        print(f'it {it}: cur={bin(cur).count("1")} best={best} pool={len(pool)} ({time.time()-t0:.0f}s)', flush=True)

words = sorted((space[v] for v in bits(best_mask)), key=len)
json.dump(words, open('/tmp/grind/cand_xover.json', 'w'))
print(f'final best {best}, saved cand_xover.json', flush=True)
