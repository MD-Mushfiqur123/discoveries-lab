import json, sys, time, random, itertools, os, re

def popcount(x): return bin(x).count('1')

def load_words(fn):
    if fn.endswith('.txt'):
        return [l.strip() for l in open(fn) if l.strip()]
    d = json.load(open(fn))
    return d if isinstance(d, list) else d.get('words', d)

def pack(w):
    a1 = a2 = 0
    for i, c in enumerate(w):
        if c == '1': a1 |= 1 << i
        elif c == '2': a2 |= 1 << i
    return a1, a2

def main():
    fn, budget = sys.argv[1], float(sys.argv[2])
    name = os.path.basename(fn)
    n, dd, w, size = map(int, re.match(r'A3-(\d+)-(\d+)-(\d+)-(\d+)', name).groups())
    words = load_words(fn)
    N = len(words)
    assert N == size, f"{name}: file has {N} words, name says {size}"
    code = [pack(x) for x in words]
    for m1, m2 in code:
        assert popcount(m1 | m2) == w
    for i in range(len(code)):
        a1, a2 = code[i]
        for j in range(i + 1, len(code)):
            b1, b2 = code[j]
            assert popcount((a1 ^ b1) | (a2 ^ b2)) >= dd
    cands = []
    for pos in itertools.combinations(range(n), w):
        for bits in range(1 << w):
            m1 = m2 = 0
            for j, p in enumerate(pos):
                if (bits >> j) & 1: m1 |= 1 << p
                else: m2 |= 1 << p
            cands.append((m1, m2))
    S = len(cands)
    t0 = time.time()

    def scan(cod):
        inset = set(cod)
        idxs = list(range(S)); random.shuffle(idxs)
        for ci in idxs:
            c = cands[ci]
            if c in inset: continue
            a1, a2 = c
            ok = True
            for b1, b2 in cod:
                if popcount((a1 ^ b1) | (a2 ^ b2)) < dd:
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
        out = [''.join('1' if (m1 >> i) & 1 else ('2' if (m2 >> i) & 1 else '0') for i in range(n)) for m1, m2 in beat]
        # exact self-verify
        packed = [pack(x) for x in out]
        for i in range(len(packed)):
            a1, a2 = packed[i]
            assert popcount(a1 | a2) == w
            for j in range(i + 1, len(packed)):
                b1, b2 = packed[j]
                assert popcount((a1 ^ b1) | (a2 ^ b2)) >= dd
        json.dump(out, open('beats/' + name, 'w'))
        print(f"BEAT {name}: {N} -> {len(out)}  (verified: weight {w}, min dist {dd})")
    else:
        print(f"no improvement {name} ({N} words, {S} candidates)")

main()
