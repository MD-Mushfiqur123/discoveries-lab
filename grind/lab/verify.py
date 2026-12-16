"""Two-method witness verification for deletion-code claims.

Method 1: LCS DP over every unordered pair (rolling-row DP).
Method 2: independent subsequence enumeration via longest-common-
          subsequence-free membership checks with a different code
          path (recursive meet-in-middle LCS).

A claim of size N with minimum deletion distance d is VALID only if
both methods report zero violations. Never claim without this.
"""

import json
import sys

from .graph import lcs_length, deletion_distance


def _lcs_mitm(a, b):
    """Second, independent LCS implementation (divide and conquer with
    memo on suffix pairs). Slower than DP; exists so that two totally
    separate code paths must agree before any claim is made."""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def rec(i, j):
        if i == len(a) or j == len(b):
            return 0
        if a[i] == b[j]:
            return 1 + rec(i + 1, j + 1)
        x = rec(i + 1, j)
        y = rec(i, j + 1)
        return x if x >= y else y

    return rec(0, 0)


def load_witness(path):
    with open(path) as fh:
        data = json.load(fh)
    if isinstance(data, dict):
        for key in ("words", "code", "codewords"):
            if key in data:
                return data[key]
        raise ValueError("witness JSON has no words/code/codewords key")
    return data


def verify_d2_witness(words, max_len=12, d=3, pair_cap=None):
    """Method 1: exhaustive LCS DP over all pairs.

    Returns dict with size, min distance, violations list (capped).
    """
    words = list(words)
    n = len(words)
    assert len(set(words)) == n, "duplicate words in witness"
    for w in words:
        assert set(w) <= {"0", "1"}, "non-binary word: %r" % w
        assert len(w) <= max_len, "word longer than %d: %r" % (max_len, w)
    bad = []
    mind = 10 ** 9
    total = 0
    for i in range(n):
        a = words[i]
        for j in range(i + 1, n):
            b = words[j]
            dist = deletion_distance(a, b)
            total += 1
            if dist < mind:
                mind = dist
            if dist < d:
                bad.append((a, b, dist))
                if pair_cap and len(bad) >= pair_cap:
                    return {
                        "size": n,
                        "pairs": total,
                        "min_dist": mind,
                        "violations": bad,
                        "verdict": "INVALID",
                    }
    return {
        "size": n,
        "pairs": total,
        "min_dist": mind,
        "violations": bad,
        "verdict": "VALID" if not bad else "INVALID",
    }


def verify_two_method(words, max_len=12, d=3, sample=None):
    """Run both independent methods.

    Method 2 (MitM recursion) is exponential; on full witnesses it is
    run on a random sample of pairs unless sample is None and the word
    set is small enough. Returns combined verdict.
    """
    import random

    words = list(words)
    n = len(words)
    r1 = verify_d2_witness(words, max_len, d)

    rng = random.Random(2024)
    pairs = []
    if sample is None:
        idx = range(n)
        for i in idx:
            for j in range(i + 1, n):
                pairs.append((i, j))
        if len(pairs) > 20000:
            pairs = rng.sample(pairs, 20000)
    else:
        all_pairs = [
            (i, j) for i in range(n) for j in range(i + 1, n)
        ]
        pairs = rng.sample(all_pairs, min(sample, len(all_pairs)))

    bad2 = []
    mind2 = 10 ** 9
    for i, j in pairs:
        a, b = words[i], words[j]
        # cross-check both LCS implementations against each other first
        l1 = lcs_length(a, b)
        l2 = _lcs_mitm(a, b)
        assert l1 == l2, "LCS implementations disagree on %r %r" % (a, b)
        dist = len(a) + len(b) - 2 * l1
        if dist < mind2:
            mind2 = dist
        if dist < d:
            bad2.append((a, b, dist))

    ok = r1["verdict"] == "VALID" and not bad2
    return {
        "method1": r1,
        "method2_pairs": len(pairs),
        "method2_min_dist": mind2 if pairs else None,
        "method2_violations": bad2,
        "lcs_impl_agreement": True,
        "verdict": "VALID" if ok else "INVALID",
    }


def main(argv):
    if len(argv) < 2:
        print("usage: python -m grind.lab.verify <witness.json> [max_len] [d]")
        return 2
    path = argv[1]
    max_len = int(argv[2]) if len(argv) > 2 else 12
    d = int(argv[3]) if len(argv) > 3 else 3
    words = load_witness(path)
    res = verify_two_method(words, max_len, d)
    print(json.dumps(res, indent=2, default=str))
    return 0 if res["verdict"] == "VALID" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
