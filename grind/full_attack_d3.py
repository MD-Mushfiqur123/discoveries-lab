import json, itertools, random, sys, time
from collections import Counter, defaultdict

fn, out_fn, seconds, seed = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
n, d, size = map(int, fn.split('/')[-1].replace('.json','').split('-')[1:4])
assert d == 3
words = [''.join(map(str, w)) for w in json.load(open(fn))]

space = []
for L in range(0, n+1):
    for tup in itertools.product((0,1), repeat=L):
        space.append(''.join(map(str, tup)))
NS = len(space)
idx = {w: i for i, w in enumerate(space)}
print(f"n={n} d=3 full space: {NS} nodes, witness {size}", flush=True)

by_len = defaultdict(list)
for i, w in enumerate(space): by_len[len(w)].append(i)

adj = [0]*NS

# same-length edges: share a common (L-1)-subsequence <=> deletion-variant sets intersect
for L, ids in by_len.items():
    groups = defaultdict(list)
    for i in ids:
        w = space[i]
        for k in range(L):
            groups[w[:k]+w[k+1:]].append(i)
    for g in groups.values():
        for a in range(len(g)):
            for b in range(a+1, len(g)):
                adj[g[a]] |= 1 << g[b]; adj[g[b]] |= 1 << g[a]

# cross-length edges (gap 1 or 2): shorter is a subsequence of longer
for L in range(0, n):
    for i in by_len[L]:
        w = space[i]
        for pos in range(L+1):
            for c in '01':
                s = w[:pos]+c+w[pos:]
                j = idx.get(s)
                if j is not None:
                    adj[i] |= 1 << j; adj[j] |= 1 << i
        if L+2 <= n:
            for p in range(L+1):
                for q in range(p, L+2):
                    for c1 in '01':
                        for c2 in '01':
                            s = w[:p]+c1+w[p:q]+c2+w[q:]
                            j = idx.get(s)
                            if j is not None:
                                adj[i] |= 1 << j; adj[j] |= 1 << i

edges = sum(bin(a).count('1') for a in adj)//2
print(f"graph built: {edges} edges", flush=True)

seed_conf = sum(1 for a, b in itertools.combinations(words, 2)
                if (adj[idx[a]] >> idx[b]) & 1)
assert seed_conf == 0, f"GRAPH BUG: {seed_conf} conflicts inside known-valid witness"
print("graph sanity: 0 conflicts inside known-valid witness", flush=True)

def bits(m):
    out = []
    while m:
        b = m & -m; out.append(b.bit_length()-1); m ^= b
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
print(f"seed size: {seed_size}", flush=True)

# quick: direct-add check
forb = 0
for x in bits(Smask): forb |= adj[x]
print(f"direct-add candidates: {bin(FULL & ~(forb | Smask)).count('1')}", flush=True)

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
        print(f"  it {it}: NEW BEST {best} (was {seed_size}) ({time.time()-t0:.0f}s) -> saved {out_fn}", flush=True)
print(f"done: best = {best} (seed {seed_size}), restarts = {it}, {time.time()-t0:.0f}s", flush=True)
