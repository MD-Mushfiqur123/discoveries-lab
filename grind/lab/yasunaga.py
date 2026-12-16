"""Yasunaga (arXiv:2107.01785v3) exact upper bounds, implemented from the paper.

Theorem 1 (singleton-type, from the paper):
    |C| <= q^(n + d/2 - 1) / I_q(n, d/2 - 1)          [d/2-1 = floor(d/2)-1]

Theorem 2 (Elias-type, from the paper):
    for any integer t >= 0 with t < n*d / (2n - d):
    |C| <= floor( ((n+t)*d / ((n+t)*d - 2n*t)) * q^(n+t) / I_q(n,t) )

where I_q(n,t) = |I_t(x)| = number of DISTINCT words of length n+t over an
alphabet of size q that contain x (|x|=n) as a subsequence. The paper states
this size is the same for every x; we do not trust that blindly -- we compute
it by exact enumeration for several x and take the MAX (safe direction: using
a larger I_q only makes the upper bound smaller, so if the constancy lemma
ever failed, our bound would still be valid... it would NOT: a larger I_q
gives a smaller cap which could be invalid. So we ASSERT equality across
sampled x instead, and raise if it fails).

Our setting: variable-length binary code correcting 2 deletions.
Any two codewords have disjoint radius-2 deletion balls, which forces
Levenshtein distance >= 5 (proof: dist(w1,w2) <= 4 with |w1|=|w2|=L gives
LCS >= L-2, so both words reduce to that LCS word by <=2 deletions each,
so their D_2 balls intersect). Hence every fixed-length slice of our code is
a binary length-L code with min Levenshtein distance >= 5, and the theorems
apply per slice with d = 5, q = 2.
"""

from itertools import product


def is_subsequence(x, y):
    it = iter(y)
    return all(c in it for c in x)


def insertion_ball_size(n, t, q=2, samples=8):
    """|I_t(x)| by exact enumeration, asserted constant over sampled x."""
    total_len = n + t
    if q ** total_len > 4_000_000:
        raise ValueError(f"too big: q^{total_len}")
    words = ["".join(p) for p in product("".join(chr(97 + i) for i in range(q)), repeat=n)]
    step = max(1, len(words) // samples)
    xs = words[::step][:samples]
    superseqs = [
        "".join(p)
        for p in product("".join(chr(97 + i) for i in range(q)), repeat=total_len)
    ]
    sizes = set()
    for x in xs:
        sizes.add(sum(1 for y in superseqs if is_subsequence(x, y)))
    if len(sizes) != 1:
        raise AssertionError(
            f"insertion ball size NOT constant for n={n} t={t}: {sorted(sizes)}"
        )
    return sizes.pop()


def theorem1_bound(n, d, q=2):
    t = d // 2 - 1
    if t < 0:
        return None
    i_ball = insertion_ball_size(n, t, q)
    return (q ** (n + t)) // i_ball


def theorem2_bound(n, d, q=2):
    if d >= 2 * n:
        return None, []
    best = None
    detail = []
    t = 0
    while True:
        if t * (2 * n - d) >= n * d:
            break
        i_ball = insertion_ball_size(n, t, q)
        num = (n + t) * d
        den = (n + t) * d - 2 * n * t
        if den <= 0:
            t += 1
            continue
        val = (num * (q ** (n + t))) // (den * i_ball)
        detail.append((t, val, i_ball))
        if best is None or val < best:
            best = val
        t += 1
    return best, detail


def per_length_caps(l_min=2, l_max=12, d=5, q=2):
    rows = []
    total_t1 = 0
    total_t2 = 0
    for n in range(l_min, l_max + 1):
        if d >= 2 * n:
            rows.append((n, None, None, 1, []))
            continue
        b1 = theorem1_bound(n, d, q)
        b2, detail = theorem2_bound(n, d, q)
        cap = min(x for x in (b1, b2) if x is not None)
        rows.append((n, b1, b2, cap, detail))
        total_t1 += b1 or 0
        total_t2 += b2 or 0
    return rows, total_t1, total_t2


if __name__ == "__main__":
    print("Yasunaga arXiv:2107.01785v3, q=2, d=5 (2-deletion-correcting slices)")
    print(f"{'L':>3} {'Thm1':>8} {'Thm2':>8} {'cap':>8}  Thm2 detail (t, val, I_q)")
    rows, t1, t2 = per_length_caps()
    for n, b1, b2, cap, detail in rows:
        det = " ".join(f"t={t}:{v}(I={ib})" for t, v, ib in detail)
        print(f"{n:>3} {str(b1):>8} {str(b2):>8} {cap:>8}  {det}")
    print(f"\nSUM Theorem1 over L=2..12: {t1}")
    print(f"SUM Theorem2 over L=2..12: {t2}")
    print(f"BEST total cap: {min(t1, t2)}")
    print("Existing published ceiling for D2(12,3): 1023")
    print("Our witness lower bound: 482")
