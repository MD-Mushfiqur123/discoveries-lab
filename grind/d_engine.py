import json, sys, time, random, itertools, os

def main():
    fn, budget = sys.argv[1], float(sys.argv[2])
    name = os.path.basename(fn)
    parts = re.match(r'D(\d)-(\d+)-(\d+)-(\d+)', name).groups()
    q, n, dd, size = int(parts[0]), int(parts[1]), int(parts[2]), int(parts[3])
    words = json.load(open(fn))
    N = len(words)
    assert N == size, f"{name}: file has {N}, name says {size}"
    code = [tuple(w) for w in words]
    al = [str(x) for x in range(q)]

    def lcs_at_least(a, b, need):
        # return True if LCS(a,b) >= need, with early abandon
        if need <= 0: return True
        la, lb = len(a), len(b)
        if min(la, lb) < need: return False
        prev = [0] * (lb + 1)
        for i in range(1, la + 1):
            ai = a[i - 1]; cur = [0] * (lb + 1); mx = 0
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
        if abs(la - lb) >= dd: return False
        need = (la + lb - dd) // 2 + 1
        return lcs_at_least(a, b, need)

    # verify witness
    for i in range(N):
        for j in range(i + 1, N):
            assert not conflict(code[i], code[j]), f"witness invalid at {i},{j}"
    import re as _re
    # candidates: all strings length 1..n over alphabet
    cands = []
    for L in range(1, n + 1):
        for tup in itertools.product(al, repeat=L):
            cands.append(tup)
    S = len(cands)
    t0 = time.time()

    def scan(cod):
        inset = set(cod)
        idxs = list(range(S)); random.shuffle(idxs)
        for ci in idxs:
            c = cands[ci]
            if c in inset: continue
            ok = True
            for b in cod:
                if conflict(c, b):
                    ok = False; break
            if ok: return c
        return None

    beat = None
    c = scan(code)
    if c is not None:
        beat = code + [c]
    else:
        while time.time() - t0 < budget and beat is None:
            k = random.randrange(N)
            cod1 = code[:k] + code[k + 1:]
            c1 = scan(cod1)
            if c1 is None: continue
            cod1.append(c1)
            c2 = scan(cod1)
            if c2 is not None:
                beat = cod1 + [c2]
    if beat:
        # exact self-verify
        for i in range(len(beat)):
            for j in range(i + 1, len(beat)):
                assert not conflict(beat[i], beat[j])
        json.dump([''.join(x) for x in beat], open('beats/' + name, 'w'))
        print(f"BEAT {name}: {N} -> {len(beat)}  (verified: q={q}, ID-dist>={dd}, len<={n})")
    else:
        print(f"no improvement {name} ({N} words, {S} candidates)")

import re
main()
