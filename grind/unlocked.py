import json, sys, time, random, itertools, os, re

def lcs_at_least(a, b, need):
    if need <= 0: return True
    la, lb = len(a), len(b)
    if min(la, lb) < need: return False
    prev = [0] * (lb + 1)
    for i in range(1, la + 1):
        ai = a[i - 1]; cur = [0] * (lb + 1); mx = 0
        for j in range(1, lb + 1):
            v = prev[j - 1] + 1 if ai == b[j - 1] else (cur[j - 1] if cur[j - 1] >= prev[j] else prev[j])
            cur[j] = v
            if v > mx: mx = v
        if mx + (la - i) < need: return False
        prev = cur
    return prev[lb] >= need

def main():
    fn, budget = sys.argv[1], float(sys.argv[2])
    name = os.path.basename(fn)
    random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    ternary = name.startswith('A3')
    if ternary:
        n, dd, w, size = map(int, re.match(r'A3-(\d+)-(\d+)-(\d+)-(\d+)', name).groups())
        if fn.endswith('.txt'):
            words = [l.strip() for l in open(fn) if l.strip()]
        else:
            d = json.load(open(fn))
            words = d if isinstance(d, list) else d.get('words', d)
        cands = []
        for pos in itertools.combinations(range(n), w):
            for bits in range(1 << w):
                s = ['0'] * n
                for j, p in enumerate(pos):
                    s[p] = '1' if (bits >> j) & 1 else '2'
                cands.append(''.join(s))
        def conflict(a, b):
            return sum(x != y for x, y in zip(a, b)) < dd
    else:
        q, n, dd, size = map(int, re.match(r'D(\d)-(\d+)-(\d+)-(\d+)', name).groups())
        words = json.load(open(fn))
        cands = [''.join(t) for L in range(1, n + 1) for t in itertools.product('0123456789'[:q], repeat=L)]
        def conflict(a, b):
            la, lb = len(a), len(b)
            if abs(la - lb) >= dd: return False
            return lcs_at_least(a, b, (la + lb - dd) // 2 + 1)
    N = len(words)
    assert N == size
    cset = set(words)
    t0 = time.time()
    def compatible_with_all(c, cod):
        for b in cod:
            if conflict(c, b): return False
        return True
    # iterate removed words; collect FULL unlocked set each time
    order = list(range(N)); random.shuffle(order)
    tried = 0
    for wi in order:
        if time.time() - t0 > budget: break
        tried += 1
        rest = words[:wi] + words[wi + 1:]
        unlocked = []
        for c in cands:
            if c in cset: continue
            if compatible_with_all(c, rest):
                unlocked.append(c)
                if len(unlocked) > 500: break
        if len(unlocked) < 2: continue
        random.shuffle(unlocked)
        cap = unlocked[:400]
        for i in range(len(cap)):
            u1 = cap[i]
            for j in range(i + 1, len(cap)):
                u2 = cap[j]
                if not conflict(u1, u2):
                    newcode = rest + [u1, u2]
                    for a_i in range(len(newcode)):
                        for b_i in range(a_i + 1, len(newcode)):
                            assert not conflict(newcode[a_i], newcode[b_i])
                    json.dump(newcode, open('beats/' + name, 'w'))
                    print(f"BEAT {name}: {N} -> {len(newcode)} (removed #{wi}, added '{u1}','{u2}') VERIFIED")
                    return
        if tried % 10 == 0:
            print(f"  {name}: {tried} removals, last |unlocked|={len(unlocked)}, {time.time()-t0:.0f}s", flush=True)
    print(f"no beat {name}: {tried} removals tried")

main()
