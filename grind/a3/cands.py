import json, itertools
from collections import Counter

code = json.load(open('seed_a835_176.json'))
cset = set(code)
N = 1792

space = []
for sup in itertools.combinations(range(8), 5):
    for vals in itertools.product((1, 2), repeat=5):
        s = ['0'] * 8
        for p, v in zip(sup, vals): s[p] = str(v)
        space.append(''.join(s))

def dist(a, b): return sum(x != y for x, y in zip(a, b))

cpos = {w: k for k, w in enumerate(code)}
clists = {}
for j, w in enumerate(space):
    if w in cset: continue
    cl = [cpos[c] for c in code if dist(w, c) < 3]
    clists[w] = cl

cnt = Counter(len(v) for v in clists.values())
print("conflict-count distribution for non-code words:", dict(sorted(cnt.items())))
small = [w for w, cl in clists.items() if 1 <= len(cl) <= 3]
print("candidates with 1<=|clist|<=3:", len(small))
# pairwise compat among small candidates for quick stats
json.dump({w: clists[w] for w in small}, open('small_cands.json', 'w'))
print("saved small_cands.json")
