#!/usr/bin/env python3
"""msfq3-eng-25112010 — deep redesign: memetic parallel tempering with
adaptive penalty, tabu memory, and exact-LNS polish.

Paper-grounded components (library: /tmp/grind/papers100, 99 PDFs):

1. Parallel tempering (replica exchange): 6 replicas, uneven ladder
   [2.0, 1.1, 0.6, 0.3, 0.12, 0.04]; pairwise Metropolis swaps.
2. Adaptive Lagrangian penalty (local-search penalty literature):
   LAM rises when the replica carries conflicts, relaxes when
   conflict-free — escapes penalty miscalibration automatically.
3. Tabu memory (Battiti reactive search): a vertex flipped in the last
   TENURE moves cannot flip again in that replica; breaks 2-cycles.
4. Memetic crossover (memetic GA literature): every CROSS_EVERY
   iterations, union the two best replicas, peel max-degree conflicts,
   refill RLE-biased, and inject the child into the hottest replica.
5. Exact-LNS polish (hybrid exact-heuristic): every POLISH_EVERY
   iterations, a random 30-word window is re-solved exactly with the
   corrected clique-cover bound.
6. VT run-count bias (single-deletion-codes literature) in refills.

Honesty: any candidate above 482 must pass external 2-method
verification (LCS DP + subsequence enumeration) before any claim.
"""

import json, random, sys, time
from dgraph import build_graph

seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 240
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1

space, adj = build_graph(12, 3)
NS = len(space)
FULL = (1 << NS) - 1
idx = {w: i for i, w in enumerate(space)}
runs = []
for w in space:
    r = 1 if w else 0
    for i in range(1, len(w)):
        if w[i] != w[i-1]: r += 1
    runs.append(r)
rng = random.Random(seed)

TEMPS = [2.0, 1.1, 0.6, 0.3, 0.12, 0.04]
BETA = [1.0 / T for T in TEMPS]
LAM0 = 3.0
LAM_MIN, LAM_MAX = 1.5, 6.0
TENURE = 40
SWAP_EVERY = 15_000
CROSS_EVERY = 60_000
POLISH_EVERY = 80_000
KICK_STAG = 300_000

def pc(m): return bin(m).count('1')
def bits(m):
    out = []
    while m:
        b = m & -m; out.append(b.bit_length()-1); m ^= b
    return out

def conflicts(S):
    c = 0
    for v in bits(S):
        c += pc(adj[v] & S)
    return c // 2

class Replica:
    __slots__ = ('S', 'E', 'lam', 'tabu', 'free_since')
    def __init__(self, S):
        self.S = S
        self.lam = LAM0
        self.tabu = {}
        self.free_since = 0
        conf = 0
        for v in bits(S):
            conf += pc(adj[v] & S)
        self.E = -pc(S) + self.lam * (conf // 2)

def energy(S):
    conf = 0
    for v in bits(S):
        conf += pc(adj[v] & S)
    return conf // 2

def size_conf(S):
    conf = 0
    for v in bits(S):
        conf += pc(adj[v] & S)
    return pc(S), conf // 2

def forbidden_of(S):
    f = 0
    for v in bits(S):
        f |= adj[v]
    return f

def greedy_build():
    S = 0; forb = 0
    while True:
        avail = FULL & ~(forb | S)
        if not avail: return S
        pool = bits(avail)
        pool.sort(key=lambda v: runs[v] + rng.random() * 6 - 3)
        v = pool[rng.randrange(min(6, len(pool)))]
        S |= 1 << v; forb |= adj[v]

def refill(S, forbidden, deadline=None):
    while True:
        avail = FULL & ~(forbidden | S)
        if not avail: return S
        pool = bits(avail)
        if len(pool) > 12:
            pool.sort(key=lambda v: runs[v] + rng.random() * 4 - 2)
            pool = pool[:8]
        v = pool[rng.randrange(len(pool))]
        S |= 1 << v
        forbidden |= adj[v]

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

def exact_polish(S, k=30, deadline=4.0):
    Slist = bits(S)
    rng.shuffle(Slist)
    R = 0
    for v in Slist[:k]: R |= 1 << v
    Skeep = S & ~R
    forb = forbidden_of(Skeep)
    avail = FULL & ~(forb | Skeep)
    if not avail: return S
    best = [pc(Skeep), 0]
    def bnb(cnt, chosen, av, dl):
        if time.time() > dl: raise TimeoutError
        if not av:
            if cnt > best[0]: best[0] = cnt; best[1] = chosen
            return
        if cnt + clique_cover_ub(av) <= best[0]: return
        bv = -1; bd = -1
        for u in bits(av):
            dd = pc(adj[u] & av)
            if dd > bd: bd = dd; bv = u
        nb = 1 << bv
        bnb(cnt+1, chosen | nb, av & ~(nb | adj[bv]), dl)
        bnb(cnt, chosen, av & ~nb, dl)
    try:
        bnb(0, 0, avail, time.time() + deadline)
        return Skeep | best[1]
    except TimeoutError:
        return Skeep | best[1] if best[1] else S

def crossover(A, B):
    U = A | B
    while True:
        lst = bits(U)
        if not lst: break
        bv = -1; bd = -1
        for v in lst:
            dd = pc(adj[v] & U)
            if dd > bd: bd = dd; bv = v
        if bd <= 0: break
        U &= ~(1 << bv)
    return refill(U, forbidden_of(U))

# init
base = greedy_build()
reps = []
for t in range(len(TEMPS)):
    S = base
    for _ in range(t * 250):
        v = rng.randrange(NS)
        S ^= 1 << v
    reps.append(Replica(S))

code = json.load(open('/tmp/grind/cand_rle_482.json'))
BEST = len(code)
print(f'[msfq3] greedy base={pc(base)}, record={BEST}', flush=True)

t0 = time.time()
it = 0
last_best_it = 0
next_log = 50_000
while time.time() - t0 < seconds:
    for t in range(len(TEMPS)):
        r = reps[t]
        v = rng.randrange(NS)
        if v in r.tabu and r.tabu[v] > it:
            continue
        S = r.S
        if (S >> v) & 1:
            dE = 1 - r.lam * pc(adj[v] & S)
        else:
            dE = -1 + r.lam * pc(adj[v] & S)
        T = TEMPS[t]
        if dE <= 0 or rng.random() < pow(2.718281828, -dE / T):
            r.S = S ^ (1 << v)
            r.tabu[v] = it + TENURE
            sz, cf = size_conf(r.S)
            r.E = -sz + r.lam * cf
            # adaptive penalty
            if cf > 0:
                r.lam = min(LAM_MAX, r.lam + 0.001)
                r.free_since = it
            else:
                if it - r.free_since > 50_000 and r.lam > LAM_MIN:
                    r.lam = max(LAM_MIN, r.lam - 0.001)
    it += 1

    if it % SWAP_EVERY == 0:
        t = rng.randrange(len(TEMPS) - 1)
        dE = reps[t].E - reps[t + 1].E
        dB = (BETA[t] - BETA[t + 1]) * dE
        if dB >= 0 or rng.random() < pow(2.718281828, -dB):
            reps[t].S, reps[t + 1].S = reps[t + 1].S, reps[t].S
            reps[t].E, reps[t + 1].E = reps[t + 1].E, reps[t].E

    if it % CROSS_EVERY == 0:
        order = sorted(range(len(TEMPS)), key=lambda t: pc(reps[t].S), reverse=True)
        a, b = order[0], order[1]
        child = crossover(reps[a].S, reps[b].S)
        if pc(child) >= pc(reps[0].S):
            reps[0] = Replica(child)

    if it % POLISH_EVERY == 0:
        t = len(TEMPS) - 1
        polished = exact_polish(reps[t].S)
        if pc(polished) >= pc(reps[t].S):
            reps[t] = Replica(polished)

    if it - last_best_it > KICK_STAG:
        for t in range(len(TEMPS)):
            for _ in range(400):
                v = rng.randrange(NS)
                reps[t].S ^= 1 << v
            conf = sum(pc(adj[v] & reps[t].S) for v in bits(reps[t].S))
            reps[t].E = -pc(reps[t].S) + reps[t].lam * (conf // 2)
            reps[t].lam = LAM0
        last_best_it = it
        print(f'[msfq3] reactive kick at it {it}', flush=True)

    if it % 5_000 == 0:
        for t in range(len(TEMPS)):
            S = reps[t].S
            sz, cf = size_conf(S)
            if cf == 0 and sz > BEST:
                BEST = sz
                last_best_it = it
                words = sorted((space[x] for x in bits(S)), key=len)
                json.dump(words, open('/tmp/grind/cand_msfq3.json', 'w'))
                print(f'[msfq3] NEW BEST {BEST} at it {it} T={TEMPS[t]} ({time.time()-t0:.0f}s)', flush=True)
            elif cf == 0 and sz >= BEST - 2:
                last_best_it = max(last_best_it, it - KICK_STAG // 2)

    if it >= next_log:
        sizes = [pc(r.S) for r in reps]
        cfs = [size_conf(r.S)[1] for r in reps]
        print(f'[msfq3] it {it}: sizes={sizes} conf={cfs} best={BEST} ({time.time()-t0:.0f}s)', flush=True)
        next_log += 50_000

sizes = [pc(r.S) for r in reps]
print(f'[msfq3] done best={BEST} final sizes={sizes}', flush=True)
