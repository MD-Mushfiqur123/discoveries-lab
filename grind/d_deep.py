import json, sys, time, random, itertools

DD = 3

def lcs_ge(a, b, need):
    la, lb = len(a), len(b)
    if min(la, lb) < need: return False
    prev = [0] * (lb + 1)
    for i in range(1, la + 1):
        ai = a[i - 1]
        cur = [0] * (lb + 1); mx = 0
        for j in range(1, lb + 1):
            if ai == b[j - 1]:
                v = prev[j - 1] + 1
            else:
                v = cur[j - 1] if cur[j - 1] >= prev[j] else prev[j]
            cur[j] = v
            if v > mx: mx = v
        if mx + (la - i) < need: return False
        prev = cur
    return prev[lb] >= need

def conflict(a, b):
    la, lb = len(a), len(b)
    if abs(la - lb) >= DD: return False
    need = (la + lb - DD) // 2 + 1
    return lcs_ge(a, b, need)

def full_verify(strs):
    wc = [tuple(int(ch) for ch in s) for s in strs]
    byL = {}
    for i, w in enumerate(wc):
        byL.setdefault(len(w), []).append(i)
    for L, idxs in byL.items():
        for L2 in range(max(1, L - 2), min(13, L + 3)):
            if L2 not in byL: continue
            for i in idxs:
                for j in byL[L2]:
                    if j <= i: continue
                    if conflict(wc[i], wc[j]): return False
    return True

def main():
    t0 = time.time()
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    budget = float(sys.argv[2]) if len(sys.argv) > 2 else 420
    words = [''.join(map(str, w)) for w in json.load(open('/tmp/grind/witnesses/D2-12-3-480.json'))]
    N = len(words)
    masks = [int(m, 2) for m in json.load(open('/tmp/d2123_masks.json'))]
    sset = set(tuple(int(c) for c in s) for s in words)
    cands = []
    for L in range(1, 13):
        for tup in itertools.product((0, 1), repeat=L):
            if tup not in sset:
                cands.append(''.join(map(str, tup)))
    A = {}
    for i, m in enumerate(masks):
        if m: A.setdefault(m, []).append(i)
    kv = list(A.items())
    rng = random.Random(seed)
    ccache = {}

    def compat(i, j):
        k = (i, j) if i < j else (j, i)
        v = ccache.get(k)
        if v is None:
            v = not conflict(cands[i], cands[j])
            ccache[k] = v
        return v

    best_extra = 0
    it = 0
    while time.time() - t0 < budget:
        r = rng.randint(50, 250)
        R = rng.sample(range(N), r)
        rmask = 0
        for w in R: rmask |= 1 << w
        pool = []
        for m, grp in kv:
            if m & ~rmask == 0:
                pool.extend(grp)
        it += 1
        if len(pool) <= r: continue
        rng.shuffle(pool)
        # greedy fill on top of kept words
        added = 0
        sel = []
        for i in pool:
            if all(compat(i, p) for p in sel):
                sel.append(i); added += 1
                if added > r:
                    break
        gain = added - r
        if gain > best_extra:
            best_extra = gain
            print(f"  it {it}: r={r}, added={added}, gain={gain:+d} ({time.time()-t0:.0f}s)", flush=True)
        if gain > 0:
            new = [words[k] for k in range(N) if k not in set(R)] + [cands[i] for i in sel]
            print(f"  candidate: {len(new)} words, verifying...", flush=True)
            if len(new) > N and full_verify(new):
                json.dump(new, open('beats/D2-12-3-481.json', 'w'))
                print(f"*** BEAT: 480 -> {len(new)}, saved beats/D2-12-3-481.json", flush=True)
                return
            print("  verification failed (bug) or not better", flush=True)
        if it % 20000 == 0:
            print(f"  it {it}: best gain {best_extra:+d} ({time.time()-t0:.0f}s)", flush=True)
    print(f"deep ruin done: {it} rebuilds, best gain {best_extra:+d} — 480 survived depth up to remove-250", flush=True)

main()
