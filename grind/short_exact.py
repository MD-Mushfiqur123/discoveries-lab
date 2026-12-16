import json, itertools, sys, time
from dgraph import build_graph

n, d = 12, 3
space, adj_full = build_graph(n, d)

short_ids = [i for i, w in enumerate(space) if len(w) <= 8]
remap = {g: k for k, g in enumerate(short_ids)}
NS = len(short_ids)
adj = [0]*NS
for k, g in enumerate(short_ids):
    m = adj_full[g]; out = 0
    while m:
        b = m & -m; j = b.bit_length()-1; m ^= b
        if j in remap: out |= 1 << remap[j]
    adj[k] = out
word_of = [space[g] for g in short_ids]
print(f"short graph: {NS} nodes, edges {sum(bin(a).count('1') for a in adj)//2}", flush=True)

cur482 = set(json.load(open('/tmp/grind/cand_rle_482.json')))
seed_mask = 0
for k, w in enumerate(word_of):
    if w in cur482: seed_mask |= 1 << k
best = bin(seed_mask).count('1')
best_mask = seed_mask
print(f"current short-block size: {best}", flush=True)

FULL = (1 << NS) - 1
t0 = time.time(); nodes = 0
TIME_LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 3300

def clique_cover_bound(P):
    # partition P into cliques; MIS(P) <= number of cliques
    cnt = 0; m = P
    while m:
        cnt += 1
        b = m & -m; v = b.bit_length()-1
        m &= ~(1 << v)
        cand = m & adj[v]
        while cand:
            b = cand & -cand; u = b.bit_length()-1
            m &= ~(1 << u)
            cand &= adj[u]
            cand &= m
    return cnt

def expand(C, P):
    global best, best_mask, nodes
    nodes += 1
    if P == 0:
        sz = bin(C).count('1')
        if sz > best:
            best = sz; best_mask = C
            print(f"*** new best: {sz} ({time.time()-t0:.0f}s)", flush=True)
        return
    szC = bin(C).count('1')
    if szC + bin(P).count('1') <= best:
        return
    if szC + clique_cover_bound(P) <= best:
        return
    if nodes % 100000 == 0:
        print(f"  nodes={nodes} best={best} C={szC} P={bin(P).count('1')} ({time.time()-t0:.0f}s)", flush=True)
        if time.time() - t0 > TIME_LIMIT: raise TimeoutError
    bestv, bestdeg = -1, -1
    m = P
    while m:
        b = m & -m; v = b.bit_length()-1; m ^= b
        degv = bin(adj[v] & P).count('1')
        if degv > bestdeg: bestdeg, bestv = degv, v
    v = bestv
    expand(C | (1 << v), P & ~((1 << v) | adj[v]))
    expand(C, P & ~(1 << v))

try:
    expand(0, FULL)
    print(f"EXACT short-block MIS = {best} (PROVEN optimal, {nodes} nodes, {time.time()-t0:.0f}s)", flush=True)
except TimeoutError:
    print(f"time limit: best = {best} (NOT proven, {nodes} nodes, {time.time()-t0:.0f}s)", flush=True)

bl = [k for k in range(NS) if (best_mask >> k) & 1]
words = sorted((word_of[k] for k in bl), key=len)
longb = sorted((w for w in cur482 if len(w) >= 11), key=len)
json.dump(words + longb, open('/tmp/grind/cand_short_bnb.json', 'w'))
print(f"best short block = {len(words)}; candidate total = {len(words)+len(longb)}", flush=True)
