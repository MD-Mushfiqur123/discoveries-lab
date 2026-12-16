"""Covering-design toolkit for the C-claim attacks.

A covering design C(v, k, t) is a family of k-subsets (blocks) of a
v-set such that every t-subset is contained in some block. The claims
in the campaign are "fewest blocks" records; attacks ask whether a
record can be beaten by one fewer block.

Components:
- Schoenheim lower bound (general t) — any claim below it is
  impossible; claims at/above it need search.
- Greedy construction (for generating comparable designs).
- Leave analysis: the set of uncovered t-subsets; a design with the
  same block count but different leave may allow a swap-in.
- Star-completion feasibility: the degree argument that killed the
  C(98,8,2) 183-block attempt (hub degree forces co-slot demand
  exceeding v).

All numbers are exact combinatorics — no heuristics presented as
bounds.
"""

import math
from itertools import combinations


def schoenheim(v, k, t):
    """Lower bound C(v,k,t) >= ceil(v/k * ceil((v-1)/(k-1) * ...)),
    nested from the innermost ceiling outward."""
    b = 1
    for i in range(t - 1, -1, -1):
        b = math.ceil((v - i) / (k - i) * b)
    return int(b)


def uncovered_pairs(blocks, v):
    """The leave: all pairs {a,b} not contained in any block."""
    covered = set()
    for blk in blocks:
        for p in combinations(sorted(blk), 2):
            covered.add(p)
    leave = [
        p for p in combinations(range(v), 2) if p not in covered
    ]
    return leave


def pair_degrees(blocks, v):
    """Point-pair incidence: for each point, the list of partners it is
    NOT paired with (its slice of the leave)."""
    partners = [set() for _ in range(v)]
    for blk in blocks:
        for a, b in combinations(sorted(blk), 2):
            partners[a].add(b)
            partners[b].add(a)
    return [sorted(set(range(v)) - {x} - partners[x]) for x in range(v)]


def greedy_covering(v, k, t=2, seed=0, rng=None):
    """Greedy covering: repeatedly add the k-subset covering the most
    currently-uncovered t-subsets (random tie-break)."""
    import random

    rng = rng or random.Random(seed)
    all_t = list(combinations(range(v), t))
    uncovered = set(all_t)
    blocks = []
    while uncovered:
        best = None
        best_cov = -1
        for _ in range(60):
            # sample candidate blocks seeded from uncovered sets
            tset = rng.choice(tuple(uncovered))
            blk = frozenset(
                rng.sample(range(v), k)
            ) if rng.random() < 0.3 else _grow_block(v, k, tset, rng)
            cov = sum(1 for c in combinations(sorted(blk), t) if c in uncovered)
            if cov > best_cov:
                best_cov = cov
                best = blk
        blocks.append(tuple(sorted(best)))
        for c in combinations(sorted(best), t):
            uncovered.discard(c)
    return blocks


def _grow_block(v, k, tset, rng):
    blk = set(tset)
    while len(blk) < k:
        options = [x for x in range(v) if x not in blk]
        blk.add(rng.choice(options))
    return frozenset(blk)


def star_completion_feasible(blocks, v, k, hub):
    """The F6e degree argument, generalized.

    Given a partial design and a chosen hub point, completing to one
    MORE block than the current count requires every uncovered pair
    through the hub to be covered by new/changed blocks. Each new
    block containing the hub covers at most k-1 of the hub's uncovered
    partners, and each such block consumes k-1 co-slots. If the hub's
    uncovered-partner count demands more co-slot blocks than pairs
    available outside, completion is impossible — return the verdict
    with the arithmetic shown.
    """
    pairs = uncovered_pairs(blocks, v)
    hub_uncovered = [b for (a, b) in pairs if a == hub or b == hub]
    need = len(hub_uncovered)
    # blocks through the hub needed: ceil(need / (k-1))
    blocks_needed = math.ceil(need / (k - 1)) if need else 0
    others = [x for x in range(v) if x != hub]
    # each new hub block needs k-1 co-members from others; the total
    # distinct co-slots available is v-1, but reuse is allowed — the
    # binding constraint is pairs among others that also need coverage.
    other_leave = [p for p in pairs if hub not in p]
    return {
        "hub": hub,
        "hub_uncovered": need,
        "hub_blocks_needed": blocks_needed,
        "other_leave_pairs": len(other_leave),
        "verdict": (
            "feasible-by-this-argument"
            if blocks_needed * (k - 1) <= v - 1
            else "infeasible-by-this-argument"
        ),
        "note": "co-slot capacity v-1 = %d vs demand %d" % (
            v - 1, blocks_needed * (k - 1)
        ),
    }


def block_count_report(blocks, v, k, t=2):
    leave = uncovered_pairs(blocks, v)
    return {
        "blocks": len(blocks),
        "schoenheim_lb": schoenheim(v, k, t),
        "leave_size": len(leave),
        "total_pairs": v * (v - 1) // 2,
        "covered_pairs": v * (v - 1) // 2 - len(leave),
    }
