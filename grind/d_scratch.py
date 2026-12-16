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

CANDS = None

def one_greedy(seed):
    rng = random.Random(seed)
    order = list(range(len(CANDS)))
    rng.shuffle(order)
    code = []
    mem = []
    for ci in order:
        c = CANDS[ci]
        lc = len(c)
        ok = True
        for w in mem:
            if abs(len(w) - lc) < DD and lcs_ge(c, w, (lc + len(w) - DD) // 2 + 1):
                ok = False; break
        if ok:
            code.append(c); mem.append(c)
    return len(code), code

def main():
    global CANDS
    t0 = time.time()
    sset = set()
    for L in range(1, 13):
        for tup in itertools.product((0, 1), repeat=L):
            sset.add(''.join(map(str, tup)))
    CANDS = sorted(sset)
    print(f"full space: {len(CANDS)} words", flush=True)

    best, bestcode = 0, None
    runs = 0
    while time.time() - t0 < 420:
        n, code = one_greedy(runs + 1)
        runs += 1
        if n > best:
            best, bestcode = n, code
            print(f"  run {runs}: new best greedy = {n}", flush=True)
        if runs % 50 == 0:
            print(f"  {runs} runs, best={best}, {time.time()-t0:.0f}s", flush=True)
    print(f"greedy from scratch: {runs} runs, best = {best} (Craftly witness = 480)", flush=True)
    if bestcode and best > 480:
        # verify
        ok = all(not conflict(a, b) for a, b in itertools.combinations(bestcode, 2))
        print(f"verify: {'OK' if ok else 'FAIL'}", flush=True)
        if ok:
            json.dump(bestcode, open('beats/D2-12-3-scratch.json', 'w'))
            print("saved beats/D2-12-3-scratch.json", flush=True)

main()
