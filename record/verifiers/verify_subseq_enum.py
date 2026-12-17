import sys
import json, itertools

words = json.load(open(sys.argv[1] if len(sys.argv)>1 else 'witness/D2-12-3-482.json'))
assert len(words) == 482, len(words)

def is_subseq(s, t):
    it = iter(t)
    return all(c in it for c in s)

bad = []
for a, b in itertools.combinations(words, 2):
    la, lb = len(a), len(b)
    if abs(la - lb) >= 3:
        continue
    short, long = (a, b) if la <= lb else (b, a)
    ls = len(short)
    conflict = False
    if ls == len(long):
        for i in range(ls):
            s = short[:i] + short[i+1:]
            if is_subseq(s, long):
                conflict = True; break
    else:
        if is_subseq(short, long):
            conflict = True
    if conflict:
        bad.append((a, b))
print(f"VERIFIER-2 (subsequence enumeration, no LCS DP): violations = {len(bad)}")
print("verdict:", "VALID" if not bad else f"INVALID {bad[:5]}")
