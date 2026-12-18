"""SISSA-GPU: Population-Race Memetic SA for square packing (PyTorch, GPU/CPU).

New algorithm (differs from public shrink-and-repair / basin hopping):

  1. POPULATION: B independent SA chains per puzzle evolve simultaneously, batched.
  2. TARGET RACING: each chain carries its own container target L_b.  A chain that
     reaches validity at its target gets a deeper target; chains that stall are
     re-seeded (full or patch-graft) from the current best chain.
  3. FLOATER UNJAM: with probability p each chain teleports one random square per
     round (the "481 recipe" unjamming move for rigid record packings).
  4. CORRECT ENERGY: only overlaps and wall violations are penalised (relu);
     separated pairs contribute zero, so E == 0 is reachable and means valid.

    python sissa_gpu.py --base base_v3.csv --ns 39,40 --out cands_gpu.json \
        --seconds 300 --chains 64 [--device cuda]
"""

import argparse
import json
import math
import os
import time

import numpy as np
import torch

W = 1e6
PEN_CAP = 0.05


def half_extents(T):
    return (T.cos().abs() + T.sin().abs()) / 2.0


def pen_rows(X, Y, T, idx):
    """SAT penetration of square idx[b] against every square per chain.

    Correct rectangle SAT: with Δ = θ_i − θ_j, the half-extent of either square
    along either square's axes is 0.5 + d(Δ) where d(Δ) = (|cosΔ|+|sinΔ|)/2... no:
    the half-extent of j along i's axis is (|cosΔ|+|sinΔ|)/2 and i's own is 0.5.
    pen = 0.5 + d(Δ) − max over the 4 candidate axes of |projection|.
    X, Y, T: (B, n).  idx: (B,).  Returns (B, n).
    """
    B, n = X.shape
    xm = X.gather(1, idx[:, None]).squeeze(1)
    ym = Y.gather(1, idx[:, None]).squeeze(1)
    tm = T.gather(1, idx[:, None]).squeeze(1)
    dx = xm[:, None] - X
    dy = ym[:, None] - Y
    cm, sm = tm.cos(), tm.sin()
    d = ((tm[:, None] - T).cos().abs() + (tm[:, None] - T).sin().abs()) / 2.0
    p1 = (cm[:, None] * dx + sm[:, None] * dy).abs()
    p2 = (-sm[:, None] * dx + cm[:, None] * dy).abs()
    p3 = (T.cos() * dx + T.sin() * dy).abs()
    p4 = (-T.sin() * dx + T.cos() * dy).abs()
    pmax = torch.maximum(torch.maximum(p1, p2), torch.maximum(p3, p4))
    pen = 0.5 + d - pmax
    pen.scatter_(1, idx[:, None], -1.0)          # exclude self-pair
    return pen


def full_pen(X, Y, T):
    dx = X[:, :, None] - X[:, None, :]
    dy = Y[:, :, None] - Y[:, None, :]
    D = T[:, :, None] - T[:, None, :]
    d = (D.cos().abs() + D.sin().abs()) / 2.0
    c, s = T.cos(), T.sin()
    p1 = (c[:, :, None] * dx + s[:, :, None] * dy).abs()
    p2 = (-s[:, :, None] * dx + c[:, :, None] * dy).abs()
    p3 = (c[:, None, :] * dx + s[:, None, :] * dy).abs()
    p4 = (-s[:, None, :] * dx + c[:, None, :] * dy).abs()
    pmax = torch.maximum(torch.maximum(p1, p2), torch.maximum(p3, p4))
    pen = 0.5 + d - pmax
    eye = torch.eye(X.shape[1], dtype=torch.bool, device=X.device)
    return pen.masked_fill(eye[None], -1.0)


def chain_energy(X, Y, T, L):
    pen = full_pen(X, Y, T).clamp(min=0.0, max=PEN_CAP)
    e = pen.pow(2).sum(dim=(1, 2)) * W / 2.0
    h = half_extents(T)
    ox = (h - X).clamp(min=0) + (X - (L[:, None] - h)).clamp(min=0)
    oy = (h - Y).clamp(min=0) + (Y - (L[:, None] - h)).clamp(min=0)
    return e + (ox.pow(2) + oy.pow(2)).sum(dim=1) * W


def solve_puzzle(n, base_sq, seconds, B, device, seed, graft_every=2048):
    rng = np.random.default_rng(seed)
    x0 = torch.tensor([s[0] for s in base_sq], device=device)
    y0 = torch.tensor([s[1] for s in base_sq], device=device)
    t0 = torch.tensor([s[2] % (math.pi / 2) for s in base_sq], device=device)
    h0 = half_extents(t0)
    L0 = float(max((x0 + h0).max() - (x0 - h0).min(), (y0 + h0).max() - (y0 - h0).min()))

    X = x0[None, :].repeat(B, 1)
    Y = y0[None, :].repeat(B, 1)
    T = t0[None, :].repeat(B, 1)
    X += 0.001 * torch.randn(B, n, device=device) * (n <= 300)
    Y += 0.001 * torch.randn(B, n, device=device) * (n <= 300)

    L0t = torch.tensor(L0, device=device)
    delta0 = min(1e-3, L0 * 2e-4)
    Lt = (L0t - delta0).repeat(B)

    best = {"L": L0, "state": None}
    stuck = torch.zeros(B, device=device)
    deadline = time.time() + seconds
    steps_total = 0
    T0, T1 = 2e-3, 1e-8
    total_steps = int(4e7)
    unjam_p = 0.02

    while time.time() < deadline:
        frac = min(1.0, steps_total / total_steps)
        Tmp = T0 * (T1 / T0) ** frac
        idx = torch.randint(0, n, (B,), device=device)
        teleport = torch.rand(B, device=device) < unjam_p
        s_local = 0.05 * (Tmp / T0) ** 0.5 + 1e-4
        nx = X.gather(1, idx[:, None]).squeeze(1) + s_local * torch.randn(B, device=device)
        ny = Y.gather(1, idx[:, None]).squeeze(1) + s_local * torch.randn(B, device=device)
        nt = (T.gather(1, idx[:, None]).squeeze(1)
              + 0.1 * (Tmp / T0) ** 0.5 * torch.randn(B, device=device)) % (math.pi / 2)
        nx = torch.where(teleport, torch.rand(B, device=device) * (Lt - 1) + 0.5, nx)
        ny = torch.where(teleport, torch.rand(B, device=device) * (Lt - 1) + 0.5, ny)
        nt = torch.where(teleport, torch.rand(B, device=device) * (math.pi / 2), nt)

        old_pen = pen_rows(X, Y, T, idx)
        old_pen = old_pen.clamp(min=0.0, max=PEN_CAP)
        e_old = old_pen.pow(2).sum(1) * W / 2.0
        h_old = half_extents(T.gather(1, idx[:, None]).squeeze(1))
        x_old = X.gather(1, idx[:, None]).squeeze(1)
        y_old = Y.gather(1, idx[:, None]).squeeze(1)
        w_old = ((h_old - x_old).clamp(min=0) + (x_old - (Lt - h_old)).clamp(min=0)).pow(2) \
            + ((h_old - y_old).clamp(min=0) + (y_old - (Lt - h_old)).clamp(min=0)).pow(2)
        e_old = e_old + w_old * W

        Xn, Yn, Tn = X.clone(), Y.clone(), T.clone()
        Xn.scatter_(1, idx[:, None], nx[:, None])
        Yn.scatter_(1, idx[:, None], ny[:, None])
        Tn.scatter_(1, idx[:, None], nt[:, None])
        new_pen = pen_rows(Xn, Yn, Tn, idx).clamp(min=0.0, max=PEN_CAP)
        e_new = new_pen.pow(2).sum(1) * W / 2.0
        h_new = half_extents(nt)
        w_new = ((h_new - nx).clamp(min=0) + (nx - (Lt - h_new)).clamp(min=0)).pow(2) \
            + ((h_new - ny).clamp(min=0) + (ny - (Lt - h_new)).clamp(min=0)).pow(2)
        e_new = e_new + w_new * W

        dE = e_new - e_old
        acc = (dE <= 0) | (torch.rand(B, device=device) < torch.exp(-dE / max(Tmp, 1e-300)))
        X, Y, T = torch.where(acc[:, None], Xn, X), torch.where(acc[:, None], Yn, Y), torch.where(acc[:, None], Tn, T)
        steps_total += 1

        if steps_total % 512 == 0 and os.environ.get("SISSA_VERBOSE"):
            print(f"[{n}] step {steps_total} best={best['L']:.9f} dE_ok", flush=True)
        if steps_total % 512 == 0:
            pen = full_pen(X, Y, T)
            h = half_extents(T)
            Lb = Lt if Lt.dim() == 0 else Lt
            inside = ((X - h).min(dim=1).values >= 0) & ((Y - h).min(dim=1).values >= 0) \
                & ((X + h).amax(dim=1) <= Lb + 1e-12) \
                & ((Y + h).amax(dim=1) <= Lb + 1e-12)
            separated = (pen.amax(dim=(1, 2)) < 0)
            ok = inside & separated
            if ok.any():
                side = torch.maximum((X + h).amax(1) - (X - h).amin(1),
                                     (Y + h).amax(1) - (Y - h).amin(1))
                for b in ok.nonzero().flatten().tolist():
                    if float(side[b]) < best["L"] - 1e-12:
                        best = {"L": float(side[b]),
                                "state": (X[b].cpu().numpy().copy(), Y[b].cpu().numpy().copy(), T[b].cpu().numpy().copy())}
                # target racing: winners go deeper, losers re-seed from best
                deeper = (Lt[ok] - 2e-4).clamp(min=L0 * 0.90)
                Lt[ok] = deeper
                worst = (~ok).nonzero().flatten()
                if len(worst) and best["state"] is not None:
                    bx, by, bt = (torch.tensor(v, device=device) for v in best["state"])
                    X[worst], Y[worst], T[worst] = bx[None, :], by[None, :], bt[None, :]
                    Lt[worst] = best["L"] - delta0
            else:
                stuck += 1
                m = stuck > 8
                if m.any() and best["state"] is not None:
                    bx, by, bt = (torch.tensor(v, device=device) for v in best["state"])
                    X[m], Y[m], T[m] = bx[None, :], by[None, :], bt[None, :]
                    stuck[m] = 0

        if steps_total % graft_every == 0 and best["state"] is not None:
            bx, by, bt = (torch.tensor(v, device=device) for v in best["state"])
            k = max(1, n // 8)
            patch = torch.randperm(n, device=device)[:k]
            half = torch.randperm(B, device=device)[: B // 2]
            X[half[:, None], patch[None, :]] = bx[patch][None, :]
            Y[half[:, None], patch[None, :]] = by[patch][None, :]
            T[half[:, None], patch[None, :]] = bt[patch][None, :]

    return best["L"], best["state"], L0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--ns", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seconds", type=float, default=300.0)
    ap.add_argument("--chains", type=int, default=0, help="0 = auto by n")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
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
        B = args.chains or (128 if n <= 150 else 64 if n <= 400 else 24)
        Lb, state, L0 = solve_puzzle(n, base[n], args.seconds, B, args.device, args.seed)
        print(f"n={n}: {L0:.9f} -> {Lb:.9f}  gain={L0 - Lb:.3e}", flush=True)
        if state is not None and Lb < L0 - 1e-12:
            results[str(n)] = {"side": repr(float(Lb)),
                               "squares": [[repr(float(a)), repr(float(b)), repr(float(c))]
                                           for a, b, c in zip(state[0], state[1], state[2])]}
            json.dump(results, open(args.out, "w"))
    print(f"total improvements stored: {len(results)}")


if __name__ == "__main__":
    main()
