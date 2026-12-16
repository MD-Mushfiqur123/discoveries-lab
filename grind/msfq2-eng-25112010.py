#!/usr/bin/env python3
"""msfq2-eng-25112010 — Parallel Tempering runner (paper-engineered).

Redesign of msfq-eng-25112010 based on 10 downloaded papers:

1. parallel_tempering.pdf (physics/0508111) — run replicas at FIXED
   temperatures and swap configurations between neighbours instead of
   a single cooling schedule. Avoids the freezing problem of the old
   runner (cur collapsed to 347 while best stayed 482).
2. variable_annealing_parallelism.pdf (1709.02877) — annealing length
   per temperature, not one monolithic schedule.
3. reactive_tabu.pdf (0712.0451, Battiti) — REACTIVE control: when
   search stagnates, escalate diversity (heat kick) instead of
   restarting blindly.
4. single_deletion_codes.pdf (math/0207197) — VT structure; the
   run-count is the deletion-ball cost, used as move bias.
5. two_deletion_codes.pdf (1806.09240), upper_bounds_deletions.pdf
   (1001.1600) — packing context for feasibility checks.
6. hybrid_lns.pdf, parallel_mis.pdf, metropolis_lower_bounds.pdf,
   funsearch.pdf — hybridization and evaluation discipline.

Architecture:
- R=5 replicas at fixed temperatures [1.5, 0.8, 0.4, 0.15, 0.05]
- Metropolis dynamics per replica (penalty form, LAM=3)
- Every SWAP_EVERY iterations, attempt pairwise replica swaps with
  the standard parallel-tempering acceptance
- Reactive kick: no global improvement for STAG_IT iterations ->
  heat burst on all replicas
- Best conflict-free configuration saved; candidates > 482 require
  external 2-method verification before any claim
"""

import json, random, sys, time
from dgraph import build_graph

seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 3600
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
LAM = 3.0
TEMPS = [1.5, 0.8, 0.4, 0.15, 0.05]
SWAP_EVERY = 20_000
STAG_IT = 400_000
KICK_BOOST = 4.0
BETA = [1.0 / T for T in TEMPS]

def pc(m): return bin(m).count('1')
def bits(m):
    out = []
    while m:
        b = m & -m; out.append(b.bit_length()-1); m ^= b
    return out

def energy(S):
    conf = 0
    for v in bits(S):
        conf += pc(adj[v] & S)
    return -pc(S) + LAM * (conf // 2)

def conflicts(S):
    c = 0
    for v in bits(S):
        c += pc(adj[v] & S)
    return c // 2

# initialize replicas: hottest from greedy, others perturbations of it
def greedy_build(bias=6):
    S = 0; forb = 0
    while True:
        avail = FULL & ~(forb | S)
        if not avail: return S
        pool = bits(avail)
        pool.sort(key=lambda v: runs[v] + rng.random() * bias - bias / 2)
        v = pool[rng.randrange(min(6, len(pool)))]
        S |= 1 << v; forb |= adj[v]

base = greedy_build()
reps = []
for t in range(len(TEMPS)):
    S = base
    for _ in range(t * 200):
        v = rng.randrange(NS)
        S ^= 1 << v
    reps.append(S)
energies = [energy(S) for S in reps]

code = json.load(open('/tmp/grind/cand_rle_482.json'))
best = len(code)
best_words = None
print(f'[msfq2] base greedy={pc(base)}, record target={best}', flush=True)

t0 = time.time()
it = 0
last_improve = 0
next_log = 100_000
metropolis = pow(2.718281828, 1.0)

while time.time() - t0 < seconds:
    # one sweep: each replica attempts one move
    for t in range(len(TEMPS)):
        v = rng.randrange(NS)
        S = reps[t]
        if (S >> v) & 1:
            dE = 1 - LAM * pc(adj[v] & S)
        else:
            dE = -1 + LAM * pc(adj[v] & S)
        T = TEMPS[t]
        if dE <= 0 or rng.random() < pow(2.718281828, -dE / T):
            reps[t] = S ^ (1 << v)
            energies[t] += dE
    it += 1

    # parallel tempering swap between adjacent replicas
    if it % SWAP_EVERY == 0:
        t = rng.randrange(len(TEMPS) - 1)
        dE = energies[t] - energies[t + 1]
        dB = (BETA[t] - BETA[t + 1]) * dE
        if dB >= 0 or rng.random() < pow(2.718281828, -dB):
            reps[t], reps[t + 1] = reps[t + 1], reps[t]
            energies[t], energies[t + 1] = energies[t + 1], energies[t]

    # reactive control
    if it - last_improve > STAG_IT:
        for t in range(len(TEMPS)):
            for _ in range(300):
                v = rng.randrange(NS)
                reps[t] ^= 1 << v
            energies[t] = energy(reps[t])
        last_improve = it
        print(f'[msfq2] reactive kick at it {it}', flush=True)

    # global best check
    if it % 10_000 == 0:
        for t in range(len(TEMPS)):
            S = reps[t]
            if pc(S) > best and conflicts(S) == 0:
                best = pc(S)
                best_words = sorted((space[x] for x in bits(S)), key=len)
                json.dump(best_words, open('/tmp/grind/cand_msfq2.json', 'w'))
                last_improve = it
                print(f'[msfq2] NEW BEST {best} at it {it} T={TEMPS[t]} ({time.time()-t0:.0f}s)', flush=True)
            elif pc(S) > 460 and conflicts(S) == 0:
                last_improve = max(last_improve, it - STAG_IT // 2)

    if it >= next_log:
        print(f'[msfq2] it {it}: sizes={[pc(S) for S in reps]} best={best} ({time.time()-t0:.0f}s, {it/max(time.time()-t0,1):.0f} it/s)', flush=True)
        next_log += 100_000

words = None
for S in reps:
    if conflicts(S) == 0 and pc(S) >= best:
        best = pc(S)
        words = sorted((space[x] for x in bits(S)), key=len)
if words:
    json.dump(words, open('/tmp/grind/cand_msfq2.json', 'w'))
print(f'[msfq2] done best={best} ({time.time()-t0:.0f}s)', flush=True)
