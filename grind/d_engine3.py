import json, sys, time, itertools, os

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

WORDS = None

def conf_for(args):
    idx, c = args
    m = 0
    lc = len(c)
    for i, w in enumerate(WORDS):
        lw = len(w)
        if abs(lc - lw) >= DD: continue
        need = (lc + lw - DD) // 2 + 1
        if min(lc, lw) < need: continue
        if lcs_ge(c, w, need): m |= 1 << i
    return idx, m

def main():
    global WORDS
    t0 = time.time()
    words = [tuple(int(ch) for ch in s) for s in json.load(open('/tmp/grind/witnesses/D2-12-3-480.json'))]
    N = len(words)
    WORDS = words
    assert N == 480

    # 1) verify witness (bucketed)
    by_len = {}
    for i, w in enumerate(words):
        by_len.setdefault(len(w), []).append(i)
    bad = 0
    for L, idxs in by_len.items():
        for L2 in range(max(1, L - 2), min(13, L + 3)):
            if L2 not in by_len: continue
            for i in idxs:
                for j in by_len[L2]:
                    if j <= i: continue
                    if conflict(words[i], words[j]): bad += 1
    print(f"witness check: {bad} conflicting pairs (must be 0)", flush=True)
    if bad: return

    # 2) candidates: all binary strings len 1..12 not in set
    sset = set(words)
    cands = []
    for L in range(1, 13):
        for tup in itertools.product((0, 1), repeat=L):
            if tup not in sset:
                cands.append(tup)
    print(f"candidates: {len(cands)}", flush=True)

    # 3) conflict masks (parallel if possible)
    nproc = min(4, os.cpu_count() or 1)
    masks = [0] * len(cands)
    if nproc > 1:
        import multiprocessing as mp
        with mp.Pool(nproc) as pool:
            for idx, m in pool.imap_unordered(conf_for, enumerate(cands), chunksize=32):
                masks[idx] = m
                if (idx % 2000) == 0:
                    print(f"  mask {idx}/{len(cands)} {time.time()-t0:.0f}s", flush=True)
    else:
        for idx, c in enumerate(cands):
            masks[idx] = conf_for((idx, c))[1]
    print(f"masks done {time.time()-t0:.0f}s", flush=True)
    json.dump([bin(m) for m in masks], open('/tmp/d2123_masks.json', 'w'))

    bits = [1 << i for i in range(N)]
    full = (1 << N) - 1

    # 4) direct additions
    addable = [i for i, m in enumerate(masks) if m == 0]
    print(f"directly addable candidates: {len(addable)}", flush=True)
    if addable:
        c = cands[addable[0]]
        new = [''.join(map(str, w)) for w in words] + [''.join(map(str, c))]
        # full verify
        wc = [tuple(int(ch) for ch in s) for s in new]
        for i in range(len(wc)):
            for j in range(i + 1, len(wc)):
                assert not conflict(wc[i], wc[j])
        json.dump(new, open('beats/D2-12-3-481.json', 'w'))
        print(f"BEAT: 480 -> 481, verified, saved beats/D2-12-3-481.json", flush=True)
        return

    # 5) net+1: remove 1 word w, add 2 candidates both blocked only by w
    A = {}
    for i, m in enumerate(masks):
        A.setdefault(m, []).append(i)
    singles = [m for m in A if m != 0 and (m & (m - 1)) == 0]
    print(f"distinct single-blocker masks: {len(singles)}", flush=True)
    found = None
    checks = 0
    for m in singles:
        w = m.bit_length() - 1
        grp = A[m]
        if len(grp) < 2: continue
        for x, y in itertools.combinations(grp, 2):
            checks += 1
            if not conflict(cands[x], cands[y]):
                found = (w, x, y); break
        if found: break
    print(f"remove1-add2: {checks} pair checks", flush=True)
    if found:
        w, x, y = found
        new = [''.join(map(str, v)) for k, v in enumerate(words) if k != w]
        new += [''.join(map(str, cands[x])), ''.join(map(str, cands[y]))]
        wc = [tuple(int(ch) for ch in s) for s in new]
        ok = True
        byL = {}
        for i, wq in enumerate(wc):
            byL.setdefault(len(wq), []).append(i)
        for L, idxs in byL.items():
            for L2 in range(max(1, L - 2), min(13, L + 3)):
                if L2 not in byL: continue
                for i in idxs:
                    for j in byL[L2]:
                        if j <= i: continue
                        if conflict(wc[i], wc[j]): ok = False
        if ok and len(new) == 481:
            json.dump(new, open('beats/D2-12-3-481.json', 'w'))
            print(f"BEAT: 480 -> 481 (removed word #{w}, added 2), verified, saved", flush=True)
            return
        print(f"candidate beat failed verification ({len(new)} words, ok={ok})", flush=True)

    # 6) net+1: remove 2 words {w1,w2}, add 3 candidates blocked only by them
    pair_groups = {}
    for m, grp in A.items():
        if m == 0: continue
        if (m & (m - 1)) == 0:
            for w in (m.bit_length() - 1,):
                key = (w, -1)
                pair_groups.setdefault(key, []).extend(grp)
        else:
            w1 = (m & -m).bit_length() - 1
            m2 = m ^ (1 << w1)
            if (m2 & (m2 - 1)) == 0:
                w2 = m2.bit_length() - 1
                key = (min(w1, w2), max(w1, w2))
                pair_groups.setdefault(key, []).extend(grp)
    pair_keys = [k for k in pair_groups if k[1] != -1]
    print(f"pairs with any blocked-only-by-them candidates: {len(pair_keys)}", flush=True)
    lcs_budget = 30_000_000
    used = 0
    found3 = None
    examined = 0
    for w1 in range(N):
        if found3: break
        for w2 in range(w1 + 1, N):
            grp = pair_groups.get((w1, w2))
            if not grp or len(grp) < 3: continue
            examined += 1
            g = list(dict.fromkeys(grp))
            if len(g) < 3: continue
            for x, y, z in itertools.combinations(g, 3):
                if used > lcs_budget: break
                used += 3
                if (not conflict(cands[x], cands[y]) and
                        not conflict(cands[x], cands[z]) and
                        not conflict(cands[y], cands[z])):
                    found3 = (w1, w2, x, y, z); break
            if found3 or used > lcs_budget: break
    print(f"remove2-add3: examined {examined} word-pairs, {used} LCS checks", flush=True)
    if found3:
        w1, w2, x, y, z = found3
        new = [''.join(map(str, v)) for k, v in enumerate(words) if k not in (w1, w2)]
        new += [''.join(map(str, cands[i])) for i in (x, y, z)]
        wc = [tuple(int(ch) for ch in s) for s in new]
        ok = True
        byL = {}
        for i, wq in enumerate(wc):
            byL.setdefault(len(wq), []).append(i)
        for L, idxs in byL.items():
            for L2 in range(max(1, L - 2), min(13, L + 3)):
                if L2 not in byL: continue
                for i in idxs:
                    for j in byL[L2]:
                        if j <= i: continue
                        if conflict(wc[i], wc[j]): ok = False
        if ok and len(new) == 481:
            json.dump(new, open('beats/D2-12-3-481.json', 'w'))
            print(f"BEAT: 480 -> 481 (removed 2, added 3), verified, saved", flush=True)
            return
        print("candidate beat failed verification", flush=True)

    # 7) stats
    sizes = sorted((len(g) for m, g in A.items() if m != 0), reverse=True)
    print(f"no remove1-add2 / remove2-add3 improvement exists within budget")
    print(f"blocker-group sizes: max={sizes[0] if sizes else 0}, top10={sizes[:10]}")
    print(f"total blocker groups: {len(A)-1 if 0 in A else len(A)}, single-blocker groups: {len(singles)}")

main()
