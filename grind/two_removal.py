import json, time, sys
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
Slist = bits(S)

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

def exact_refill(Skeep, deadline):
    forb = 0
    for u in bits(Skeep): forb |= adj[u]
    avail = FULL & ~(forb | Skeep)
    if not avail: return pc(Skeep), True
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
n = len(Slist)
beats = []
solved = 0
tmo = 0
pairs = n*(n-1)//2
print('exhaustive 2-removal: %d pairs' % pairs, flush=True)
for i in range(n):
    u1 = Slist[i]
    for j in range(i+1, n):
        u2 = Slist[j]
        Skeep = S & ~((1 << u1) | (1 << u2))
        sz, ok = exact_refill(Skeep, time.time() + 1.0)
        if ok: solved += 1
        else: tmo += 1
        if sz > NB:
            beats.append((space[u1], space[u2], sz))
            print('*** BEAT: -%r -%r -> %d' % (space[u1], space[u2], sz), flush=True)
    if i % 50 == 0:
        el = time.time()-t0
        rate = solved/max(el,0.1)
        eta = (pairs - solved)/max(rate,1)
        print('i=%d/%d solved=%d tmo=%d beats=%d (%.0fs, %.0f/s, ETA %.0fs)' % (i, n, solved, tmo, len(beats), el, rate, eta), flush=True)
    if time.time()-t0 > 500:
        print('TIME BUDGET: partial, solved=%d' % solved, flush=True)
        break

print('DONE solved=%d tmo=%d beats=%d time=%.0fs' % (solved, tmo, len(beats), time.time()-t0), flush=True)
json.dump(beats, open('/tmp/grind/two_removal_beats.json', 'w'))
