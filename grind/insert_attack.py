import json, time, sys
from dgraph import build_graph

n, d = 12, 3
space, adj = build_graph(n, d)
NS = len(space)
FULL = (1 << NS) - 1
idx = {w: i for i, w in enumerate(space)}

def bits(m):
    out = []
    while m:
        b = m & -m; out.append(b.bit_length()-1); m ^= b
    return out

def pc(m): return bin(m).count('1')

code = json.load(open('/tmp/grind/cand_rle_482.json'))
S = 0
for w in code: S |= 1 << idx[w]

# runs for refill bias
runs = []
for w in space:
    r = 1 if w else 0
    for i in range(1, len(w)):
        if w[i] != w[i-1]: r += 1
    runs.append(r)

def clique_cover_ub(avail):
    remaining = avail; cliques = 0
    while remaining:
        cliques += 1
        bv = -1; bd = -1
        for v in bits(remaining):
            dd = pc(adj[v] & remaining)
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

def try_insert(w):
    """Remove all code-conflicts of w, add w, exact-refill the hole.
    Returns best size found (starting from 482 - conf + 1)."""
    v = idx[w]
    conf = adj[v] & S
    k = pc(conf)
    Skeep = S & ~conf
    avail = FULL & ~((Skeep | (Skeep & 0)) | 0)
    # forbidden = neighbors of Skeep
    forb = 0
    for u in bits(Skeep): forb |= adj[u]
    avail = FULL & ~(forb | Skeep)
    # exact BnB on avail (clique-cover bound), short deadline
    best = [pc(Skeep), 0]
    deadline = time.time() + 3.0
    def bnb(cnt, chosen, av):
        if time.time() > deadline: raise TimeoutError
        if not av:
            if cnt > best[0]: best[0] = cnt; best[1] = chosen
            return
        if cnt + clique_cover_ub(av) <= best[0]: return
        bv2 = -1; bd2 = -1
        for u in bits(av):
            dd = pc(adj[u] & av)
            if dd > bd2: bd2 = dd; bv2 = u
        nb = 1 << bv2
        bnb(cnt+1, chosen | nb, av & ~(nb | adj[bv2]))
        bnb(cnt, chosen, av & ~nb)
    try:
        bnb(0, 0, avail | (1 << v) if not (forb >> v) & 1 else avail)
    except TimeoutError:
        pass
    return best[0], k

t0 = time.time()
hist = {}
checked = 0
beats = []
outside = [w for w in space if not (S >> idx[w]) & 1]
# order by conflict count ascending (cheapest first)
degs = []
for w in outside:
    v = idx[w]
    k = pc(adj[v] & S)
    degs.append((k, w))
degs.sort()

print('insertion-degree histogram:', flush=True)
from collections import Counter
h = Counter(k for k, _ in degs)
for k in sorted(h): print('  conflicts %2d: %4d words' % (k, h[k]), flush=True)

for k, w in degs:
    if k > 30: break
    sz, conf = try_insert(w)
    checked += 1
    if sz > len(code):
        beats.append((w, conf, sz))
        print('BEAT CANDIDATE: insert %r remove %d -> %d' % (w, conf, sz), flush=True)
    if checked % 500 == 0:
        print('checked %d/%d (%.0fs), best so far %d' % (checked, len(degs), time.time()-t0, max([b[2] for b in beats], default=len(code))), flush=True)
    if time.time() - t0 > 400: break

print('DONE checked=%d beats=%d time=%.0fs' % (checked, len(beats), time.time()-t0), flush=True)
json.dump(beats, open('/tmp/grind/insert_beats.json', 'w'))
