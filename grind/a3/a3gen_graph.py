import itertools, struct, sys

def words_of(n, w):
    for pos in itertools.combinations(range(n), w):
        base = ['0'] * n
        for p in pos:
            base[p] = '1'
        for mask in range(1 << w):
            ws = base[:]
            bits = bin(mask)[2:].zfill(w)
            for k, p in enumerate(pos):
                if bits[k] == '1':
                    ws[p] = '2'
            yield ''.join(ws)

def main():
    n, d, w, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    words = list(words_of(n, w))
    N = len(words)
    W = (N + 63) // 64
    enc = []
    for s in words:
        a = 0
        b = 0
        for i, c in enumerate(s):
            if c == '1':
                a |= 1 << i
            elif c == '2':
                b |= 1 << i
        enc.append((a, b))
    with open(out, 'wb') as f:
        f.write(struct.pack('<II', N, W))
        row = [0] * W
        for i in range(N):
            ai, bi = enc[i]
            for k in range(W):
                row[k] = 0
            for j in range(N):
                if i == j:
                    continue
                aj, bj = enc[j]
                da = (ai ^ aj).bit_count()
                db = (bi ^ bj).bit_count()
                if da + db - ((ai ^ aj) & (bi ^ bj)).bit_count() < d:
                    row[j >> 6] |= 1 << (j & 63)
            f.write(struct.pack('<%dQ' % W, *row))
    with open(out + '.words', 'w') as f:
        f.write('\n'.join(words) + '\n')
    print(N, W)

if __name__ == '__main__':
    main()
