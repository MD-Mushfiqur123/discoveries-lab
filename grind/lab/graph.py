"""Conflict-graph builders for combinatorial code spaces.

Two independent adjacency computations are provided and must agree:

1. LCS-based: deletion distance(a, b) = |a| + |b| - 2*LCS(a, b);
   the pair conflicts iff distance < d.
2. Ball-based (d = 2 only, as a cross-check for d = 2): a and b are
   within distance 2 iff one can reach the other by two deletions.

The d = 3 space used for the D2(12,3) record has 8,191 words (all
binary strings of length 0..12, including the empty word).
"""

from itertools import combinations


def all_binary_words(max_len):
    """All binary words of length 0..max_len inclusive, longest first.

    Longest-first ordering matches the layer decomposition used by the
    search engines; the empty word is part of the space.
    """
    words = []
    for n in range(max_len, -1, -1):
        for m in range(1 << n):
            words.append(format(m, "0%db" % n) if n else "")
    return words


def run_count(w):
    """Number of runs (maximal constant blocks) in a binary word."""
    if not w:
        return 0
    r = 1
    for i in range(1, len(w)):
        if w[i] != w[i - 1]:
            r += 1
    return r


def lcs_length(a, b):
    """Longest common subsequence length via rolling-row DP."""
    la, lb = len(a), len(b)
    if la == 0 or lb == 0:
        return 0
    prev = [0] * (lb + 1)
    for i in range(1, la + 1):
        ai = a[i - 1]
        cur = [0] * (lb + 1)
        for j in range(1, lb + 1):
            if ai == b[j - 1]:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = cur[j - 1] if cur[j - 1] >= prev[j] else prev[j]
        prev = cur
    return prev[lb]


def deletion_distance(a, b):
    """Insertion/deletion distance: deletions from a+b minus 2*LCS."""
    return len(a) + len(b) - 2 * lcs_length(a, b)


def build_d2_graph(n, d=3):
    """Conflict graph of the binary D(n, d) variable-length space.

    Returns (space, adj) where space is the word list (longest first)
    and adj[i] is a Python int bitmask of the neighbours of space[i].
    Two words are adjacent iff their deletion distance is < d, i.e. a
    valid code must contain no adjacent pair.
    """
    space = all_binary_words(n)
    ns = len(space)
    adj = [0] * ns
    for i in range(ns):
        a = space[i]
        la = len(a)
        row = 0
        for j in range(i + 1, ns):
            b = space[j]
            if la + len(b) - 2 * lcs_length(a, b) < d:
                bit = 1 << j
                row |= bit
                adj[j] |= 1 << i
        adj[i] |= row
    return space, adj


def _deletion_ball(w):
    """All words obtained by deleting one symbol from w."""
    return {w[:i] + w[i + 1:] for i in range(len(w))}


def build_d2_graph_ballcheck(n):
    """d = 2 adjacency via deletion balls; used only for cross-validation
    of the LCS builder on small n (balls give distance <= 2 exactly)."""
    space = all_binary_words(n)
    idx = {w: i for i, w in enumerate(space)}
    ns = len(space)
    adj = [0] * ns
    for i, w in enumerate(space):
        if not w:
            continue
        ball = _deletion_ball(w)
        for u in ball:
            j = idx.get(u)
            if j is not None and j != i:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
    return space, adj


def build_a3_graph(n, w, k):
    """Conflict graph for A3(n, w, k): ternary words of length n with
    weight exactly w (number of 2-symbols = w), Hamming distance < k.

    Metric note (verified against ground truth in session 2): the A3
    campaign metric is Hamming, not insertion/deletion.
    """
    import itertools as it

    space = []
    for pos in it.combinations(range(n), w):
        posset = set(pos)
        free = [i for i in range(n) if i not in posset]
        for m in range(1 << (n - w)):
            word = ["0"] * n
            for i, p in enumerate(free):
                word[p] = "1" if (m >> i) & 1 else "0"
            for p in pos:
                word[p] = "2"
            space.append("".join(word))
    ns = len(space)
    adj = [0] * ns
    for i in range(ns):
        a = space[i]
        for j in range(i + 1, ns):
            b = space[j]
            ham = sum(1 for x, y in zip(a, b) if x != y)
            if ham < k:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
    return space, adj


def hamming(a, b):
    return sum(1 for x, y in zip(a, b) if x != y)


def layer_sizes(space):
    """Word count per length; length 12 layer is index range helper."""
    out = {}
    for w in space:
        out[len(w)] = out.get(len(w), 0) + 1
    return dict(sorted(out.items()))


def validate_graph(n, d, sample_pairs=500, seed=0):
    """Cross-validate the LCS graph against direct distance calls and,
    for d == 2, against the deletion-ball construction.

    Returns a dict of counts; any mismatch raises AssertionError.
    """
    import random as _r

    space, adj = build_d2_graph(n, d)
    rng = _r.Random(seed)
    ns = len(space)
    checked = 0
    for _ in range(sample_pairs):
        i, j = rng.randrange(ns), rng.randrange(ns)
        if i == j:
            continue
        a, b = space[i], space[j]
        conflict = deletion_distance(a, b) < d
        has_edge = bool((adj[i] >> j) & 1)
        assert conflict == has_edge, (a, b, conflict, has_edge)
        checked += 1
    result = {"space": ns, "pairs_checked": checked}
    if d == 2:
        space2, adj2 = build_d2_graph_ballcheck(n)
        assert space2 == space
        assert adj2 == adj, "ball-based and LCS-based graphs disagree"
        result["ballcheck"] = "OK"
    return result
