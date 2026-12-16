"""Exact maximum independent set via branch-and-bound.

Classic Tomita-style algorithm with greedy-coloring upper bounds,
bitmask state, and hard caps on explored nodes / wall time. Used as
the repair oracle inside Exact-LNS and as a standalone solver on
subgraphs (e.g. the 511-node short block of D2(12,3)).

The result carries a `proven` flag: True only when the search space
was exhausted without hitting a cap. Anything else is a bound, not a
proof, and must be reported as such.
"""

import time


def _bits(m):
    out = []
    while m:
        b = m & -m
        out.append(b.bit_length() - 1)
        m ^= b
    return out


def greedy_coloring_ub(avail, adj):
    """DEPRECATED for MIS pruning: a coloring partitions the graph into
    INDEPENDENT sets, and an independent set may take many vertices from
    one color class, so the color count is NOT an upper bound on the MIS.
    Kept only for reference and for complement-side uses. Use
    clique_cover_ub for MIS branch-and-bound."""
    remaining = avail
    colors = 0
    while remaining:
        colors += 1
        cand = remaining
        while cand:
            b = cand & -cand
            v = b.bit_length() - 1
            cand &= ~(b | adj[v])
            remaining &= ~b
    return colors


def clique_cover_ub(avail, adj):
    """Valid MIS upper bound: partition avail into cliques (greedy
    extraction). Any independent set contains at most one vertex per
    clique, so MIS <= number of cliques. This is the Tomita-style bound
    used on the complement side for maximum clique, applied directly."""
    remaining = avail
    cliques = 0
    while remaining:
        cliques += 1
        bv, bd = -1, -1
        for v in _bits(remaining):
            dd = bin(adj[v] & remaining).count("1")
            if dd > bd:
                bd = dd
                bv = v
        clique = 1 << bv
        cand = remaining & adj[bv]
        while cand:
            b = cand & -cand
            v = b.bit_length() - 1
            clique |= b
            cand &= adj[v] & remaining
        remaining &= ~clique
    return cliques


def exact_mis(adj, nodes_mask, incumbent=0, time_cap=60.0, node_cap=2_000_000):
    """Exact (or capped) MIS on the subgraph induced by nodes_mask.

    adj: list of int bitmasks, full graph over 0..len(adj)-1.
    nodes_mask: restrict the search to these vertices.
    incumbent: known independent-set size to beat (as a number; the
    returned solution excludes vertices outside nodes_mask).

    Returns dict(size, mask, proven, nodes_explored, elapsed).
    """
    t0 = time.time()
    stats = {"explored": 0}

    best = incumbent
    best_mask = 0
    aborted = {"flag": False}

    class _Cap(Exception):
        pass

    def bnb(cnt, chosen, avail):
        nonlocal best, best_mask
        if time.time() - t0 > time_cap or stats["explored"] > node_cap:
            aborted["flag"] = True
            raise _Cap()
        stats["explored"] += 1
        if not avail:
            if cnt > best:
                best = cnt
                best_mask = chosen
            return
        ub = cnt + clique_cover_ub(avail, adj)
        if ub <= best:
            return
        bv, bd = -1, -1
        for v in _bits(avail):
            dd = bin(adj[v] & avail).count("1")
            if dd > bd:
                bd = dd
                bv = v
        nb = 1 << bv
        bnb(cnt + 1, chosen | nb, avail & ~(nb | adj[bv]))
        if aborted["flag"]:
            raise _Cap()
        bnb(cnt, chosen, avail & ~nb)

    try:
        bnb(0, 0, nodes_mask)
        proven = not aborted["flag"]
    except _Cap:
        proven = False

    return {
        "size": best,
        "mask": best_mask,
        "proven": proven,
        "nodes_explored": stats["explored"],
        "elapsed": time.time() - t0,
    }


def independent_set_size(mask):
    return bin(mask).count("1")


def is_independent(mask, adj):
    for v in _bits(mask):
        if adj[v] & mask:
            return False
    return True


def greedy_mis(adj, ns, rng=None, run_weights=None):
    """Fast greedy maximal independent set; rng gives randomised tie
    handling, run_weights optionally biases toward low run-count words
    (the RLE insight that run count = deletion-ball cost)."""
    import random

    rng = rng or random.Random(0)
    S = 0
    forbidden = 0
    FULL = (1 << ns) - 1
    while True:
        avail = FULL & ~(forbidden | S)
        if not avail:
            return S
        pool = _bits(avail)
        if run_weights is not None:
            pool.sort(key=lambda v: run_weights[v] + rng.random() * 4 - 2)
        else:
            pool.sort(key=lambda v: bin(adj[v]).count("1") + rng.random() * 30 - 15)
        k = min(10, len(pool))
        v = pool[rng.randrange(k)]
        S |= 1 << v
        forbidden |= adj[v]
