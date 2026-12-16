import json, itertools, random, sys, time
from collections import defaultdict

fn, out_fn, seconds, seed = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
n, d, w, size = map(int, fn.split('/')[-1].replace('.txt','').replace('.json','').split('-')[1:])
if fn.endswith('.json'):
    words = json.load(open(fn))
else:
    words = [l.strip() for l in open(fn) if l.strip()]
words = [''.join(map(str, x)) if not isinstance(x, str) else x for x in words]

# space: all ternary words length n, weight w
space = []
for nz in itertools.combinations(range(n), w):
    for bits in itertools.product('12', repeat=w):
        s = ['0']*n
        for p, b in zip(nz, bits): s[p] = b
        space.append(''.join(s))
NS = len(space)
idx = {s: i for i, s in enumerate(space)}
print(f"A3 n={n} d={d} w={w}: space {NS}, witness {size}", flush=True)

r = d - 1  # conflict iff Hamming <= r
adj = [0]*NS
t0g = time.time()
for i, x in enumerate(space):
    zeros = [p for p in range(n) if x[p] == '0']
    nzs = [p for p in range(n) if x[p] != '0']
    neigh = set()
    for ic in range(0, min(r//2, len(zeros), len(nzs)) + 1):
        for kc in range(0, r - 2*ic + 1):
            for zero_pick in itertools.combinations(zeros, ic):
                for nz_pick in itertools.combinations(nzs, ic):
                    rest = [p for p in nzs if p not in nz_pick]
                    for relabel in itertools.combinations(rest, kc):
                        for syms in itertools.product('12', repeat=ic):
                            s = list(x)
                            for p, sy in zip(zero_pick, syms): s[p] = sy
                            for p in nz_pick: s[p] = '0'
                            for p in relabel: s[p] = '2' if s[p] == '1' else '1'
                            y = ''.join(s)
                            if y != x: neigh.add(y)
    for y in neigh:
        j = idx[y]
        adj[i] |= 1 << j; adj[j] |= 1 << i

edges = sum(bin(a).count('1') for a in adj)//2
print(f"graph: {edges} edges ({time.time()-t0g:.0f}s)", flush=True)

def ham(a, b): return sum(1 for p, q in zip(a, b) if p != q)
conf = sum(1 for a, b in itertools.combinations(words, 2) if ham(a, b) < d)
assert conf == 0, f"GRAPH/INPUT BUG: {conf} conflicts inside known-valid witness"
assert all(x in idx for x in words), "witness word outside space"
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
for x in words: Smask |= 1 << idx[x]
seed_size = bin(Smask).count('1')
best = seed_size; best_mask = Smask
forb = 0
for x in bits(Smask): forb |= adj[x]
print(f"seed size: {seed_size}, direct-add candidates: {bin(FULL & ~(forb | Smask)).count('1')}", flush=True)

t0 = time.time(); it = 0
while time.time() - t0 < seconds:
    rr = rng.choice([1, 1, 2, 2, 3, 4, 6, 10, 16, 24])
    Slist = bits(Smask)
    for _ in range(min(rr, len(Slist))):
        v = Slist[rng.randrange(len(Slist))]
        Smask ^= 1 << v
    Smask = refill(Smask); it += 1
    sz = bin(Smask).count('1')
    if sz > best:
        best = sz; best_mask = Smask
        bl = bits(best_mask)
        ok = all(not (adj[bl[x2]] >> bl[y2]) & 1 for x2 in range(len(bl)) for y2 in range(x2+1, len(bl)))
        assert ok, "internal adjacency check failed"
        new = sorted((space[i] for i in bl))
        if fn.endswith('.json'):
            json.dump(new, open(out_fn, 'w'))
        else:
            open(out_fn, 'w').write('\n'.join(new) + '\n')
        print(f"  it {it}: NEW BEST {best} (was {seed_size}) ({time.time()-t0:.0f}s) -> saved", flush=True)
print(f"done: best = {best} (seed {seed_size}), restarts = {it}, {time.time()-t0:.0f}s", flush=True)
