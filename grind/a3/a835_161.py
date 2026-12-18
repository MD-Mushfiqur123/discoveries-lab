import itertools, json

REPS = """12221000 21112000 21210100 12120100 22201100
20122100 22021200 12110001 21220001 22101001
11021001 11202001 22012001 20110101 22020101
11210002 22120002 12011002 20211002 21022002
10122002 11020102 20220102""".split()
assert len(REPS) == 23, len(REPS)

def shift7(w):
    return w[1:7] + w[0] + w[7]

code = set()
for r in REPS:
    w = r
    for _ in range(7):
        code.add(w)
        w = shift7(w)
code = sorted(code)
print("orbit closure size:", len(code))
assert len(code) == 161, len(code)

bad_w = [w for w in code if sum(c != '0' for c in w) != 5]
print("wrong-weight words:", len(bad_w))
assert not bad_w

mind = 99
worst = None
viol = 0
for a, b in itertools.combinations(code, 2):
    d = sum(x != y for x, y in zip(a, b))
    if d < mind:
        mind, worst = d, (a, b)
    if d < 3:
        viol += 1
print(f"min distance = {mind} (pair {worst}) violations(<3) = {viol}")
assert viol == 0 and mind >= 3

json.dump(code, open('seed_a835_161.json', 'w'))
print("saved seed_a835_161.json with", len(code), "words")
print("sample:", code[:3])
