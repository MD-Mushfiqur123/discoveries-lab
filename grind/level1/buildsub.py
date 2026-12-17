import json, struct

def lcs(a, b):
    prev = [0] * (len(a) + 1)
    for ch in b:
        cur = [0]; best = 0
        for i, ca in enumerate(a, 1):
            v = prev[i - 1] + 1 if ca == ch else max(prev[i], best)
            cur.append(v); best = v
        prev = cur
    return prev[len(a)]

def build(name, wl, seed):
    n = len(wl); NW = (n + 63) // 64
    f = open(name + '.adj', 'wb')
    f.write(struct.pack('ii', n, 6))
    adj = [0] * n
    for i in range(n):
        wi = wl[i]
        for j in range(i + 1, n):
            if len(wi) + len(wl[j]) - 2 * lcs(wi, wl[j]) < 7:
                adj[i] |= 1 << j; adj[j] |= 1 << i
        for k in range(NW):
            f.write(struct.pack('Q', (adj[i] >> (64 * k)) & ((1 << 64) - 1)))
    f.close()
    open(name + '.adj.words', 'w').write('\n'.join(wl) + '\n')
    json.dump(seed, open('seed_' + name + '.json', 'w'))
    print(name, 'N=', n, 'edges=', sum(bin(x).count('1') for x in adj) // 2)

craft = json.load(open('D2-12-7-16.json'))
L11 = [w for w in craft if len(w) == 11]; L12 = [w for w in craft if len(w) == 12]
allw = [bin(i)[2:].zfill(L) for L in (11, 12) for i in range(2 ** L)]
build('subA', allw, L11 + L12)
build('subB', [w for w in allw if len(w) == 12], L12)
