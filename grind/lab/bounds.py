"""Computable upper bounds for deletion-correcting codes.

All functions return honest, checkable numbers. Nothing here is a
heuristic dressed up as a theorem; every bound states its assumptions.

The master feasibility identity used across the campaign:

    A d=3 deletion code has pairwise deletion distance >= 3, so the
    radius-1 deletion balls of its words are pairwise disjoint. Every
    word w contributes exactly len(w)+1 words to its ball, and all
    balls live inside the 2^(n+1)-1 words of length <= n. Hence

        sum_{w in C} (len(w) + 1) <= 2^(n+1) - 1.

For n = 12: 8191 total words. A 482-word code needs average ball
17.0; the current code's average is sum(len+1)/482 ~= 6218/482 ~= 12.9
(computed exactly by ball_mass below), leaving 1973 words of headroom
in the packing identity alone — the binding constraints are the
conflict edges, not the packing.
"""

from .graph import all_binary_words, lcs_length


def deletion_ball_size(w):
    return len(w) + 1


def total_space_size(n):
    return 2 ** (n + 1) - 1


def sphere_packing_bound(n, d=3):
    """Trivial packing cap: every ball has size >= min_len + 1; with
    min length 0 the cap is the whole space, so also report the cap
    assuming min word length 3 (shortest usable run structure)."""
    total = total_space_size(n)
    return {
        "total_words": total,
        "cap_min_len_0": total // 1,
        "cap_min_len_3": total // 4,
        "note": "packing alone is weak; conflicts bind",
    }


def ball_mass(words):
    """Exact packing mass of a code: sum(len+1). Must be <= 2^(n+1)-1."""
    return sum(len(w) + 1 for w in words)


def packing_report(words, n):
    mass = ball_mass(words)
    total = total_space_size(n)
    return {
        "mass": mass,
        "space": total,
        "headroom": total - mass,
        "avg_ball": mass / len(words) if words else 0.0,
        "max_possible_avg_ball": total / len(words) if words else 0.0,
    }


def vt_class_sizes(n):
    """Exact sizes of all Varshamov-Tenengolts classes for fixed length n.

    VT_a(n) = { w in {0,1}^n : sum_i i*w_i = a mod (n+1) }.
    Computed by direct enumeration (feasible for n <= 20).
    Returns list of sizes indexed by a = 0..n, plus the max.
    """
    sizes = [0] * (n + 1)
    for m in range(1 << n):
        sigma = 0
        for i in range(n):
            if (m >> (n - 1 - i)) & 1:
                sigma += i + 1
        sizes[sigma % (n + 1)] += 1
    return {"sizes": sizes, "max": max(sizes), "argmax": sizes.index(max(sizes))}


def levenshtein_asymptotic(n, d):
    """Levenshtein's asymptotic single-deletion bound for comparison:
    A(n, 2) <= 2^n / (n + 1) * (1 + o(1)) — reported as a reference
    number, not a valid bound for small n."""
    return (2 ** n) / (n + 1)


def cross_layer_feasibility(n, d=3):
    """Enumerate which (len_a, len_b) layer pairs contain conflicting
    pairs at all, and the minimum cross distance seen. Useful for
    deciding which layer-exchange moves are structurally possible."""
    space = all_binary_words(n)
    by_len = {}
    for w in space:
        by_len.setdefault(len(w), []).append(w)
    report = {}
    for la in sorted(by_len):
        for lb in sorted(by_len):
            if lb < la:
                continue
            mind = 10 ** 9
            sample_a = by_len[la][:400]
            sample_b = by_len[lb][:400]
            for a in sample_a:
                for b in sample_b:
                    dist = len(a) + len(b) - 2 * lcs_length(a, b)
                    if dist < mind:
                        mind = dist
                        if mind == 0:
                            break
                if mind == 0:
                    break
            report["%d-%d" % (la, lb)] = mind
    return report


def is_500_alive(words, n=12):
    """Honest gap analysis between the current record and 500."""
    rep = packing_report(words, n)
    return {
        "current": len(words),
        "gap_to_500": 500 - len(words),
        "packing_headroom": rep["headroom"],
        "verdict": (
            "packing allows more; the open question is the conflict structure"
            if rep["headroom"] > 500 - len(words)
            else "packing alone cannot forbid 500"
        ),
    }
