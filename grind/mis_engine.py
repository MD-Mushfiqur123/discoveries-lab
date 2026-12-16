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

    # same length: conflict iff deletion sets intersect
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

    # delta 1: shorter is a subsequence of longer (== deletion of longer)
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

    # delta 2: shorter is a subsequence of longer (2 deletions)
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
    print(f"graph: {N} nodes, build {time.time()-t0:.0f}s", flush=True)

    rng = random.Random(seed)
    order = list(range(N))
    rng.shuffle(order)

    inS = [False] * N
    S = []
    Smask = 0
    forbidden = 0
    for i in order:
        if not (adj[i] & Smask):
            S.append(i); Smask |= 1 << i; forbidden |= adj[i]; inS[i] = True

    best = len(S)
    best_mask = Smask
    print(f"start greedy: {best}", flush=True)

    it = 0
    force_p = 0.03
    while time.time() - t0 < budget:
        for _ in range(2000):
            it += 1
            v = rng.randrange(N)
            if (Smask >> v) & 1:
                if rng.random() < 0.5:
                    Smask ^= 1 << v; inS[v] = False
                    S.remove(v)
                    # recompute forbidden lazily: expensive -> maintain only on add; recompute here cheaply enough?
                    forbidden = 0
                    for x in S: forbidden |= adj[x]
            else:
                nb = adj[v] & Smask
                if nb == 0:
                    S.append(v); Smask |= 1 << v; forbidden |= adj[v]; inS[v] = True
                elif rng.random() < force_p:
                    # force add: remove all neighbours in S
                    newS = []
                    for x in S:
                        if (nb >> x) & 1:
                            inS[x] = False; Smask ^= 1 << x
                        else:
                            newS.append(x)
                    S = newS
                    S.append(v); Smask |= 1 << v; inS[v] = True
                    forbidden = 0
                    for x in S: forbidden |= adj[x]
            if len(S) > best:
                best = len(S); best_mask = Smask
                print(f"  it {it}: new best = {best}  ({time.time()-t0:.0f}s)", flush=True)
        force_p = 0.01 + 0.05 * rng.random()
    # verify best
    bl = [i for i in range(N) if (best_mask >> i) & 1]
    ok = True
    for x in range(len(bl)):
        ax = adj[bl[x]]
        for y in range(x + 1, len(bl)):
            if (ax >> bl[y]) & 1:
                ok = False; break
        if not ok: break
    print(f"ILS done: best = {best} (target > 480), verified={'OK' if ok else 'FAIL'}, its={it}", flush=True)
    if ok and best > 480:
        code = sorted((words[i] for i in bl), key=len)
        json.dump(code, open('beats/D2-12-3-ILS.json', 'w'))
        print(f"*** BEAT: {best} > 480, saved beats/D2-12-3-ILS.json", flush=True)

main()
