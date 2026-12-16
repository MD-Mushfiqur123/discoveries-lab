import json, itertools

words = json.load(open('/tmp/grind/beats/D2-12-3-481.json'))
assert len(words) == 481, len(words)

def is_subseq(s, t):
    it = iter(t)
    return all(c in it for c in s)

bad = []
for a, b in itertools.combinations(words, 2):
    la, lb = len(a), len(b)
    if abs(la - lb) >= 3:
        continue
    short, long = (a, b) if la <= lb else (b, a)
    ls, ll = len(short), len(long)
    conflict = False
    if ls == ll:
        # distance 2 iff they share a common (ls-1)-subsequence:
        # enumerate all ls deletion-variants of `short` (exactly ls of them)
        for i in range(ls):
            s = short[:i] + short[i+1:]
            if is_subseq(s, long):
                conflict = True
                break
    else:
        # length diff 1 or 2: distance < 3 iff shorter is a subsequence of longer
        if is_subseq(short, long):
            conflict = True
    if conflict:
        bad.append((a, b))

print(f"V2 (subsequence enumeration, no LCS DP): violations = {len(bad)}")
print("V2 verdict:", "VALID" if not bad else f"INVALID {bad[:5]}")
