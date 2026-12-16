import json, sys, time, random, itertools

N_LEN = 12

def sigma_mod(w):
    return sum(i for i, ch in enumerate(w, 1) if ch == '1') % (len(w) + 1) if w else 0

def build():
    words = ['']
    for L in range(1, N_LEN + 1):
        for tup in itertools.product((0, 1), repeat=L):
            words.append(''.join(map(str, tup)))
    idx = {w: i for i, w in enumerate(words)}
    N = len(words)
    adj = [0] * N
    group = [None] * N

    def edge(a, b):
        adj[a] |= 1 << b; adj[b] |= 1 << a

    for L in range(1, N_LEN + 1):
        d = {}
        for i, w in enumerate(words):
            if len(w) != L: continue
            group[i] = (L, sigma_mod(w))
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
    group[0] = (0, 0)
    return words, adj, N, idx, group

def main():
    t0 = time.time()
    seed_no = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    budget = float(sys.argv[2]) if len(sys.argv) > 2 else 500
    words, adj, N, idx, group = build()
    FULL = (1 << N) - 1
    rng = random.Random(seed_no * 104729 + 7)
    print(f"graph {N} nodes, {len(set(group))} classes", flush=True)

    def bits(m):
        out = []
        while m:
            b = m & -m; out.append(b.bit_length() - 1); m ^= b
        return out

    seed_words = json.load(open('beats/D2-12-3-481.json'))
    Smask = 0
    for w in seed_words:
        Smask |= 1 << idx[w]
    best = bin(Smask).count('1')
    print(f"seed: {best}", flush=True)

    # class-group word lists
    groups = {}
    for i in range(N):
        groups.setdefault(group[i], []).append(i)
    glist = list(groups.keys())

    def class_refill(Smask, forbidden):
        # add words in class-coherent batches
        order = glist[:]
        rng.shuffle(order)
        changed = True
        while changed:
            changed = False
            for g in order:
                cand = [i for i in groups[g] if not ((adj[i] | (1 << i)) & Smask) and not ((adj[i]) & forbidden)]
                rng.shuffle(cand)
                for i in cand:
                    if not (adj[i] & Smask):
                        Smask |= 1 << i
                        changed = True
        return Smask

    def refill(Smask):
        forbidden = 0
        for x in bits(Smask): forbidden |= adj[x]
        avail = FULL & ~(forbidden | Smask)
        if avail == 0: return Smask
        return class_refill(Smask, forbidden)

    it = 0
    cur = best
    while time.time() - t0 < budget:
        mode = rng.random()
        Slist = bits(Smask)
        if mode < 0.4 and len(Slist) > 40:
            # structural: remove 1-3 whole classes
            present = set(group[i] for i in Slist)
            ks = min(len(present), rng.choice([1, 1, 2, 3]))
            for g in rng.sample(sorted(present), ks):
                for i in groups[g]:
                    if (Smask >> i) & 1:
                        Smask ^= 1 << i
        else:
            r = rng.choice([1, 1, 2, 2, 3, 4, 6, 10, 20, 40, 80])
            for _ in range(min(r, len(Slist))):
                v = Slist[rng.randrange(len(Slist))]
                Smask ^= 1 << v
        Smask = refill(Smask)
        it += 1
        sz = bin(Smask).count('1')
        if sz > cur:
            cur = sz
            print(f"  it {it}: NEW BEST = {sz} ({time.time()-t0:.0f}s)", flush=True)
            bl = bits(Smask)
            if all(not (adj[bl[x]] >> bl[y]) & 1 for x in range(len(bl)) for y in range(x + 1, len(bl))):
                code = sorted((words[i] for i in bl), key=len)
                json.dump(code, open(f'beats/D2-12-3-{sz}-vtmix{seed_no}.json', 'w'))
                print(f"  saved candidate beats/D2-12-3-{sz}-vtmix{seed_no}.json", flush=True)
    print(f"vt_mix round done: seed {seed_no}, best {cur} (start {best}), its {it}", flush=True)

main()
