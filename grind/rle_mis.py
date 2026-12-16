import json, itertools, random, sys, time
from collections import defaultdict
from dgraph import build_graph

n, d = 12, 3
seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 3600
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1

space, adj = build_graph(n, d)
NS = len(space)
runs = []
for w in space:
    r = 1 if w else 0
    for i in range(1, len(w)):
        if w[i] != w[i-1]: r += 1
    runs.append(r)
deg = [bin(a).count('1') for a in adj]
print(f"space {NS}, avg run-count {sum(runs)/NS:.2f}, avg degree {sum(deg)/NS:.1f}", flush=True)

seed_words = json.load(open('/tmp/grind/beats/D2-12-3-481.json'))
idx = {w: i for i, w in enumerate(space)}

def bits(m):
    out = []
    while m:
        b = m & -m; out.append(b.bit_length()-1); m ^= b
    return out

FULL = (1 << NS) - 1
rng = random.Random(seed)

def degree_in(Smask, cand):
    a = adj[cand] & Smask
    return bin(a).count('1')

def min_degree_refill(Smask, forbidden):
    out = 0
    while True:
        avail = FULL & ~(forbidden | Smask)
        if avail == 0: break
        pool = bits(avail)
        if len(pool) > 40:
            pool.sort(key=lambda v: (deg[v], runs[v]))
            pool = pool[:20]
            v = pool[rng.randrange(len(pool))]
        else:
            v = pool[rng.randrange(len(pool))]
        Smask |= 1 << v; forbidden |= adj[v]
    return Smask

def greedy_from_scratch():
    order = list(range(NS))
    Smask = 0; forbidden = 0
    while True:
        avail = FULL & ~(forbidden | Smask)
        if avail == 0: break
        pool = bits(avail)
        pool.sort(key=lambda v: deg[v] + rng.random()*30 - 15)
        k = min(10, len(pool))
        v = pool[rng.randrange(k)]
        Smask |= 1 << v; forbidden |= adj[v]
    return Smask

seed_mask = 0
for w in seed_words: seed_mask |= 1 << idx[w]
best = bin(seed_mask).count('1'); best_mask = seed_mask
print(f"seed 481 loaded: {best}", flush=True)

t0 = time.time(); it = 0
cur = seed_mask
while time.time() - t0 < seconds:
    it += 1
    mode = rng.random()
    if mode < 0.45:
        Slist = bits(cur)
        k = rng.choice([1, 1, 2, 2, 3, 4, 6, 10])
        removed = 0; forbidden = 0
        for _ in range(min(k, len(Slist))):
            v = Slist[rng.randrange(len(Slist))]
            if (cur >> v) & 1:
                cur ^= 1 << v; removed += 1
        for x in bits(cur): forbidden |= adj[x]
        cur = min_degree_refill(cur, forbidden)
    elif mode < 0.7:
        expensive = [v for v in bits(cur) if runs[v] >= 5]
        if expensive:
            v = max(expensive, key=lambda x: runs[x]*100 + rng.random())
            forbidden = 0
            cur ^= 1 << v
            freed = adj[v]
            for x in bits(cur): forbidden |= adj[x]
            avail = FULL & ~(forbidden | cur)
            cands = bits(avail & (freed | (freed >> 0)))
            cands = [c for c in bits(avail) if runs[c] <= runs[v] - 1]
            rng.shuffle(cands)
            gained = 0
            for c in cands:
                if not (adj[c] & cur):
                    cur |= 1 << c; gained += 1
                    if gained >= 2: break
            if gained < 2:
                for c in cands:
                    if not (adj[c] & cur) and not ((cur >> v) & 1):
                        pass
                if not (adj[v] & cur) and rng.random() < 0.5:
                    cur |= 1 << v
    else:
        Slist = bits(cur)
        a = Slist[rng.randrange(len(Slist))]
        cur ^= 1 << a
        for x in bits(cur):
            pass
        forbidden = 0
        for x in bits(cur): forbidden |= adj[x]
        avail = FULL & ~(forbidden | cur)
        pool = [c for c in bits(avail) if runs[c] <= runs[a]]
        if pool:
            pool.sort(key=lambda c: bin(adj[c] & (FULL & ~(forbidden | cur))).count('1'))
            v = pool[0]
            cur |= 1 << v
        else:
            cur |= 1 << a
    cur = min_degree_refill(cur, 0) if False else cur
    sz = bin(cur).count('1')
    if sz > best:
        bl = bits(cur)
        ok = all(not (adj[bl[x]] >> bl[y]) & 1 for x in range(len(bl)) for y in range(x+1, len(bl)))
        if ok:
            best = sz; best_mask = cur
            new = sorted((space[i] for i in bl), key=len)
            json.dump(new, open('/tmp/grind/cand_rle_482.json', 'w'))
            print(f"it {it}: NEW BEST {best} ({time.time()-t0:.0f}s) VERIFIED-internal -> saved", flush=True)
        else:
            print(f"it {it}: internal check FAILED at {sz}, reverting", flush=True)
            cur = best_mask
    if it % 2000 == 0:
        print(f"  it {it}: cur={bin(cur).count('1')} best={best} ({time.time()-t0:.0f}s)", flush=True)
        cur = best_mask
print(f"done: best {best}, {time.time()-t0:.0f}s", flush=True)
