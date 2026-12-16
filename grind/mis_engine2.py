import json, sys, time, random, itertools

N_LEN = 12

def build():
    words = []
    for L in range(1, N_LEN + 1):
        for tup in itertools.product((0, 1), repeat=L):
            words.append(''.join(map(str, tup)))
    idx = {w: i for i, w in enumerate(words)}
    N = len(words)
    adj = [0] * N

    def edge(a, b):
        adj[a] |= 1 << b
        adj[b] |= 1 << a

    for L in range(1, N_LEN + 1):
        d = {}
        for i, w in enumerate(words):
            if len(w) != L: continue
            for j in range(L):
                ds = w[:j] + w[j+1:]
                d.setdefault(ds, []).append(i)
        for grp in d.values():
            if len(grp) < 2: continue
            for x in range(len(grp)):
                mx = adj[grp[x]]
                for y in range(x + 1, len(grp)):
                    if not (mx >> grp[y]) & 1:
                        edge(grp[x], grp[y])

    for L in range(2, N_LEN + 1):
        for i, w in enumerate(words):
            if len(w) != L: continue
            seen = set()
            for j in range(L):
                ds = w[:j] + w[j+1:]
                if ds in seen: continue
                seen.add(ds)
                k = idx.get(ds)
                if k is not None:
                    edge(i, k)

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
                    if k is not None:
                        edge(i, k)
    return words, adj, N

def main():
    t0 = time.time()
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    budget = float(sys.argv[2]) if len(sys.argv) > 2 else 420
    words, adj, N = build()
    FULL = (1 << N) - 1
    rng = random.Random(seed)

    def greedy_fill(Smask):
        forbidden = 0
        for x in bits(Smask): forbidden |= adj[x]
        while True:
            avail = FULL & ~(forbidden | Smask)
            if avail == 0: return Smask, forbidden
            # pick random set bit
            pool = []
            m = avail
            while m:
                b = m & -m
                pool.append(b.bit_length() - 1)
                m ^= b
            v = pool[rng.randrange(len(pool))]
            Smask |= 1 << v
            forbidden |= adj[v]

    def bits(m):
        out = []
        while m:
            b = m & -m
            out.append(b.bit_length() - 1)
            m ^= b
        return out

    order = list(range(N))
    rng.shuffle(order)
    Smask = 0
    for i in order:
        if not (adj[i] & Smask):
            Smask |= 1 << i
    Smask, _ = greedy_fill(Smask)
    best = bin(Smask).count('1')
    best_mask = Smask
    print(f"start: {best}", flush=True)

    it = 0
    while time.time() - t0 < budget:
        r = rng.choice([1, 1, 2, 2, 3, 4, 6, 10, 20, 40])
        Slist = bits(Smask)
        for _ in range(min(r, len(Slist))):
            v = Slist[rng.randrange(len(Slist))]
            Smask ^= 1 << v
        Smask, _ = greedy_fill(Smask)
        it += 1
        sz = bin(Smask).count('1')
        if sz > best:
            best = sz; best_mask = Smask
            print(f"  ruin {it}: new best = {best}  ({time.time()-t0:.0f}s)", flush=True)
    bl = bits(best_mask)
    ok = True
    for x in range(len(bl)):
        ax = adj[bl[x]]
        for y in range(x + 1, len(bl)):
            if (ax >> bl[y]) & 1:
                ok = False; break
        if not ok: break
    print(f"ILS-ruin done: best = {best} (target > 480), verified={'OK' if ok else 'FAIL'}, restarts={it}", flush=True)
    if ok and best > 480:
        code = sorted((words[i] for i in bl), key=len)
        json.dump(code, open('beats/D2-12-3-ILS.json', 'w'))
        print(f"*** BEAT: {best} > 480, saved beats/D2-12-3-ILS.json", flush=True)

main()
