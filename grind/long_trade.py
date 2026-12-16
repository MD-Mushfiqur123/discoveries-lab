import json, itertools, random, sys, time
from collections import defaultdict
from dgraph import build_graph

n, d = 12, 3
space, adj = build_graph(n, d)
NS = len(space)
idx = {w: i for i, w in enumerate(space)}
long_ids = [i for i, w in enumerate(space) if len(w) >= 11]
NL = len(long_ids)
remap = {g: k for k, g in enumerate(long_ids)}
ladj = [0]*NL
for k, g in enumerate(long_ids):
    m = adj[g]; out = 0
    while m:
        b = m & -m; j = b.bit_length()-1; m ^= b
        if j in remap: out |= 1 << remap[j]
    ladj[k] = out
word_of = [space[g] for g in long_ids]
print(f"long graph (layers 11+12): {NL} nodes, edges {sum(bin(a).count('1') for a in ladj)//2}", flush=True)

cur = set(json.load(open('/tmp/grind/cand_rle_482.json')))
seed = [w for w in word_of if w in cur]
print(f"current long block: {len(seed)}", flush=True)

def bits(m):
    out = []
    while m:
        b = m & -m; out.append(b.bit_length()-1); m ^= b
    return out

FULL = (1 << NL) - 1
rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)

mask = 0
for w in seed: mask |= 1 << remap[idx[w]]
best = bin(mask).count('1'); best_mask = mask
print(f"seed: {best}", flush=True)

# supers map: 11-word -> 12-supers
sup = defaultdict(list)
for w in word_of:
    if len(w) == 11:
        for p in range(12):
            for c in '01':
                s = w[:p]+c+w[p:]
                sup[w].append(s)

t0 = time.time(); it = 0
TIME = float(sys.argv[1]) if len(sys.argv) > 1 else 3300
def refill(m, forbidden):
    while True:
        avail = FULL & ~(forbidden | m)
        if avail == 0: return m
        pool = bits(avail)
        v = pool[rng.randrange(len(pool))]
        m |= 1 << v; forbidden |= ladj[v]

while time.time() - t0 < TIME:
    it += 1
    mode = rng.random()
    if mode < 0.5:
        # layer-trade: remove k 12-words, refill greedily
        twelve_ids = [v for v in bits(mask) if len(word_of[v]) == 12]
        if not twelve_ids: continue
        k = rng.choice([3, 5, 8, 13, 20])
        removed = rng.sample(twelve_ids, min(k, len(twelve_ids)))
        for v in removed: mask &= ~(1 << v)
        forbidden = 0
        for x in bits(mask): forbidden |= ladj[x]
        mask = refill(mask, forbidden)
    elif mode < 0.8:
        Slist = bits(mask)
        k = rng.choice([1, 2, 3, 5])
        for _ in range(min(k, len(Slist))):
            v = Slist[rng.randrange(len(Slist))]
            mask &= ~(1 << v)
        forbidden = 0
        for x in bits(mask): forbidden |= ladj[x]
        mask = refill(mask, forbidden)
    else:
        # cheap-first refill: prefer 11-words (smaller conflict footprint)
        forbidden = 0
        Slist = bits(mask)
        for _ in range(rng.choice([2, 4, 8])):
            v = Slist[rng.randrange(len(Slist))]
            mask &= ~(1 << v)
        for x in bits(mask): forbidden |= ladj[x]
        while True:
            avail = FULL & ~(forbidden | mask)
            if avail == 0: break
            pool = bits(avail)
            elevens = [v for v in pool if len(word_of[v]) == 11]
            pick_from = elevens if elevens and rng.random() < 0.7 else pool
            v = pick_from[rng.randrange(len(pick_from))]
            mask |= 1 << v; forbidden |= ladj[v]
    sz = bin(mask).count('1')
    if sz > best:
        bl = bits(mask)
        ok = all(not (ladj[bl[x]] >> bl[y]) & 1 for x in range(len(bl)) for y in range(x+1, len(bl)))
        if ok:
            best = sz; best_mask = mask
            words = sorted((word_of[v] for v in bl), key=len)
            shortw = sorted((w for w in cur if len(w) <= 8), key=len)
            json.dump(shortw + words, open('/tmp/grind/cand_long_trade.json', 'w'))
            print(f"it {it}: NEW BEST long={best} total={best+len(shortw)} ({time.time()-t0:.0f}s) -> saved", flush=True)
    if it % 5000 == 0:
        print(f"  it {it}: cur={bin(mask).count('1')} best={best} ({time.time()-t0:.0f}s)", flush=True)
        mask = best_mask
print(f"done: best long = {best} (seed {len(seed)}), {time.time()-t0:.0f}s", flush=True)
