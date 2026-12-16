import json, itertools, random, time

# Short-block attack (lengths 0-8) that produced the 481 beat.
# The long block (438 words, lengths 11-12) was kept from Craftly's witness;
# short and long blocks never conflict (length gap >= 3).
words480 = [''.join(map(str, w)) for w in json.load(open('/tmp/grind/witnesses/D2-12-3-480.json'))]
short = [w for w in words480 if len(w) <= 8]

space = ['']
for L in range(1, 9):
    for tup in itertools.product((0, 1), repeat=L):
        space.append(''.join(map(str, tup)))
idx = {w: i for i, w in enumerate(space)}
NS = len(space)

def lcs(a, b):
    prev = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            cur[j] = prev[j - 1] + 1 if a[i - 1] == b[j - 1] else max(cur[j - 1], prev[j])
        prev = cur
    return prev[len(b)]

def conflict(a, b):
    la, lb = len(a), len(b)
    if abs(la - lb) >= 3: return False
    return lcs(a, b) >= (la + lb - 3) // 2 + 1

adj = [0] * NS
for i in range(NS):
    for j in range(i + 1, NS):
        if conflict(space[i], space[j]):
            adj[i] |= 1 << j; adj[j] |= 1 << i

FULL = (1 << NS) - 1
rng = random.Random(7)

def bits(m):
    out = []
    while m:
        b = m & -m; out.append(b.bit_length() - 1); m ^= b
    return out

def refill(Smask):
    forbidden = 0
    for x in bits(Smask): forbidden |= adj[x]
    while True:
        avail = FULL & ~(forbidden | Smask)
        if avail == 0: return Smask
        pool = bits(avail)
        v = pool[rng.randrange(len(pool))]
        Smask |= 1 << v; forbidden |= adj[v]

Smask = 0
for w in short: Smask |= 1 << idx[w]
best = bin(Smask).count('1'); best_mask = Smask
print("seed:", best)
t0 = time.time(); it = 0
while time.time() - t0 < 240:
    r = rng.choice([1, 1, 2, 2, 3, 4, 6, 10])
    Slist = bits(Smask)
    for _ in range(min(r, len(Slist))):
        v = Slist[rng.randrange(len(Slist))]
        Smask ^= 1 << v
    Smask = refill(Smask); it += 1
    sz = bin(Smask).count('1')
    if sz > best:
        best = sz; best_mask = Smask
        print(f"  it {it}: new best short = {best} ({time.time() - t0:.0f}s)")
        if best > 42:
            bl = bits(best_mask)
            ok = all(not (adj[bl[x]] >> bl[y]) & 1 for x in range(len(bl)) for y in range(x + 1, len(bl)))
            assert ok
            new = sorted((space[i] for i in bl), key=len) + sorted((w for w in words480 if len(w) >= 11), key=len)
            json.dump(new, open('beats/D2-12-3-481.json', 'w'))
            print(f"*** {len(new)}-word witness saved")
            break
print(f"done: best short = {best} (seed 42), restarts = {it}")
