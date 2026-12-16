import json, random, sys, time
from dgraph import build_graph

n, d = 12, 3
seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 3600
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 21

space, adj = build_graph(n, d)
NS = len(space)
FULL = (1 << NS) - 1
runs = []
for w in space:
    r = 1 if w else 0
    for i in range(1, len(w)):
        if w[i] != w[i-1]: r += 1
    runs.append(r)
rng = random.Random(seed)
idx = {w: i for i, w in enumerate(space)}

def bits(m):
    out = []
    while m:
        b = m & -m; out.append(b.bit_length()-1); m ^= b
    return out

def popcount(m):
    return bin(m).count('1')

def forbidden_of(S):
    f = 0
    for v in bits(S):
        f |= adj[v]
    return f

def greedy_color_ub(avail):
    remaining = avail; cliques = 0
    while remaining:
        cliques += 1
        bv = -1; bd = -1
        for v in bits(remaining):
            dd = bin(adj[v] & remaining).count("1")
            if dd > bd: bd = dd; bv = v
        clique = 1 << bv
        cand = remaining & adj[bv]
        while cand:
            b = cand & -cand
            v = b.bit_length()-1
            clique |= b
            cand &= adj[v] & remaining
        remaining &= ~clique
    return cliques

class BnBTimeout(Exception):
    pass

stats = {'explored': 0, 'optimal': 0, 'timeout': 0, 'timeouts': 0}

def bnb(cnt, chosen, avail, deadline):
    if time.time() > deadline:
        raise BnBTimeout
    stats['explored'] += 1
    if not avail:
        if cnt > bnb.best:
            bnb.best = cnt; bnb.best_mask = chosen
        return
    ub = cnt + greedy_color_ub(avail)
    if ub <= bnb.best:
        return
    bv = -1; bd = -1
    for v in bits(avail):
        dd = popcount(adj[v] & avail)
        if dd > bd:
            bd = dd; bv = v
    nb = 1 << bv
    bnb(cnt+1, chosen | nb, avail & ~(nb | adj[bv]), deadline)
    bnb(cnt, chosen, avail & ~nb, deadline)

def exact_repair(S, R_mask, deadline):
    Skeep = S & ~R_mask
    forb = forbidden_of(Skeep)
    avail = FULL & ~(forb | Skeep)
    if not avail:
        return Skeep, popcount(Skeep)
    bnb.best = 0; bnb.best_mask = 0
    stats['explored'] = 0
    try:
        bnb(0, 0, avail, deadline)
        stats['optimal'] += 1
    except BnBTimeout:
        stats['timeouts'] += 1
    return Skeep | bnb.best_mask, popcount(Skeep) + bnb.best

def refill(S, forbidden):
    while True:
        avail = FULL & ~(forbidden | S)
        if avail == 0: break
        pool = bits(avail)
        pool.sort(key=lambda v: popcount(adj[v] & (FULL & ~(forbidden | S))))
        v = pool[rng.randrange(min(8, len(pool)))]
        S |= 1 << v; forbidden |= adj[v]
    return S

base = json.load(open('/tmp/grind/cand_rle_482.json'))
best_mask = 0
for w in base: best_mask |= 1 << idx[w]
best = popcount(best_mask)
print(f'base {best}', flush=True)

cur = best_mask
t0 = time.time(); it = 0
while time.time() - t0 < seconds:
    it += 1
    Slist = [v for v in bits(cur) if len(space[v]) >= 11]
    k = rng.choice([12, 16, 20, 25, 30, 40, 60, 80])
    rng.shuffle(Slist)
    R_mask = 0
    for v in Slist[:k]: R_mask |= 1 << v
    deadline = time.time() + rng.choice([10, 20, 30, 45])
    cand, csz = exact_repair(cur, R_mask, deadline)
    if csz >= best:
        if csz > best:
            best = csz
            words = sorted((space[v] for v in bits(cand)), key=len)
            json.dump(words, open('/tmp/grind/cand_lens.json', 'w'))
            print(f'NEW BEST {best} at it {it} ({time.time()-t0:.0f}s)', flush=True)
        cur = cand
    if it % 10 == 0:
        el = time.time()-t0
        print(f'it {it}: cur={popcount(cur)} best={best} opt={stats["optimal"]} tmo={stats["timeouts"]} exp={stats["explored"]} ({el:.0f}s)', flush=True)

words = sorted((space[v] for v in bits(best_mask)), key=len)
json.dump(words, open('/tmp/grind/cand_lens.json', 'w'))
print(f'final best {best}', flush=True)
