import json, itertools, random, sys, time, os

N, D, W = 10, 5, 6
R = D - 1
SECONDS = float(sys.argv[1]) if len(sys.argv) > 1 else 14400
TAG = sys.argv[2] if len(sys.argv) > 2 else "w0"

space = []
for nz in itertools.combinations(range(N), W):
    for bitsv in itertools.product('12', repeat=W):
        s = ['0'] * N
        for p, b in zip(nz, bitsv): s[p] = b
        space.append(''.join(s))
NS = len(space)
idx = {s: i for i, s in enumerate(space)}
print(f"[{TAG}] A3 n={N} d={D} w={W}: space {NS}", flush=True)

t0g = time.time()
adj = [0] * NS
for i, x in enumerate(space):
    zeros = [p for p in range(N) if x[p] == '0']
    nzs = [p for p in range(N) if x[p] != '0']
    neigh = set()
    for ic in range(0, min(R // 2, len(zeros), len(nzs)) + 1):
        for kc in range(0, R - 2 * ic + 1):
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
                            if y != x: neigh.add(idx[y])
    for j in neigh:
        adj[i] |= 1 << j; adj[j] |= 1 << i
edges = sum(bin(a).count('1') for a in adj) // 2
print(f"[{TAG}] graph: {edges} edges ({time.time()-t0g:.0f}s)", flush=True)

rng0 = random.Random(123)
bad = 0
for _ in range(2000):
    i, j = rng0.randrange(NS), rng0.randrange(NS)
    h = sum(1 for a, b in zip(space[i], space[j]) if a != b)
    if (h <= R) != bool((adj[i] >> j) & 1): bad += 1
assert bad == 0, f"GRAPH BUG: {bad} mismatches"
print(f"[{TAG}] graph sanity: 2000 random pairs, 0 mismatches", flush=True)

FULL = (1 << NS) - 1

def bits(m):
    out = []
    while m:
        b = m & -m; out.append(b.bit_length() - 1); m ^= b
    return out

def refill(Smask, mode, rng):
    forbidden = 0
    for x in bits(Smask): forbidden |= adj[x]
    while True:
        avail = FULL & ~(forbidden | Smask)
        if avail == 0: return Smask
        pool = bits(avail)
        if mode == 'deg':
            v = min(pool, key=lambda v: (bin(adj[v] & forbidden).count('1'), rng.random()))
        else:
            v = pool[rng.randrange(len(pool))]
        Smask |= 1 << v; forbidden |= adj[v]

rng = random.Random(hash(TAG) & 0xffff)
best = 0; best_mask = 0
t0 = time.time(); it = 0
out_fn = f"/tmp/grind-a3/best_{TAG}.json"
for mode in ['deg'] * 5 + ['rnd'] * 3:
    S = refill(0, mode, rng)
    sz = bin(S).count('1')
    if sz > best: best, best_mask = sz, S
print(f"[{TAG}] greedy seeds done: best={best} ({time.time()-t0:.0f}s)", flush=True)
json.dump(sorted(space[i] for i in bits(best_mask)), open(out_fn, 'w'))

while time.time() - t0 < SECONDS:
    rr = rng.choice([1, 1, 2, 2, 3, 4, 6, 10, 16, 24, 40])
    Slist = bits(best_mask)
    Smask = best_mask
    for _ in range(min(rr, len(Slist))):
        v = Slist[rng.randrange(len(Slist))]
        Smask ^= 1 << v
    Smask = refill(Smask, rng.choice(['deg', 'rnd']), rng); it += 1
    sz = bin(Smask).count('1')
    if sz > best:
        bl = bits(Smask)
        ok = all(not (adj[bl[x2]] >> bl[y2]) & 1 for x2 in range(len(bl)) for y2 in range(x2 + 1, len(bl)))
        assert ok, "internal adjacency check failed"
        best, best_mask = sz, Smask
        json.dump(sorted(space[i] for i in bl), open(out_fn, 'w'))
        print(f"[{TAG}] it {it}: NEW BEST {best} ({time.time()-t0:.0f}s) -> saved", flush=True)
    if it % 500 == 0:
        print(f"[{TAG}] it {it}: best={best} ({time.time()-t0:.0f}s)", flush=True)
print(f"[{TAG}] done: best = {best}", flush=True)
