import json, itertools

code = json.load(open('seed_a835_176.json'))
assert len(code) == 176
N = 1792

space = []
for sup in itertools.combinations(range(8), 5):
    for vals in itertools.product((1, 2), repeat=5):
        s = ['0'] * 8
        for p, v in zip(sup, vals): s[p] = str(v)
        space.append(''.join(s))
idx = {w: i for i, w in enumerate(space)}

def dist(a, b): return sum(x != y for x, y in zip(a, b))

cpos = {w: k for k, w in enumerate(code)}
# conf[j] = bitmask over 176 code positions: bit k set if space[j] conflicts with code[k]
conf = [0] * N
for j, w in enumerate(space):
    m = 0
    for k, c in enumerate(code):
        if dist(w, c) < 3:
            m |= 1 << k
    conf[j] = m

code_mask = 0
for w in code: code_mask |= 1 << cpos[w]

found = None
tested = 0
for a in range(176):
    for b in range(a + 1, 176):
        keep_mask = code_mask & ~(1 << a) & ~(1 << b)
        drop_words = {code[a], code[b]}
        frees = [j for j in range(N) if not (conf[j] & keep_mask)]
        free_words = [space[j] for j in frees if space[j] not in drop_words]
        hit = False
        for t in range(len(free_words)):
            w1 = free_words[t]
            for u in range(t + 1, len(free_words)):
                if dist(w1, free_words[u]) >= 3:
                    found = sorted(drop_words) + [w1, free_words[u]]
                    print("FOUND 177! drop", sorted(drop_words), "add", w1, free_words[u], flush=True)
                    hit = True
                    break
            if hit: break
        tested += 1
        if found: break
    if found: break

print("pairs tested:", tested, "of", 176 * 175 // 2, flush=True)
if not found:
    print("RESULT: NO 2-swap (drop2+add2) reaches 177 - Craftly's 176 is 2-swap-stable", flush=True)
else:
    json.dump(found, open('found_a835_177.json', 'w'))
    print("SAVED found_a835_177.json", flush=True)
