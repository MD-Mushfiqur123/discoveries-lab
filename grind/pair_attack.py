import json, time
from dgraph import build_graph

space, adj = build_graph(12, 3)
NS = len(space); FULL = (1 << NS) - 1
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
NB = len(code)

outside = [(pc(adj[v] & S), v) for v in range(NS) if not (S >> v) & 1]
outside.sort()
print('outside words:', len(outside), flush=True)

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

def refill_bnb(Skeep, avail, deadline):
    best = [pc(Skeep), 0]
    def bnb(cnt, chosen, av):
        if time.time() > deadline: raise TimeoutError
        if not av:
            if cnt > best[0]: best[0] = cnt; best[1] = chosen
            return
        if cnt + clique_cover_ub(av) <= best[0]: return
        bv = -1; bd = -1
        for u in bits(av):
            dd = pc(adj[u] & av)
            if dd > bd: bd = dd; bv = u
        nb = 1 << bv
        bnb(cnt+1, chosen | nb, av & ~(nb | adj[bv]))
        bnb(cnt, chosen, av & ~nb)
    try:
        bnb(0, 0, avail)
        return best[0], True
    except TimeoutError:
        return best[0], False

t0 = time.time()
beats = []
solved = 0
timed_out = 0
MAXD = 5
pool = [(k, v) for k, v in outside if k <= MAXD]
print('pool (deg<=%d): %d words -> %d pairs' % (MAXD, len(pool), len(pool)*(len(pool)-1)//2), flush=True)

for i in range(len(pool)):
    k1, v1 = pool[i]
    if time.time() - t0 > 480: break
    c1 = adj[v1] & S
    for j in range(i+1, len(pool)):
        k2, v2 = pool[j]
        if adj[v1] >> v2 & 1: continue  # pair conflicts with each other
        conf = c1 | (adj[v2] & S)
        k = pc(conf)
        if k > 12: continue
        Skeep = S & ~conf
        withboth = Skeep | (1 << v1) | (1 << v2)
        start = NB - k + 2
        if start + 0 <= NB and k >= 2:
            # need refill >= k-1 extra to beat NB; quick UB prune
            forb = 0
            for u in bits(Skeep): forb |= adj[u]
            avail = FULL & ~(forb | Skeep) & ~((1 << v1) | (1 << v2))
            if pc(avail) == 0:
                continue
        sz, ok = refill_bnb(withboth, withboth | 0, 0) if False else (0, True)
        forb = 0
        for u in bits(Skeep): forb |= adj[u]
        avail = FULL & ~(forb | Skeep)
        avail &= ~((1 << v1) | (1 << v2))
        sz, ok = refill_bnb(withboth, avail, time.time() + 1.0)
        if ok: solved += 1
        else: timed_out += 1
        if sz > NB:
            beats.append((space[v1], space[v2], k, sz))
            print('*** BEAT: +%r +%r remove %d -> %d' % (space[v1], space[v2], k, sz), flush=True)
    if i % 200 == 0:
        print('i=%d/%d solved=%d timeout=%d beats=%d (%.0fs)' % (i, len(pool), solved, timed_out, len(beats), time.time()-t0), flush=True)

print('DONE pairs solved=%d timed_out=%d beats=%d time=%.0fs' % (solved, timed_out, len(beats), time.time()-t0), flush=True)
json.dump(beats, open('/tmp/grind/pair_beats.json', 'w'))
