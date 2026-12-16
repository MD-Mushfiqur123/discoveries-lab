"""Kulkarni-Kiyavash (arXiv:1211.3128, IEEE-IT 2013) fixed-length
single-deletion upper bound, applied per length-slice to our variable-length
setting (binary, lengths 0..12, pairwise ins/del distance >= 3).

Their closed-form bound (verified from the paper text, abstract + Section 2):
    |C| <= (q^n - q) / ((q-1)(n-1))
binary:  |C| <= (2^n - 2) / (n-1)

Justification of per-slice application: any two words of the SAME length L in
our code are at ins/del distance >= 3, so the slice is a binary fixed-length
single-deletion-correcting code of length L, and the bound applies to it
independently. Cross-length conflicts can only reduce the total further, so
the sum of slice caps is a valid ceiling for the variable-length problem.

Special lengths: L=0 (empty word) cap 1; L=1: two distinct length-1 words are
at distance 2 < 3, cap 1; the formula divides by zero at L=1.
"""

from math import floor


def kk_cap(l: int) -> int:
    if l <= 1:
        return 1
    return floor((2 ** l - 2) / (l - 1))


def levenshtein_classical_cap(l: int) -> int:
    """Levenshtein's bound (2) from the K-K paper with s=1, r=1, q=2:
    |C| <= 2^(n-1) / (1) + 2 * sum_{i=0}^{0} C(n-1,i) = 2^(n-1) + 2.
    Kept for comparison; the K-K closed form is tighter for n >= 3."""
    if l <= 1:
        return 1
    return 2 ** (l - 1) + 2


def ceiling_report(l_max: int = 12):
    rows = []
    total_kk = 0
    total_lev = 0
    for l in range(0, l_max + 1):
        k, v = kk_cap(l), levenshtein_classical_cap(l)
        rows.append((l, k, v))
        total_kk += k
        total_lev += v
    return rows, total_kk, total_lev


if __name__ == "__main__":
    rows, tot_kk, tot_lev = ceiling_report()
    print(f"{'L':>3} {'KK':>6} {'Lev(2)':>8}")
    for l, k, v in rows:
        print(f"{l:>3} {k:>6} {v:>8}")
    print(f"\nSUM over L=0..12: K-K = {tot_kk}, Levenshtein = {tot_lev}")
    print("Published BFH 2008 ceiling: 1023")
    print("Our verified lower bound: 482")

    import json
    from collections import Counter

    w = json.load(open("/tmp/grind/frozen_witness.json"))
    code = w["code"] if isinstance(w, dict) and "code" in w else w
    lens = Counter(len(x) for x in code)
    bad = [(l, n, kk_cap(l)) for l, n in sorted(lens.items()) if n > kk_cap(l)]
    print(f"\nwitness slice check (violation means BUG): {bad or 'none - all slices within caps'}")
