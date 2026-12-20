"""SISSA v2: floater-unjam SA with incremental delta-energy.

Energy is a sum of per-pair SAT penetration terms + per-square wall terms, so a
single-square move changes only the pairs that involve it.  We maintain a
neighbour pair list and a per-square pair index, and evaluate dE locally —
orders of magnitude faster than full recomputation.

    python sissa2.py --base submission_v3.csv --ns 26,27 --out cands_sissa2.json \
        --budget 120 --seed 7
"""

import argparse
import json
import math
import time

import numpy as np

CLEAR = 1e-11
PEN_CAP = 0.05
W = 1e6


def half_extents(t):
    c, s = np.cos(t), np.sin(t)
    return (np.abs(c) + np.abs(s)) / 2.0


def pair_pen(x1, y1, t1, x2, y2, t2):
    """Correct rectangle SAT penetration for arrays of pairs.

    pen = 0.5 + d(t1 - t2) - max over the 4 edge-normal axes of |projection|,
    with d(D) = (|cos D| + |sin D|) / 2 the half-extent of either square along
    the other's axes.  Self-terms (same square) are never passed here.
    """
    dx, dy = x2 - x1, y2 - y1
    D = t1 - t2
    d = (np.abs(np.cos(D)) + np.abs(np.sin(D))) / 2.0
    c1, s1 = np.cos(t1), np.sin(t1)
    c2, s2 = np.cos(t2), np.sin(t2)
    p1 = np.abs(c1 * dx + s1 * dy)
    p2 = np.abs(-s1 * dx + c1 * dy)
    p3 = np.abs(c2 * dx + s2 * dy)
    p4 = np.abs(-s2 * dx + c2 * dy)
    pmax = np.maximum(np.maximum(p1, p2), np.maximum(p3, p4))
    return 0.5 + d - pmax


def pair_energy(x, y, t, pi, pj):
    pen = np.minimum(np.maximum(pair_pen(x[pi], y[pi], t[pi], x[pj], y[pj], t[pj]), 0.0), PEN_CAP)
    return np.sum(pen ** 2) * W


def wall_energy(x, y, t, L):
    h = half_extents(t)
    ox = np.maximum(0.0, h - x) + np.maximum(0.0, x - (L - h))
    oy = np.maximum(0.0, h - y) + np.maximum(0.0, y - (L - h))
    return np.sum(ox ** 2 + oy ** 2) * W


def build_pairs(x, y, cutoff=2.6):
    n = len(x)
    i, j = np.triu_indices(n, 1)
    keep = (np.abs(x[i] - x[j]) < cutoff) & (np.abs(y[i] - y[j]) < cutoff)
    return i[keep], j[keep]


def valid(x, y, t):
    i, j = np.triu_indices(len(x), 1)
    pen = pair_pen(x[i], y[i], t[i], x[j], y[j], t[j])
    if pen.size and pen.max() >= 0.0:
        return False
    h = half_extents(t)
    return (x - h).min() >= 0.0 and (y - h).min() >= 0.0


def side_of(x, y, t):
    h = half_extents(t)
    return max((x + h).max() - (x - h).min(), (y + h).max() - (y - h).min())


def anneal(x, y, t, L, iters, rng, T0=2e-3, T1=1e-8, unjam_p=0.015):
    n = len(x)
    pi, pj = build_pairs(x, y)
    e_pair = pair_energy(x, y, t, pi, pj)
    e_wall = wall_energy(x, y, t, L)
    e = e_pair + e_wall

    # per-square pair incidence
    inc = [[] for _ in range(n)]
    for k in range(len(pi)):
        inc[pi[k]].append(k)
        inc[pj[k]].append(k)
    inc = [np.array(v, dtype=int) for v in inc]

    best_valid = None
    for it in range(iters):
        T = T0 * (T1 / T0) ** (it / iters)
        i = rng.integers(n)
        if rng.random() < unjam_p:
            nx = rng.uniform(0.5, max(L - 0.5, 0.51))
            ny = rng.uniform(0.5, max(L - 0.5, 0.51))
            nt = rng.uniform(0, math.pi / 2)
        else:
            s = 0.04 * (T / T0) ** 0.5 + 1e-4
            nx = x[i] + rng.normal(0, s)
            ny = y[i] + rng.normal(0, s)
            nt = (t[i] + rng.normal(0, 0.08 * (T / T0) ** 0.5)) % (math.pi / 2)
        ks = inc[i]
        c1, s1 = math.cos(nt), math.sin(nt)
        # old local energy
        if len(ks):
            pen_old = np.minimum(np.maximum(pair_pen(x[pi[ks]], y[pi[ks]], t[pi[ks]],
                                          x[pj[ks]], y[pj[ks]], t[pj[ks]]), 0.0), PEN_CAP)
            e_old = np.sum(pen_old ** 2) * W
        else:
            e_old = 0.0
        h = half_extents(t[i])
        e_old += W * ((max(0.0, h - x[i]) + max(0.0, x[i] - (L - h))) ** 2
                      + (max(0.0, h - y[i]) + max(0.0, y[i] - (L - h))) ** 2)
        # new local energy
        ox, oy, ot = x[i], y[i], t[i]
        x[i], y[i], t[i] = nx, ny, nt
        if len(ks):
            pen_new = np.minimum(np.maximum(pair_pen(x[pi[ks]], y[pi[ks]], t[pi[ks]],
                                          x[pj[ks]], y[pj[ks]], t[pj[ks]]), 0.0), PEN_CAP)
            e_new = np.sum(pen_new ** 2) * W
        else:
            e_new = 0.0
        h = half_extents(t[i])
        e_new += W * ((max(0.0, h - nx) + max(0.0, nx - (L - h))) ** 2
                      + (max(0.0, h - ny) + max(0.0, ny - (L - h))) ** 2)
        dE = e_new - e_old
        if dE <= 0 or rng.random() < math.exp(-dE / max(T, 1e-300)):
            e += dE
        else:
            x[i], y[i], t[i] = ox, oy, ot
        if (it & 1023) == 0 and e < 1e-9:
            L_now = side_of(x, y, t)
            i2, j2 = build_pairs(x, y, 3.0)
            pen = pair_pen(x[i2], y[i2], t[i2], x[j2], y[j2], t[j2])
            h = half_extents(t)
            if (not pen.size or pen.max() < 0.0) and (x - h).min() >= 0.0 \
               and (y - h).min() >= 0.0:
                best_valid = (x.copy(), y.copy(), t.copy())
                return best_valid, L_now
    return None, None


def run_puzzle(n, base_sq, budget, seed):
    rng = np.random.default_rng(seed * 100003 + n)
    x0 = np.array([s[0] for s in base_sq])
    y0 = np.array([s[1] for s in base_sq])
    t0 = np.array([s[2] for s in base_sq])
    L0 = side_of(x0, y0, t0)
    deadline = time.time() + budget
    best_L = L0
    best_state = None
    target = L0 - min(1e-3, L0 * 2e-4)
    fails = 0
    cx, cy = (x0.min() + x0.max()) / 2, (y0.min() + y0.max()) / 2
    while time.time() < deadline and fails < 4:
        scale = (target - 1e-4) / L0
        xs = cx + (x0 - cx) * scale
        ys = cy + (y0 - cy) * scale
        ts = t0.copy()
        iters = int(2.5e5) if n <= 150 else int(1.2e5)
        state, Ln = anneal(xs, ys, ts, target, iters, rng)
        if state is not None:
            best_state, best_L = state, min(best_L, Ln)
            x0, y0, t0 = state
            cx, cy = (x0.min() + x0.max()) / 2, (y0.min() + y0.max()) / 2
            fails = 0
            target = best_L - min(2e-3, best_L * 5e-4)
        else:
            fails += 1
            target += (L0 - target) * 0.35
    return best_L, best_state


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--ns", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--budget", type=float, default=120.0)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    import pandas as pd
    df = pd.read_csv(args.base)
    base = {}
    for n, g in df.groupby("n"):
        g = g.sort_values("square_id")
        base[int(n)] = list(zip(g.x.values, g.y.values, g.angle.values))

    try:
        results = json.load(open(args.out))
    except Exception:
        results = {}
    for n in [int(v) for v in args.ns.split(",")]:
        if n not in base:
            continue
        L0 = side_of(*[np.array(c) for c in zip(*base[n])])
        Lb, state = run_puzzle(n, base[n], args.budget, args.seed)
        print(f"n={n}: {L0:.9f} -> {Lb:.9f}  gain={L0 - Lb:.3e}", flush=True)
        if state is not None and Lb < L0 - 1e-12:
            x, y, t = state
            results[str(n)] = {"side": repr(float(Lb)),
                               "squares": [[repr(float(a)), repr(float(b)), repr(float(c))]
                                           for a, b, c in zip(x, y, t)]}
            json.dump(results, open(args.out, "w"))
    print(f"total improvements stored: {len(results)}")


if __name__ == "__main__":
    main()
