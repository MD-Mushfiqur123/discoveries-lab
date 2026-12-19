import json, itertools, time, os, glob

os.chdir('/workspace/run/l1')
space = []
for sup in itertools.combinations(range(8), 5):
    for vals in itertools.product((1, 2), repeat=5):
        s = ['0'] * 8
        for p, v in zip(sup, vals): s[p] = str(v)
        space.append(''.join(s))
scset = set(space)

def dist(a, b): return sum(x != y for x, y in zip(a, b))

def verify(code):
    if len(code) != len(set(code)): return False
    if not all(w in scset for w in code): return False
    n = len(code)
    for i in range(n):
        for j in range(i + 1, n):
            if dist(code[i], code[j]) < 3: return False
    return True

while True:
    best = None
    for fn in glob.glob('best_lns*.json') + glob.glob('best_nova*.json'):
        try: code = json.load(open(fn))
        except Exception: continue
        if len(code) > 176 and verify(code):
            if best is None or len(code) > len(best[1]):
                best = (fn, code)
    if best:
        fn, code = best
        json.dump(sorted(code), open('A3835-%d-VERIFIED.json' % len(code), 'w'))
        with open('HUNT-WIN.txt', 'w') as f:
            f.write('VERIFIED %d words from %s at %s\n' % (len(code), fn, time.strftime('%F %T')))
        print('WIN', len(code), flush=True)
        break
    time.sleep(60)
