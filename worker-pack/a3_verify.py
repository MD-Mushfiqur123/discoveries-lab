import json, sys, itertools

def verify(path, n, d, w):
    code = json.load(open(path))
    assert isinstance(code, list), "not a list"
    for x in code:
        assert isinstance(x, str) and len(x) == n, f"bad length: {x}"
        assert all(c in '012' for c in x), f"bad symbol: {x}"
        assert sum(1 for c in x if c != '0') == w, f"bad weight {sum(1 for c in x if c!='0')}: {x}"
    if len(set(code)) != len(code):
        return False, "duplicates"
    m = len(code)
    for i in range(m):
        a = code[i]
        for j in range(i + 1, m):
            b = code[j]
            dist = sum(1 for p in range(n) if a[p] != b[p])
            if dist < d:
                return False, f"violation {a} {b} dist={dist}"
    return True, m

if __name__ == "__main__":
    ok, info = verify(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
    print("VALID" if ok is True else ("INVALID: " + str(info)) if ok is False else "SIZE " + str(info) if ok == "dups" else info)
