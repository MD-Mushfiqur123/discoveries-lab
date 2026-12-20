import json, sys, itertools

def lcs(a, b):
    if len(a) > len(b):
        a, b = b, a
    prev = [0] * (len(a) + 1)
    for ch in b:
        cur = [0] * (len(a) + 1)
        for i, ca in enumerate(a, 1):
            cur[i] = prev[i - 1] + 1 if ca == ch else max(prev[i], cur[i - 1])
        prev = cur
    return prev[len(a)]

def main():
    wit, n, d = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    try:
        w = json.load(open(wit))
    except Exception as e:
        print('INVALID: unreadable json:', e)
        return
    if not isinstance(w, list):
        print('INVALID: not a list')
        return
    words = [('-' if x == '-' else x) for x in w]
    bad = [x for x in words if any(c not in '012' for c in x)]
    if bad:
        print('INVALID: non-binary word(s):', bad[:3])
        return
    if any(len(x) > n for x in words):
        print('INVALID: word longer than n')
        return
    uniq = len(set(words))
    if uniq != len(words):
        print('INVALID: duplicates present')
        return
    conf = 0
    for a, b in itertools.combinations(words, 2):
        if len(a) + len(b) - 2 * lcs(a, b) < d:
            conf += 1
            if conf <= 3:
                print('  conflict pair:', repr(a), repr(b))
    if conf:
        print('INVALID:', conf, 'conflict pair(s)')
        return
    print('VALID size=%d' % len(words))

if __name__ == '__main__':
    main()
