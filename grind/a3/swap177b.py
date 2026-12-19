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
conf = [0] * N
for j, w in enumerate(space):
    m = 0
    for k, c in enumerate(code):
        if dist(w, c) < 3:
            m |= 1 << k
    conf[j] = m

code_mask = 0
for w in code: code_mask |= 1 << cpos[w]

result = None  # (drops, adds)

# --- drop1 + add2 -> 177 ---
for a in range(176):
    keep_mask = code_mask & ~(1 << a)
    drop_word = code[a]
    frees = [space[j] for j in range(N) if not (conf[j] & keep_mask) and space[j] != drop_word]
    got = None
    for t in range(len(frees)):
        for u in range(t + 1, len(frees)):
            if dist(frees[t], frees[u]) >= 3:
                got = [frees[t], frees[u]]
                break
        if got: break
    if got:
        result = ([drop_word], got)
        print("FOUND 177 drop1+add2! drop", drop_word, "add", got, flush=True)
        break
if not result:
    print("RESULT: drop1+add2 fails (176 is 1-drop-2-add stable)", flush=True)

# --- drop2 + add3 -> 177 ---
if not result:
    tested = 0
    for a in range(176):
        for b in range(a + 1, 176):
            keep_mask = code_mask & ~(1 << a) & ~(1 << b)
            drop_words = {code[a], code[b]}
            frees = [space[j] for j in range(N) if not (conf[j] & keep_mask) and space[j] not in drop_words]
            got = None
            for t in range(len(frees)):
                w1 = frees[t]
                for u in range(t + 1, len(frees)):
                    w2 = frees[u]
                    if dist(w1, w2) < 3: continue
                    for v in range(u + 1, len(frees)):
                        w3 = frees[v]
                        if dist(w1, w3) >= 3 and dist(w2, w3) >= 3:
                            got = [w1, w2, w3]
                            break
                    if got: break
                if got: break
            tested += 1
            if got:
                result = (sorted(drop_words), got)
                print("FOUND 177 drop2+add3! drop", sorted(drop_words), "add", got, flush=True)
                break
        if result: break
    if not result:
        print("RESULT: drop2+add3 fails too; pairs tested:", tested, flush=True)

if result:
    drops, adds = result
    newcode = [w for w in code if w not in drops] + adds
    assert len(newcode) == 177 and len(set(newcode)) == 177
    json.dump(sorted(newcode), open('/workspace/run/l1/found_a835_177.json', 'w'))
    print("SAVED found_a835_177.json (177 words)", flush=True)
print("DONE", flush=True)
