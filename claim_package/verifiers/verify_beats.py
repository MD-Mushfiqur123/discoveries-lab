# Fully independent verifier: reads witness params from filename, checks all pairs.
import json, glob, os, re, itertools

def lcs(a, b):
    prev = [0]*(len(b)+1)
    for i in range(1, len(a)+1):
        cur = [0]*(len(b)+1)
        ai = a[i-1]
        for j in range(1, len(b)+1):
            cur[j] = prev[j-1]+1 if ai == b[j-1] else max(cur[j-1], prev[j])
        prev = cur
    return prev[len(b)]

ok = 0
for fn in sorted(glob.glob('beats/*')):
    name = os.path.basename(fn)
    if name.startswith('D'):
        q, n, d, size = map(int, re.match(r'D(\d)-(\d+)-(\d+)-(\d+)', name).groups())
        words = json.load(open(fn))
        assert len(words) == size + 1, f"{name}: wrong count"
        bad = 0
        for a, b in itertools.combinations(words, 2):
            if len(a)+len(b)-2*lcs(a,b) < d: bad += 1
        for w in words:
            assert len(w) <= n and all(c in '0123456789'[:q] for c in w)
        status = "VALID" if bad == 0 else f"INVALID ({bad} pairs)"
        print(f"{name}: {size}->{len(words)} words, q={q} n={n} d={d}: {status}")
        ok += bad == 0
print(f"\n{ok} beats independently verified")
