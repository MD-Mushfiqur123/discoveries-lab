import json, itertools

code = json.load(open('seed_a835_176.json'))
cset = set(code)
small = json.load(open('small_cands.json'))

def dist(a, b): return sum(x != y for x, y in zip(a, b))

items = [(w, set(cl)) for w, cl in small.items()]
active = sorted(set(p for _, cl in items for p in cl))
print("active positions:", len(active), flush=True)

# sort candidates by clist so pools are found fast
items.sort(key=lambda t: (len(t[1]), t[0]))

result = None
tested = 0
for U in itertools.combinations(active, 3):
    Us = set(U)
    pool = [w for w, cl in items if cl <= Us]
    if len(pool) < 4: continue
    # need 4 mutually compatible words (dist>=3 pairwise) -> drop U, add 4 => 177
    got = None
    for combo in itertools.combinations(pool, 4):
        ok = all(dist(combo[i], combo[j]) >= 3 for i in range(4) for j in range(i + 1, 4))
        if ok:
            got = combo
            break
    tested += 1
    if got:
        result = (list(U), list(got))
        print("FOUND 177 drop3+add4! drop_pos", list(U), "drop_words", [code[p] for p in U], "add", list(got), flush=True)
        break
    # bonus: 5 mutually compatible -> 178
    got5 = None
    for combo5 in itertools.combinations(pool, 5):
        ok = all(dist(combo5[i], combo5[j]) >= 3 for i in range(5) for j in range(i + 1, 5))
        if ok:
            got5 = combo5
            break
    if got5:
        print("BONUS 178 possible! drop", [code[p] for p in U], "add", list(got5), flush=True)

print("triples with pool>=4 tested:", tested, flush=True)
if not result:
    print("RESULT: drop3+add4 fails - 176 stable at 3-drop level", flush=True)
else:
    upos, adds = result
    newcode = [w for k, w in enumerate(code) if k not in set(upos)] + adds
    assert len(newcode) == 177 and len(set(newcode)) == 177
    json.dump(sorted(newcode), open('/workspace/run/l1/found_a835_177.json', 'w'))
    print("SAVED found_a835_177.json (177 words)", flush=True)
print("DONE", flush=True)
