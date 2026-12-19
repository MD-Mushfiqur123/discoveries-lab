import itertools, struct
from collections import Counter

# A3(8,3,5): ternary length 8, constant weight 5, min Hamming distance 3.
# Conflict iff Hamming <= 2. Space = C(8,5)*2^5 = 1792.
# Output: a3835.adj (d2graph binary format: uint32 N, uint32 W64, N*W64 uint64 LE)
#         a3835.adj.words (one word per line)
# Verified stats: N=1792, conflicts=40320, 45-regular, symmetric.

n, dmin, w = 8, 3, 5
words = []
for sup in itertools.combinations(range(n), w):
    for vals in itertools.product((1, 2), repeat=w):
        s = ['0'] * n
        for p, v in zip(sup, vals):
            s[p] = str(v)
        words.append(''.join(s))
N = len(words)
assert N == 1792, N

W = (N + 63) // 64
adj = [[0] * W for _ in range(N)]
confs = 0
deg = [0] * N
for i in range(N):
    a = words[i]
    ai = adj[i]
    for j in range(i + 1, N):
        b = words[j]
        dist = sum(x != y for x, y in zip(a, b))
        if dist < dmin:
            confs += 1
            deg[i] += 1; deg[j] += 1
            ai[j >> 6] |= 1 << (j & 63)
            adj[j][i >> 6] |= 1 << (i & 63)

import os
os.makedirs('/workspace/run/l1', exist_ok=True)
with open('/workspace/run/l1/a3835.adj', 'wb') as f:
    f.write(struct.pack('<II', N, W))
    for row in adj:
        f.write(struct.pack('<%dQ' % W, *row))
with open('/workspace/run/l1/a3835.adj.words', 'w') as f:
    f.write('\n'.join(words) + '\n')

bad = sum(((adj[i][j >> 6] >> (j & 63)) & 1) != ((adj[j][i >> 6] >> (i & 63)) & 1)
          for i in range(N) for j in range(N) if i != j)
assert bad == 0
assert all((adj[i][i >> 6] >> (i & 63)) & 1 == 0 for i in range(N))
assert confs == 40320 and min(deg) == max(deg) == 45
print(f"OK: N={N} conflicts={confs} regular-{min(deg)} symmetric, written to /workspace/run/l1/")
