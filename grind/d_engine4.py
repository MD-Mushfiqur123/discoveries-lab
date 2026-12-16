import json, sys, time, itertools, random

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
    words = [''.join(map(str, w)) for w in json.load(open('/tmp/grind/witnesses/D2-12-3-480.json'))]
    N = len(words)
    masks = [int(m, 2) for m in json.load(open('/tmp/d2123_masks.json'))]
    cand_strs = None
    import itertools as it
    sset = set(tuple(int(c) for c in s) for s in words)
    cands = []
    for L in range(1, 13):
        for tup in it.product((0, 1), repeat=L):
            if tup not in sset:
                cands.append(''.join(map(str, tup)))
    assert len(cands) == len(masks)
    print(f"loaded: {N} words, {len(cands)} candidates, {time.time()-t0:.0f}s", flush=True)

    A = {}
    for i, m in enumerate(masks):
        A.setdefault(m, []).append(i)
    keys = [m for m in A if m != 0]
    keys.sort()
    kv = [(m, A[m]) for m in keys]

    def pool_for(rmask):
        out = []
        for m, grp in kv:
            if m & ~rmask == 0:
                out.extend(grp)
        return out

    ccache = {}
    def compat(i, j):
        k = (i, j) if i < j else (j, i)
        v = ccache.get(k)
        if v is None:
            v = not conflict(cands[i], cands[j])
            ccache[k] = v
        return v

    def save_beat(removed, adds):
        new = [words[k] for k in range(N) if k not in removed]
        new += [cands[i] for i in adds]
        if len(new) != N + 1: return False
        if not full_verify(new): return False
        json.dump(new, open('beats/D2-12-3-481.json', 'w'))
        print(f"*** BEAT CONFIRMED: 480 -> 481 (removed {len(removed)}, added {len(adds)}), saved beats/D2-12-3-481.json", flush=True)
        print(f"    removed word indices: {sorted(removed)}", flush=True)
        print(f"    added: {[cands[i] for i in adds]}", flush=True)
        return True

    # systematic: union-blocker popcount u = 3 (need 4 compatible) and u = 4 (need 5)
    small = [(m, g) for m, g in kv if bin(m).count('1') <= 4]
    print(f"candidate groups with <=4 blockers: {len(small)}, total cands: {sum(len(g) for _, g in small)}", flush=True)
    found = False
    for m, grp in small:
        u = bin(m).count('1')
        need_k = u + 1
        # union pool = all groups with mask subset of m
        pool = []
        for m2, g2 in small:
            if m2 & ~m == 0:
                pool.extend(g2)
        pool = sorted(set(pool), key=lambda i: bin(masks[i]).count('1'))
        if len(pool) < need_k: continue
        # greedy clique of size need_k with backtracking (small pools -> exhaustive-ish)
        def clique(pref, rest, k):
            if len(pref) == k: return pref
            for idx in range(len(rest)):
                nxt = rest[idx]
                if all(compat(nxt, p) for p in pref):
                    r = clique(pref + [nxt], rest[idx+1:], k)
                    if r: return r
            return None
        cl = clique([], pool, need_k)
        if cl:
            removed = set()
            for i in cl: removed |= masks[i]
            rl = [w for w in range(N) if (removed >> w) & 1]
            if save_beat(rl, cl):
                found = True
                break
        if time.time() - t0 > 240: break
    print(f"systematic u<=4 done, found={found}, {time.time()-t0:.0f}s", flush=True)
    if found: return

    # randomized: sample removal sets R of size r, greedy compatible adds
    random.seed(20260202)
    best = (0, None)
    samples = 0
    kv_pairs = [(m, g) for m, g in kv]
    R_SIZE_MAX = 6
    while time.time() - t0 < 400:
        r = random.randint(3, R_SIZE_MAX)
        R = random.sample(range(N), r)
        rmask = 0
        for w in R: rmask |= 1 << w
        pool = pool_for(rmask)
        samples += 1
        if len(pool) <= r: continue
        pool = sorted(set(pool), key=lambda i: bin(masks[i]).count('1'))
        # greedy compatible set
        sel = []
        for i in pool:
            if all(compat(i, p) for p in sel):
                sel.append(i)
                if len(sel) > r:
                    if save_beat(set(R), sel):
                        return
                    break
        if len(sel) > best[0]:
            best = (len(sel), tuple(sorted(R)))
    print(f"randomized done: {samples} removal-set samples, best addable={best[0]} (need >r), {time.time()-t0:.0f}s", flush=True)
    print(f"no beat found up to remove-{R_SIZE_MAX} within budget", flush=True)

main()
