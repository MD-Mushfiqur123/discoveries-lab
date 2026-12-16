import json, itertools, random, sys, time
from collections import defaultdict
from dgraph import build_graph

fn, out_fn, seconds, seed = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
n, d, size = map(int, fn.split('/')[-1].replace('.json','').split('-')[1:4])
words = [''.join(map(str, w)) for w in json.load(open(fn))]

space, adj = build_graph(n, d)
NS = len(space)
idx = {w: i for i, w in enumerate(space)}
print(f"n={n} d={d} full space: {NS} nodes, witness {size}", flush=True)

edges = sum(bin(a).count('1') for a in adj)//2
print(f"graph built: {edges} edges", flush=True)

conf = sum(1 for a, b in itertools.combinations(words, 2) if (adj[idx[a]] >> idx[b]) & 1)
assert conf == 0, f"GRAPH BUG: {conf} conflicts inside known-valid witness"
print("graph sanity: 0 conflicts inside known-valid witness", flush=True)

def bits(mm):
    out = []
    while mm:
        b = mm & -mm; out.append(b.bit_length()-1); mm ^= b
    return out

FULL = (1 << NS) - 1
rng = random.Random(seed)

def refill(Smask):
    forbidden = 0
    for x in bits(Smask): forbidden |= adj[x]
    while True:
        avail = FULL & ~(forbidden | Smask)
        if avail == 0: return Smask
        pool = bits(avail)
        v = pool[rng.randrange(len(pool))]
        Smask |= 1 << v; forbidden |= adj[v]

Smask = 0
for w in words: Smask |= 1 << idx[w]
seed_size = bin(Smask).count('1')
best = seed_size; best_mask = Smask
forb = 0
for x in bits(Smask): forb |= adj[x]
print(f"seed size: {seed_size}, direct-add candidates: {bin(FULL & ~(forb | Smask)).count('1')}", flush=True)

t0 = time.time(); it = 0
while time.time() - t0 < seconds:
    r = rng.choice([1, 1, 2, 2, 3, 4, 6, 10, 16])
    Slist = bits(Smask)
    for _ in range(min(r, len(Slist))):
        v = Slist[rng.randrange(len(Slist))]
        Smask ^= 1 << v
    Smask = refill(Smask); it += 1
    sz = bin(Smask).count('1')
    if sz > best:
        best = sz; best_mask = Smask
        bl = bits(best_mask)
        ok = all(not (adj[bl[x]] >> bl[y]) & 1 for x in range(len(bl)) for y in range(x+1, len(bl)))
        assert ok, "internal adjacency check failed"
        new = sorted((space[i] for i in bl), key=len)
        json.dump(new, open(out_fn, 'w'))
        print(f"  it {it}: NEW BEST {best} (was {seed_size}) ({time.time()-t0:.0f}s) -> saved", flush=True)
print(f"done: best = {best} (seed {seed_size}), restarts = {it}, {time.time()-t0:.0f}s", flush=True)
