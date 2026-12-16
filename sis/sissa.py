"""SISSA: Remove-floater simulated annealing compaction for square packing.

The "481 recipe" applied to packing: public best packings are rigid/jammed local
optima.  We compress the box by delta, teleport a random square ("floater") to
unjam the configuration, then SA all (x, y, theta) with SAT-penetration +
wall-violation energy until a valid packing fits in the smaller box.

    python sissa.py --base submission_v3.csv --ns 26,27,28 --out cands_sissa.json \
        --budget 60 --seed 7
"""

import argparse
import json
import math
import time

import numpy as np

CLEAR = 1e-11


def half_extents(theta):
    """Half-extent of a unit square along x and y axes, vectorised."""
    c, s = np.cos(theta), np.sin(theta)
    return (np.abs(c) + np.abs(s)) / 2.0


def sat_pen(x1, y1, t1, x2, y2, t2):
    """Penetration depth (min axis overlap) between two rotated unit squares.

    Returns array >= 0; 0 means separated (touching allowed).
    """
    axes = []
    for t in (t1, t2):
        c, s = np.cos(t), np.sin(t)
        axes.append((c, s))
        axes.append((-s, c))
    dx, dy = x2 - x1, y2 - y1
    pen = np.full(np.broadcast(x1, x2).shape, np.inf)
    for ax, ay in axes:
        r1 = (np.abs(ax * np.cos(t1)) + np.abs(ay * np.sin(t1))) / 2.0
        r2 = (np.abs(ax * np.cos(t2)) + np.abs(ay * np.sin(t2))) / 2.0
        d = np.abs(ax * dx + ay * dy)
        pen = np.minimum(pen, r1 + r2 - d)
    return pen


def energy(x, y, t, L, pairs_i, pairs_j):
    pen = sat_pen(x[pairs_i], y[pairs_i], t[pairs_i], x[pairs_j], y[pairs_j], t[pairs_j])
    e = np.sum(np.minimum(pen, 0.05) ** 2) * 1e6
    h = half_extents(t)
    ox = np.maximum(0.0, h - x) + np.maximum(0.0, x - (L - h))
    oy = np.maximum(0.0, h - y) + np.maximum(0.0, y - (L - h))
    e += np.sum(ox ** 2 + oy ** 2) * 1e6
    return e


def neighbour_pairs(x, y, cutoff):
    n = len(x)
    if n <= 200:
        i, j = np.triu_indices(n, 1)
        keep = (np.abs(x[i] - x[j]) < cutoff) & (np.abs(y[i] - y[j]) < cutoff)
        return i[keep], j[keep]
    cell = max(cutoff, 2.6)
    gx, gy = (x / cell).astype(int), (y / cell).astype(int)
    key = {}
    for idx in range(n):
        key.setdefault((gx[idx], gy[idx]), []).append(idx)
    out_i, out_j = [], []
    for (cx, cy), lst in key.items():
        for dc in ((0, 0), (1, 0), (0, 1), (1, 1), (1, -1)):
            other = key.get((cx + dc[0], cy + dc[1]))
            if other is None:
                continue
            a = np.array(lst)
            b = np.array(other)
            if dc == (0, 0):
                i, j = np.triu_indices(len(a), 1)
                out_i.append(a[i]); out_j.append(a[j])
            else:
                ii, jj = np.meshgrid(np.arange(len(a)), np.arange(len(b)))
                ii, jj = ii.ravel(), jj.ravel()
                keep = np.abs(x[a[ii]] - x[b[jj]]) < cutoff
                out_i.append(a[ii[keep]]); out_j.append(b[jj[keep]])
    if not out_i:
        return np.array([], int), np.array([], int)
    return np.concatenate(out_i), np.concatenate(out_j)


def valid(x, y, t, L):
    """Strict check: every pair separated by >= CLEAR, all inside by >= CLEAR."""
    i, j = np.triu_indices(len(x), 1)
    pen = sat_pen(x[i], y[i], t[i], x[j], y[j], t[j])
    if pen.size and pen.max() > -CLEAR:
        return False
    h = half_extents(t)
    if (x - h).min() < -0.0 or (y - h).min() < -0.0:
        return False
    if ((L - h) - x).min() < -0.0 or ((L - h) - y).min() < -0.0:
        return False
    return True


def side_of(x, y, t):
    h = half_extents(t)
    return max((x + h).max() - (x - h).min(), (y + h).max() - (y - h).min())


def anneal(x0, y0, t0, L_target, iters, rng):
    """SA in box L_target.  Returns (best_valid_state, best_L) or (None, None)."""
    x, y, t = x0.copy(), y0.copy(), t0.copy()
    n = len(x)
    pi, pj = neighbour_pairs(x, y, 2.6)
    e = energy(x, y, t, L_target, pi, pj)
    T0, T1 = 3e-3, 1e-7
    best = None
    move_std = 0.05
    for it in range(iters):
        frac = it / iters
        T = T0 * (T1 / T0) ** frac
        i = rng.integers(n)
        if rng.random() < 0.02:
            nx = rng.uniform(0.5, L_target - 0.5)
            ny = rng.uniform(0.5, L_target - 0.5)
            nt = rng.uniform(0, math.pi / 2)
        else:
            nx = x[i] + rng.normal(0, move_std * (T / T0) ** 0.5 + 1e-4)
            ny = y[i] + rng.normal(0, move_std * (T / T0) ** 0.5 + 1e-4)
            nt = t[i] + rng.normal(0, 0.1 * (T / T0) ** 0.5)
        ox, oy, ot = x[i], y[i], t[i]
        x[i], y[i], t[i] = nx, ny, nt
        pi2, pj2 = pi, pj
        touch = np.where((pi == i) | (pj == i))[0]
        if len(touch):
            keep_i = np.setdiff1d(np.unique(pi), [i], assume_unique=False) if False else None
        e_new = e
        if True:
            # local recompute: remove old pair energies of i, add new
            ii, jj = np.triu_indices(n, 1) if n <= 200 else (pi, pj)
            # cheap approach for small n: full recompute
            e_new = energy(x, y, t, L_target, ii, jj)
        if e_new <= e or rng.random() < math.exp(min(0.0, (e - e_new) / max(T, 1e-300))):
            x[i], y[i], t[i] = nx, ny, nt
            e = e_new
            pi, pj = neighbour_pairs(x, y, 2.6) if it % 500 == 0 else (pi, pj)
        else:
            x[i], y[i], t[i] = ox, oy, ot
        if e == 0.0 and it % 200 == 0:
            L_now = side_of(x, y, t)
            if valid(x, y, t, L_now):
                best = (x.copy(), y.copy(), t.copy())
                return best, L_now
    if e == 0.0:
        L_now = side_of(x, y, t)
        if valid(x, y, t, L_now):
            best = (x.copy(), y.copy(), t.copy())
            return best, L_now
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
    delta = min(2e-3, L0 * 1e-4)
    fails = 0
    while time.time() < deadline:
        Lt = best_L - delta
        cx = (x0.min() + x0.max()) / 2
        cy = (y0.min() + y0.max()) / 2
        scale = (Lt - 1e-3) / L0 if Lt > 0 else 1.0
        xs = cx + (x0 - cx) * scale
        ys = cy + (y0 - cy) * scale
        ts = t0.copy()
        iters = 60000 if n <= 120 else 20000
        state, Ln = anneal(xs, ys, ts, Lt, iters, rng)
        if state is not None:
            best_state, best_L = state, min(best_L, Ln)
            x0, y0, t0 = state
            fails = 0
            delta = min(delta * 1.6, 0.02)
        else:
            fails += 1
            if fails >= 3:
                break
            delta *= 0.6
    return best_L, best_state


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--ns", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--budget", type=float, default=60.0)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    import pandas as pd
    df = pd.read_csv(args.base)
    base = {}
    for n, g in df.groupby("n"):
        g = g.sort_values("square_id")
        base[int(n)] = list(zip(g.x.values, g.y.values, g.angle.values))

    results = {}
    for n in [int(v) for v in args.ns.split(",")]:
        if n not in base:
            continue
        L0 = side_of(*[np.array(c) for c in zip(*base[n])])
        Lb, state = run_puzzle(n, base[n], args.budget, args.seed)
        gain = L0 - Lb
        print(f"n={n}: {L0:.9f} -> {Lb:.9f}  gain={gain:.3e}", flush=True)
        if state is not None and Lb < L0 - 1e-12:
            x, y, t = state
            results[str(n)] = {"side": repr(float(Lb)),
                               "squares": [[repr(float(a)), repr(float(b)), repr(float(c))]
                                           for a, b, c in zip(x, y, t)]}
    if results:
        json.dump(results, open(args.out, "w"))
        print(f"wrote {len(results)} improvements to {args.out}")


if __name__ == "__main__":
    main()
