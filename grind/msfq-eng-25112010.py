import json, random, sys, time
from dgraph import build_graph

n, d = 12, 3
seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 3600
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 42
TARGET_IT = 10_000_000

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

def pc(m): return bin(m).count('1')

def forbidden_of(S):
    f = 0
    for v in bits(S): f |= adj[v]
    return f

def color_ub(avail):
    remaining = avail; colors = 0
    while remaining:
        colors += 1
        cand = remaining
        while cand:
            b = cand & -cand
            v = b.bit_length()-1
            cand &= ~(b | adj[v])
            remaining &= ~b
    return colors

LAM = 3.0

def energy(S):
    conf = 0
    for v in bits(S):
        conf += pc(adj[v] & S)
    return -(pc(S)) + LAM * (conf // 2)

def exact_polish(S, k, deadline):
    Slist = bits(S)
    rng.shuffle(Slist)
    R_mask = 0
    for v in Slist[:k]: R_mask |= 1 << v
    Skeep = S & ~R_mask
    forb = forbidden_of(Skeep)
    avail = FULL & ~(forb | Skeep)
    if not avail: return Skeep
    best = 0; bestm = 0
    def bnb(cnt, chosen, av):
        nonlocal best, bestm
        if time.time() > deadline: raise TimeoutError
        if not av:
            if cnt > best: best = cnt; bestm = chosen
            return
        if cnt + color_ub(av) <= best: return
        bv = -1; bd = -1
        for v in bits(av):
            dd = pc(adj[v] & av)
            if dd > bd: bd = dd; bv = v
        nb = 1 << bv
        bnb(cnt+1, chosen | nb, av & ~(nb | adj[bv]))
        bnb(cnt, chosen, av & ~nb)
    try:
        bnb(0, 0, avail)
    except TimeoutError:
        pass
    return Skeep | bestm if bestm else S

base = json.load(open('/tmp/grind/cand_rle_482.json'))
seed_mask = 0
for w in base: seed_mask |= 1 << idx[w]
best = pc(seed_mask); best_mask = seed_mask
print(f'[msfq-eng-25112010] base {best}', flush=True)

cur = seed_mask
curE = energy(cur)
T0, Tend = 1.2, 0.04
t0 = time.time(); it = 0; polished = 0
next_log = 500_000

while it < TARGET_IT and time.time() - t0 < seconds:
    frac = it / TARGET_IT
    T = T0 * (Tend / T0) ** frac
    if it % 500_000 == 0 and it > 0:
        S2 = exact_polish(cur, 25, time.time() + 4)
        polished += 1
        if pc(S2) >= pc(cur):
            cur = S2; curE = energy(cur)
    v = rng.randrange(NS)
    inS = (cur >> v) & 1
    if inS:
        dE = 1 - LAM * pc(adj[v] & cur)
        if dE <= 0 or rng.random() < pow(2.718281828, -dE / T):
            cur &= ~(1 << v); curE += dE
    else:
        c = pc(adj[v] & cur)
        dE = -1 + LAM * c
        if dE <= 0 or rng.random() < pow(2.718281828, -dE / T):
            cur |= 1 << v; curE += dE
    it += 1
    if it % 10_000 == 0:
        if curE < energy(cur): pass
        sz = pc(cur)
        conf2 = sum(pc(adj[v] & cur) for v in bits(cur)) // 2
        if conf2 == 0 and sz > best:
            best = sz; best_mask = cur
            words = sorted((space[v] for v in bits(cur)), key=len)
            json.dump(words, open('/tmp/grind/cand_mushfiq.json', 'w'))
            print(f'[msfq-eng-25112010] NEW BEST {best} at it {it} ({time.time()-t0:.0f}s)', flush=True)
    if it >= next_log:
        el = time.time()-t0
        print(f'[msfq-eng-25112010] it {it}: cur={pc(cur)} E={curE} T={T:.3f} polish={polished} best={best} ({el:.0f}s, {it/max(el,1):.0f} it/s)', flush=True)
        next_log += 500_000

sz = pc(cur)
conf2 = sum(pc(adj[v] & cur) for v in bits(cur)) // 2
print(f'[msfq-eng-25112010] final it {it}: cur={sz} conflicts={conf2} best={best}', flush=True)
if conf2 == 0 and pc(cur) >= pc(best_mask):
    best_mask = cur; best = pc(cur)
words = sorted((space[v] for v in bits(best_mask)), key=len)
json.dump(words, open('/tmp/grind/cand_mushfiq.json', 'w'))
print(f'[msfq-eng-25112010] saved {best}', flush=True)
