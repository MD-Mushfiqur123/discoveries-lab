import json, itertools, struct

code = json.load(open('seed_a835_176.json'))
cset = set(code)
space = []
for sup in itertools.combinations(range(8), 5):
    for vals in itertools.product((1, 2), repeat=5):
        s = ['0'] * 8
        for p, v in zip(sup, vals): s[p] = str(v)
        space.append(''.join(s))

def dist(a, b): return sum(x != y for x, y in zip(a, b))

small = json.load(open('small_cands.json'))
W = sorted(small.keys())
n = len(W)

with open('candmasks.bin', 'wb') as f:
    for w in W:
        m = [0, 0, 0]
        for k in small[w]: m[k // 64] |= 1 << (k % 64)
        f.write(struct.pack('<3Q', *m))

with open('candadj.bin', 'wb') as f:
    nw = (n + 63) // 64
    for i in range(n):
        row = [0] * nw
        for j in range(n):
            if i != j and dist(W[i], W[j]) >= 3:
                row[j // 64] |= 1 << (j % 64)
        f.write(struct.pack('<%dQ' % nw, *row))

json.dump(W, open('candwords.json', 'w'))
print("n_candidates", n)
