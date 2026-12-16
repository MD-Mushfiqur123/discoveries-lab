"""Chain-insertion attacks: insert m outside words simultaneously,
remove their combined conflict set exactly, and re-fill the hole with
an exact BnB. This module generalizes the single/pair attacks
(F12/F13) to arbitrary chain length m over a degree-filtered pool.

Attack semantics: for a set W of outside words that is internally
independent, let C = union of each word's conflict set inside the
code. Remove C, add W, then exact-solve the remaining hole. A result
above the record size is a BEAT candidate (verify externally before
any claim).
"""

import json
import time


def load_state(space, adj, witness_path, idx):
    code = json.load(open(witness_path))
    S = 0
    for w in code:
        S |= 1 << idx[w]
    return code, S


def build_pool(space, adj, S, idx, pc, max_deg):
    """Outside words with code-conflict degree <= max_deg, sorted by
    degree (cheapest insertion targets first)."""
    pool = []
    for v in range(len(space)):
        if (S >> v) & 1:
            continue
        d = pc(adj[v] & S)
        if d <= max_deg:
            pool.append((d, v))
    pool.sort()
    return pool


def chain_attack(space, adj, S, idx, pc, bits, NB, pool, m, time_budget,
                 log=None, deadline_per_repair=1.0):
    """Exhaustive m-word insertion over the pool (internally
    independent subsets only). Returns (beats, solved, timed_out)."""
    from itertools import combinations

    def clique_cover_ub(avail):
        remaining = avail
        cliques = 0
        while remaining:
            cliques += 1
            bv, bd = -1, -1
            for v in bits(remaining):
                dd = pc(adj[v] & remaining)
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

    def forbidden_of(Skeep):
        f = 0
        for v in bits(Skeep):
            f |= adj[v]
        return f

    def exact_refill(Skeep, deadline):
        forb = forbidden_of(Skeep)
        avail = FULL & ~(forb | Skeep)
        if not avail:
            return pc(Skeep), True
        best = [pc(Skeep), 0]

        def bnb(cnt, chosen, av):
            if time.time() > deadline:
                raise TimeoutError
            if not av:
                if cnt > best[0]:
                    best[0] = cnt
                    best[1] = chosen
                return
            if cnt + clique_cover_ub(av) <= best[0]:
                return
            bv, bd = -1, -1
            for u in bits(av):
                dd = pc(adj[u] & av)
                if dd > bd:
                    bd = dd
                    bv = u
            nb = 1 << bv
            bnb(cnt + 1, chosen | nb, av & ~(nb | adj[bv]))
            bnb(cnt, chosen, av & ~nb)

        try:
            bnb(0, 0, avail)
            return best[0], True
        except TimeoutError:
            return best[0], False

    FULL = (1 << len(space)) - 1
    beats = []
    solved = 0
    timed_out = 0
    t0 = time.time()
    combos = list(combinations(range(len(pool)), m))
    if log:
        log("chain m=%d pool=%d combos=%d" % (m, len(pool), len(combos)))
    for n, combo in enumerate(combos):
        if time.time() - t0 > time_budget:
            break
        W = 0
        ok = True
        for a in combo:
            W |= 1 << pool[a][1]
        # internal independence of the inserted set
        for a in combo:
            if adj[pool[a][1]] & W & ~(1 << pool[a][1]):
                ok = False
                break
        if not ok:
            continue
        conf = 0
        for a in combo:
            conf |= adj[pool[a][1]] & S
        Skeep = S & ~conf
        cand = Skeep | W
        sz, done = exact_refill(cand, time.time() + deadline_per_repair)
        if done:
            solved += 1
        else:
            timed_out += 1
        if sz > NB:
            beats.append(([space[pool[a][1]] for a in combo], pc(conf), sz))
            if log:
                log("*** BEAT: %r -> %d" % ([space[pool[a][1]] for a in combo], sz))
        if log and n % 20000 == 0 and n:
            log("chain m=%d %d/%d solved=%d tmo=%d beats=%d (%.0fs)" % (
                m, n, len(combos), solved, timed_out, len(beats), time.time() - t0))
    return beats, solved, timed_out
