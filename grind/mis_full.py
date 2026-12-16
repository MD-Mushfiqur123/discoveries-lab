import json, sys, time, random, itertools

N_LEN = 12

def build():
    words = ['']
    for L in range(1, N_LEN + 1):
        for tup in itertools.product((0, 1), repeat=L):
            words.append(''.join(map(str, tup)))
    idx = {w: i for i, w in enumerate(words)}
    N = len(words)
    adj = [0] * N

    def edge(a, b):
        adj[a] |= 1 << b; adj[b] |= 1 << a

    for L in range(1, N_LEN + 1):
        d = {}
        for i, w in enumerate(words):
            if len(w) != L: continue
            for j in range(L):
                d.setdefault(w[:j] + w[j+1:], set()).add(i)
        for grp in d.values():
            g = sorted(grp)
            for x in range(len(g)):
                mx = adj[g[x]]
                for y in range(x + 1, len(g)):
                    if not (mx >> g[y]) & 1:
                        edge(g[x], g[y])

    for L in range(2, N_LEN + 1):
        for i, w in enumerate(words):
            if len(w) != L: continue
            seen = set()
            for j in range(L):
                ds = w[:j] + w[j+1:]
                if ds in seen: continue
                seen.add(ds)
                k = idx.get(ds)
                if k is not None: edge(i, k)

    for L in range(3, N_LEN + 1):
        for i, w in enumerate(words):
            if len(w) != L: continue
            seen = set()
            for a in range(L - 1):
                wa = w[:a] + w[a+1:]
                for b in range(a + 1, L):
                    ds = wa[:b-1] + wa[b:]
                    if ds in seen: continue
                    seen.add(ds)
                    k = idx.get(ds)
                    if k is not None: edge(i, k)

    for i in range(N):
        adj[i] &= ~(1 << i)
    return words, adj, N, idx

def main():
    t0 = time.time()
    seed_no = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    budget = float(sys.argv[2]) if len(sys.argv) > 2 else 500
    words, adj, N, idx = build()
    FULL = (1 << N) - 1
    rng = random.Random(seed_no * 7919 + 13)
    print(f"full graph: {N} nodes, build {time.time()-t0:.0f}s", flush=True)

    def bits(m):
        out = []
        while m:
            b = m & -m; out.append(b.bit_length() - 1); m ^= b
        return out

    # seed from best known
    seed_words = json.load(open('beats/D2-12-3-481.json'))
    Smask = 0
    for w in seed_words:
        Smask |= 1 << idx[w]
    for i in bits(Smask):
        assert not (adj[i] & Smask), "seed conflict"
    best = bin(Smask).count('1')
    best_mask = Smask
    print(f"seed: {best}", flush=True)

    def refill(Smask):
        forbidden = 0
        for x in bits(Smask): forbidden |= adj[x]
        while True:
            avail = FULL & ~(forbidden | Smask)
            if avail == 0: return Smask
            pool = bits(avail)
            v = pool[rng.randrange(len(pool))]
            Smask |= 1 << v
            forbidden |= adj[v]

    it = 0
    cur_best = best
    while time.time() - t0 < budget:
        r = rng.choice([1, 1, 2, 2, 3, 3, 4, 5, 6, 8, 10, 15, 25, 40, 60, 100, 160])
        Slist = bits(Smask)
        for _ in range(min(r, len(Slist))):
            v = Slist[rng.randrange(len(Slist))]
            Smask ^= 1 << v
        Smask = refill(Smask)
        it += 1
        sz = bin(Smask).count('1')
        if sz > cur_best:
            cur_best = sz
            print(f"  it {it}: NEW BEST = {sz}  ({time.time()-t0:.0f}s)", flush=True)
    if cur_best > best:
        bl = bits(best_mask)
        ok = all(not (adj[bl[x]] >> bl[y]) & 1 for x in range(len(bl)) for y in range(x + 1, len(bl)))
        if ok:
            code = sorted((words[i] for i in bl), key=len)
            json.dump(code, open(f'beats/D2-12-3-{cur_best}-seed{seed_no}.json', 'w'))
            print(f"IMPROVED: {best} -> {cur_best}, saved (adjacency-verified)", flush=True)
    print(f"round done: seed {seed_no}, best {cur_best} (start {best}), restarts {it}", flush=True)

main()
