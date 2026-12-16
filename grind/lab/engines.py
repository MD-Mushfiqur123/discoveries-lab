"""Unified search engines over a conflict graph.

Each engine takes (space, adj, run_weights, seed_words) and returns a
candidate word list. All engines:
  - start from a seed witness (or a greedy build),
  - never emit a conflicting set without flagging it,
  - save candidates only when strictly better than the seed.

Engines: ils (iterated local search), sa (simulated annealing,
msfq-eng-25112010 lineage), lns (exact-LNS with BnB repair), ga
(pool crossover).
"""

import json
import random
import time

from .graph import run_count
from .mis_exact import clique_cover_ub, _bits


def pc(m):
    return bin(m).count("1")


class SearchState:
    def __init__(self, space, adj):
        self.space = space
        self.adj = adj
        self.ns = len(space)
        self.full = (1 << self.ns) - 1
        self.runs = [run_count(w) for w in space]
        self.idx = {w: i for i, w in enumerate(space)}

    def mask_of(self, words):
        m = 0
        for w in words:
            m |= 1 << self.idx[w]
        return m

    def words_of(self, mask):
        return [self.space[v] for v in _bits(mask)]

    def conflicts(self, mask):
        c = 0
        for v in _bits(mask):
            c += pc(self.adj[v] & mask)
        return c // 2

    def forbidden_of(self, mask):
        f = 0
        for v in _bits(mask):
            f |= self.adj[v]
        return f

    def refill(self, S, forbidden, rng, bias_runs=True):
        while True:
            avail = self.full & ~(forbidden | S)
            if not avail:
                return S
            pool = _bits(avail)
            if bias_runs and len(pool) > 20:
                pool.sort(key=lambda v: 2 * pc(self.adj[v] & avail) + self.runs[v])
                pool = pool[:12]
            v = pool[rng.randrange(len(pool))]
            S |= 1 << v
            forbidden |= self.adj[v]


def _save(path, state, mask):
    words = sorted(state.words_of(mask), key=len)
    json.dump(words, open(path, "w"))
    return words


def engine_ils(state, seed_words, seconds, seed, path, log=None):
    """Iterated local search: destroy k random words, run-aware refill."""
    rng = random.Random(seed)
    cur = state.mask_of(seed_words)
    best = pc(cur)
    best_mask = cur
    t0 = time.time()
    it = 0
    while time.time() - t0 < seconds:
        it += 1
        Slist = _bits(cur)
        k = rng.choice([1, 1, 2, 2, 3, 4, 6, 10])
        rng.shuffle(Slist)
        R = 0
        for v in Slist[:k]:
            R |= 1 << v
        keep = cur & ~R
        cand = state.refill(keep, state.forbidden_of(keep), rng)
        if pc(cand) >= best:
            if pc(cand) > best:
                best = pc(cand)
                best_mask = cand
                _save(path, state, best_mask)
                if log:
                    print("[ils] NEW BEST %d it=%d" % (best, it), flush=True)
            cur = cand
        elif rng.random() < 0.01:
            cur = best_mask
        if log and it % 100000 == 0:
            print("[ils] it %d best %d (%.0fs)" % (it, best, time.time() - t0), flush=True)
    return best, best_mask


def engine_sa(state, seed_words, seconds, seed, path, target_it=10_000_000, log=None):
    """Simulated annealing in penalty form (msfq-eng-25112010 lineage):
    energy = -size + LAM * conflicts, geometric cooling, periodic exact
    polish windows handled by the caller if desired."""
    LAM = 3.0
    rng = random.Random(seed)
    cur = state.mask_of(seed_words)
    best = pc(cur)
    best_mask = cur
    T0, Tend = 1.2, 0.04
    t0 = time.time()
    it = 0
    while it < target_it and time.time() - t0 < seconds:
        T = T0 * (Tend / T0) ** (it / target_it)
        v = rng.randrange(state.ns)
        if (cur >> v) & 1:
            dE = 1 - LAM * pc(state.adj[v] & cur)
            if dE <= 0 or rng.random() < pow(2.718281828, -dE / T):
                cur &= ~(1 << v)
        else:
            dE = -1 + LAM * pc(state.adj[v] & cur)
            if dE <= 0 or rng.random() < pow(2.718281828, -dE / T):
                cur |= 1 << v
        it += 1
        if it % 10000 == 0 and state.conflicts(cur) == 0 and pc(cur) > best:
            best = pc(cur)
            best_mask = cur
            _save(path, state, best_mask)
            if log:
                print("[sa] NEW BEST %d it=%d" % (best, it), flush=True)
        if log and it % 1_000_000 == 0:
            print("[sa] it %d cur %d best %d (%.0fs)" % (it, pc(cur), best, time.time() - t0), flush=True)
    return best, best_mask


def engine_lns(state, seed_words, seconds, seed, path, window=(12, 80), log=None):
    """Exact-LNS: destroy a random window, re-solve it exactly with a
    coloring-bound BnB under a per-window deadline."""
    rng = random.Random(seed)
    cur = state.mask_of(seed_words)
    best = pc(cur)
    best_mask = cur
    t0 = time.time()
    it = 0

    def repair(Skeep, avail, deadline):
        bnb_best = [0, 0]
        explored = [0]

        def bnb(cnt, chosen, av):
            if time.time() > deadline:
                raise TimeoutError
            explored[0] += 1
            if not av:
                if cnt > bnb_best[0]:
                    bnb_best[0] = cnt
                    bnb_best[1] = chosen
                return
            if cnt + clique_cover_ub(av, state.adj) <= bnb_best[0]:
                return
            bv, bd = -1, -1
            for v in _bits(av):
                dd = pc(state.adj[v] & av)
                if dd > bd:
                    bd = dd
                    bv = v
            nb = 1 << bv
            bnb(cnt + 1, chosen | nb, av & ~(nb | state.adj[bv]))
            bnb(cnt, chosen, av & ~nb)

        try:
            bnb(0, 0, avail)
            return Skeep | bnb_best[1], True
        except TimeoutError:
            return Skeep | bnb_best[1], False

    while time.time() - t0 < seconds:
        it += 1
        Slist = _bits(cur)
        k = rng.choice(list(window))
        rng.shuffle(Slist)
        R = 0
        for v in Slist[:k]:
            R |= 1 << v
        Skeep = cur & ~R
        avail = state.full & ~(state.forbidden_of(Skeep) | Skeep)
        if avail:
            cand, proven = repair(Skeep, avail, time.time() + rng.choice([5, 10, 20]))
            if pc(cand) >= best:
                if pc(cand) > best:
                    best = pc(cand)
                    best_mask = cand
                    _save(path, state, best_mask)
                    if log:
                        print("[lns] NEW BEST %d it=%d" % (best, it), flush=True)
                cur = cand
        if log and it % 1000 == 0:
            print("[lns] it %d best %d (%.0fs)" % (it, best, time.time() - t0), flush=True)
    return best, best_mask


def engine_ga(state, seed_words, seconds, seed, path, log=None):
    """Pool crossover GA: maintain 24 distinct incumbent solutions,
    breed pairs by union + max-degree peeling + exact-free refill."""
    rng = random.Random(seed)
    base = state.mask_of(seed_words)
    best = pc(base)
    best_mask = base
    pool = [base]
    t0 = time.time()
    it = 0

    def perturb(S, frac):
        Slist = _bits(S)
        rng.shuffle(Slist)
        k = max(1, int(len(Slist) * frac))
        keep = S
        for v in Slist[:k]:
            keep &= ~(1 << v)
        return state.refill(keep, state.forbidden_of(keep), rng)

    def crossover(A, B):
        U = A | B
        while True:
            lst = _bits(U)
            degs = [(pc(state.adj[v] & U), state.runs[v], rng.random()) for v in lst]
            mx = max(d[0] for d in degs) if degs else 0
            if mx <= 0:
                break
            victims = [lst[i] for i, d in enumerate(degs) if d[0] == mx]
            v = victims[rng.randrange(len(victims))]
            U &= ~(1 << v)
        return state.refill(U, state.forbidden_of(U), rng)

    cur = base
    while time.time() - t0 < seconds:
        it += 1
        if rng.random() < 0.35 and len(pool) >= 2:
            cand = crossover(pool[rng.randrange(len(pool))], pool[rng.randrange(len(pool))])
        else:
            cand = perturb(cur, rng.choice([0.08, 0.12, 0.2, 0.35]))
        csz = pc(cand)
        if csz >= best:
            if csz > best:
                best = csz
                best_mask = cand
                _save(path, state, best_mask)
                if log:
                    print("[ga] NEW BEST %d it=%d" % (best, it), flush=True)
            cur = cand
            if csz == best and cand not in pool:
                pool.append(cand)
                if len(pool) > 24:
                    pool.pop(rng.randrange(1, len(pool)))
        elif rng.random() < 0.02:
            cur = best_mask
        if log and it % 50000 == 0:
            print("[ga] it %d best %d pool %d (%.0fs)" % (it, best, len(pool), time.time() - t0), flush=True)
    return best, best_mask
