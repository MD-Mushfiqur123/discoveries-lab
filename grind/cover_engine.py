import json, random, sys, time, itertools
from math import comb

def main():
    fn, budget = sys.argv[1], float(sys.argv[2])
    random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    d = json.load(open(fn))
    v, k, t = d['v'], d['k'], d['t']
    blocks = [set(b) for b in d['blocks']]
    n0 = len(blocks)
    idx = {}; idx_inv = []
    for i, c in enumerate(itertools.combinations(range(1, v + 1), t)):
        idx[c] = i; idx_inv.append(c)
    nt = len(idx); FULL = (1 << nt) - 1
    pts = list(range(1, v + 1))

    def bmask(s):
        m = 0
        for c in itertools.combinations(sorted(s), t):
            m |= 1 << idx[c]
        return m

    masks = [bmask(b) for b in blocks]
    assert (lambda c: c == FULL)(__import__('functools').reduce(int.__or__, masks)), "witness not a full cover!"
    t0 = time.time(); best = None
    M = 25
    while time.time() - t0 < budget and best is None:
        ri = random.randrange(len(blocks))
        cb = blocks[:ri] + blocks[ri + 1:]
        cm = masks[:ri] + masks[ri + 1:]
        cov = 0
        for m in cm: cov |= m
        unc = FULL ^ cov
        while unc:
            bits = [i for i in range(nt) if (unc >> i) & 1]
            s = set(idx_inv[random.choice(bits)])
            others = [p for p in pts if p not in s]
            bg, bmn, bs = -1, 0, None
            for _ in range(M):
                cand = s | set(random.sample(others, k - t))
                m2 = bmask(cand)
                g = bin(m2 & unc).count('1')
                if g > bg: bg, bmn, bs = g, m2, cand
            cb.append(bs); cm.append(bmn); cov |= bmn; unc = FULL ^ cov
        if len(cb) < n0:
            best = cb
    if best:
        # exact self-verify
        cov = 0
        for b in best: cov |= bmask(b)
        assert cov == FULL, "verify failed"
        json.dump({"v": v, "k": k, "t": t, "points": "1..v",
                   "blocks": [sorted(b) for b in best]}, open('beats/' + fn.split('/')[-1], 'w'))
        print(f"BEAT {fn.split('/')[-1]}: {n0} -> {len(best)}  (verified full cover)")
    else:
        print(f"no improvement {fn.split('/')[-1]} ({n0} blocks)")

main()
