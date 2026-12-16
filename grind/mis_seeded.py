import json, sys, time, random, itertools

def main():
    t0 = time.time()
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    budget = float(sys.argv[2]) if len(sys.argv) > 2 else 430
    words480 = [''.join(map(str, w)) for w in json.load(open('/tmp/grind/witnesses/D2-12-3-480.json'))]

    short = [w for w in words480 if len(w) <= 8]
    long_seed = [w for w in words480 if len(w) >= 11]
    print(f"short block: {len(short)}, long seed: {len(long_seed)}", flush=True)
    assert len(short) + len(long_seed) == 480

    # space: lengths 10-12
    space = []
    for L in (10, 11, 12):
        for tup in itertools.product((0, 1), repeat=L):
            space.append(''.join(map(str, tup)))
    idx = {w: i for i, w in enumerate(space)}
    NS = len(space)
    print(f"long space: {NS}", flush=True)

    # ban 10-words containing any short 8-word as subsequence (len 8 vs 10: delta 2)
    def is_subseq(s, w):
        it = iter(w)
        return all(c in it for c in s)
    banned = set()
    s8 = [w for w in short if len(w) == 8]
    for w in space:
        if len(w) != 10: continue
        for s in s8:
            if is_subseq(s, w):
                banned.add(w); break
    print(f"10-words banned by short block: {len(banned)}", flush=True)
    banned_mask = 0
    for w in banned: banned_mask |= 1 << idx[w]

    adj = [0] * NS
    def edge(a, b):
        adj[a] |= 1 << b; adj[b] |= 1 << a

    for L in (10, 11, 12):
        d = {}
        for i, w in enumerate(space):
            if len(w) != L: continue
            for j in range(L):
                ds = w[:j] + w[j+1:]
                d.setdefault(ds, set()).add(i)
        for grp in d.values():
            g = sorted(grp)
            for x in range(len(g)):
                mx = adj[g[x]]
                for y in range(x + 1, len(g)):
                    if not (mx >> g[y]) & 1:
                        edge(g[x], g[y])
    # delta 1: subsequence
    for L in (11, 12):
        for i, w in enumerate(space):
            if len(w) != L: continue
            seen = set()
            for j in range(L):
                ds = w[:j] + w[j+1:]
                if ds in seen: continue
                seen.add(ds)
                k = idx.get(ds)
                if k is not None: edge(i, k)
    # delta 2: subsequence (12 vs 10)
    for i, w in enumerate(space):
        if len(w) != 12: continue
        seen = set()
        for a in range(11):
            wa = w[:a] + w[a+1:]
            for b in range(a + 1, 12):
                ds = wa[:b-1] + wa[b:]
                if ds in seen: continue
                seen.add(ds)
                k = idx.get(ds)
                if k is not None: edge(i, k)
    print(f"graph built {time.time()-t0:.0f}s", flush=True)

    for i in range(NS):
        adj[i] &= ~(1 << i)

    # ban mask also forbids adjacency-wise: treat banned as unavailable
    FULL = ((1 << NS) - 1) & ~banned_mask
    rng = random.Random(seed)

    def bits(m):
        out = []
        while m:
            b = m & -m
            out.append(b.bit_length() - 1)
            m ^= b
        return out

    # seed solution
    Smask = 0
    for w in long_seed:
        Smask |= 1 << idx[w]
    # verify seed internal
    for i in bits(Smask):
        assert not (adj[i] & Smask), "seed conflict!"
    print(f"seed valid: {bin(Smask).count('1')} words", flush=True)

    def refill(Smask):
        forbidden = banned_mask
        for x in bits(Smask): forbidden |= adj[x]
        while True:
            avail = FULL & ~(forbidden | Smask)
            if avail == 0: return Smask
            pool = bits(avail)
            v = pool[rng.randrange(len(pool))]
            Smask |= 1 << v
            forbidden |= adj[v]

    best = bin(Smask).count('1')
    best_mask = Smask
    print(f"start = {best} (their long block = 438)", flush=True)

    it = 0
    while time.time() - t0 < budget:
        r = rng.choice([1, 1, 2, 2, 3, 4, 6, 10, 20, 40, 80])
        Slist = bits(Smask)
        for _ in range(min(r, len(Slist))):
            v = Slist[rng.randrange(len(Slist))]
            Smask ^= 1 << v
        Smask = refill(Smask)
        it += 1
        sz = bin(Smask).count('1')
        if sz > best:
            best = sz; best_mask = Smask
            print(f"  it {it}: new best = {best}  ({time.time()-t0:.0f}s)", flush=True)
            if best > len(long_seed):
                bl = bits(best_mask)
                ok = all(not (adj[bl[x]] >> bl[y]) & 1 for x in range(len(bl)) for y in range(x + 1, len(bl)))
                if ok:
                    new = short + sorted((space[i] for i in bl), key=len)
                    if len(new) == 481:
                        import json as J
                        J.dump(new, open('beats/D2-12-3-481.json', 'w'))
                        print(f"*** CANDIDATE 481 SAVED (long {best} + short {len(short)}) — full verify next", flush=True)
    print(f"done: best long block = {best} (seed 438), restarts={it}", flush=True)

main()
