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
Slist = bits(S)
n = len(Slist)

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
beats = []
solved = 0
tmo = 0
# prioritize triples with lowest combined conflict: sort removals by degree-in-code
degS = [(pc(adj[v] & S), v) for v in Slist]
degS.sort()
order = [v for _, v in degS]
P = 24  # first 24 lowest-degree removal candidates -> C(24,3) = 2024 triples? too few; use 60 -> 34220
P = 60
print('exhaustive 3-removal on %d lowest-degree code words: %d triples' % (P, P*(P-1)*(P-2)//6), flush=True)
for i in range(P):
    if time.time()-t0 > 3500: break
    for j in range(i+1, P):
        for k in range(j+1, P):
            Skeep = S & ~((1 << order[i]) | (1 << order[j]) | (1 << order[k]))
            sz, ok = exact_refill(Skeep, time.time() + 1.0)
            if ok: solved += 1
            else: tmo += 1
            if sz > NB:
                beats.append((space[order[i]], space[order[j]], space[order[k]], sz))
                print('*** BEAT: -%r -%r -%r -> %d' % (space[order[i]], space[order[j]], space[order[k]], sz), flush=True)
    if i % 5 == 0:
        print('i=%d/%d solved=%d tmo=%d beats=%d (%.0fs)' % (i, P, solved, tmo, len(beats), time.time()-t0), flush=True)

print('DONE solved=%d tmo=%d beats=%d time=%.0fs' % (solved, tmo, len(beats), time.time()-t0), flush=True)
json.dump(beats, open('/tmp/grind/three_removal_beats.json', 'w'))
