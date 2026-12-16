import json, sys, time, random

def main():
    fn, target, budget = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    random.seed(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    d = json.load(open(fn))
    v, k, t = d['v'], d['k'], d['t']
    blocks0 = [sorted(x - 1 for x in b) for b in d['blocks']]
    n_full = len(blocks0)
    C1 = list(range(v + 1)); C2 = [i*(i-1)//2 for i in range(v+1)]
    C3 = [i*(i-1)*(i-2)//6 for i in range(v+1)]
    nt = C2[v] if t == 2 else C3[v]
    if t == 2:
        def rank2(a, b): return C1[a]+C2[b] if a < b else C1[b]+C2[a]
        rk = lambda trip: rank2(trip[0], trip[1])
    else:
        def rank3(a, b, c):
            x, y, z = (a, b, c) if a < b else (b, a, c)
            if z < y: x, y, z = z, x, y
            elif z < x: x, z, y = z, x, y
            if y < x: x, y = y, x
            return C1[x]+C2[y]+C3[z]
        rk = rank3
    # choose which `n_full - target` blocks to drop: try each single-drop, pick best
    def covered_cnt(blks):
        seen = set()
        for b in blks:
            L = len(b)
            for i in range(L):
                for j in range(i+1, L):
                    if t == 2: seen.add(rank2(b[i], b[j]))
                    else:
                        for m in range(j+1, L):
                            seen.add(rank3(b[i], b[j], b[m]))
        return len(seen)
    best_drop, best_unc = None, None
    for i in range(n_full):
        rest = blocks0[:i] + blocks0[i+1:]
        unc = nt - covered_cnt(rest)
        if best_unc is None or unc < best_unc:
            best_unc, best_drop = unc, rest
    blks = [list(b) for b in best_drop]
    nb = len(blks)
    cov = [0]*nt
    for b in blks:
        L = len(b)
        for i in range(L):
            for j in range(i+1, L):
                if t == 2: cov[rank2(b[i], b[j])] += 1
                else:
                    for m in range(j+1, L):
                        cov[rank3(b[i], b[j], b[m])] += 1
    U = sum(1 for x in cov if x == 0)
    print(f"start: {nb} blocks, uncovered={U}")
    def snapshot():
        return [list(b) for b in blks], U, list(cov)
    best_state = snapshot(); bestU = U
    t0 = time.time(); moves = 0; lp = t0
    PHASE1 = budget * 0.55
    while True:
        el = time.time() - t0
        if el >= budget: break
        T = (0.35 * (1 - el/PHASE1) + 0.02) if el < PHASE1 else 0.0
        bi = random.randrange(nb)
        B = blks[bi]
        pi = random.randrange(len(B))
        p = B[pi]; q = random.randrange(v)
        if q in B: continue
        R = B[:pi] + B[pi+1:]; lr = len(R)
        delta = 0
        if t == 2:
            for i in range(lr):
                x = R[i]
                c = cov[rank2(p, x) if p < x else rank2(x, p)] - 1
                if c == 0: delta += 1
                c = cov[rank2(q, x) if q < x else rank2(x, q)]
                if c == 0: delta -= 1
        else:
            for i in range(lr):
                for j in range(i+1, lr):
                    c = cov[rank3(p, R[i], R[j])] - 1
                    if c == 0: delta += 1
                    c = cov[rank3(q, R[i], R[j])]
                    if c == 0: delta -= 1
        moves += 1
        if delta <= 0 or (T > 0 and random.random() < 2.718281828 ** (-delta / T)):
            if t == 2:
                for i in range(lr):
                    x = R[i]
                    cov[rank2(p, x) if p < x else rank2(x, p)] -= 1
                    cov[rank2(q, x) if q < x else rank2(x, q)] += 1
            else:
                for i in range(lr):
                    for j in range(i+1, lr):
                        cov[rank3(p, R[i], R[j])] -= 1
                        cov[rank3(q, R[i], R[j])] += 1
            B[pi] = q; B.sort(); U += delta
            if U < bestU:
                bestU = U; best_state = snapshot()
            if U == 0:
                seen = [0]*nt
                for b in blks:
                    L = len(b)
                    for i in range(L):
                        for j in range(i+1, L):
                            if t == 2: seen[rank2(b[i], b[j])] += 1
                            else:
                                for m in range(j+1, L):
                                    seen[rank3(b[i], b[j], b[m])] += 1
                if all(x > 0 for x in seen):
                    out = {"v": v, "k": k, "t": t, "points": "1..v",
                           "blocks": [sorted(x+1 for x in b) for b in blks]}
                    json.dump(out, open('beats/' + fn.split('/')[-1], 'w'))
                    print(f"CRACKED {fn.split('/')[-1]}: {n_full} -> {nb} blocks VERIFIED, {moves} moves, {el:.0f}s")
                    return
        if time.time() - lp > 25:
            lp = time.time()
            print(f"  {el:.0f}s moves={moves} U={U} best={bestU}")
    # final: restore best, strict descent
    blks, U, covv = best_state[0], best_state[1], best_state[2]
    cov = covv
    json.dump({"blocks": [b[:] for b in blks], "U": U}, open('/tmp/grind/sa_state_' + fn.split('/')[-1], 'w'))
    print(f"descent from best U={U}")
    stall = 0
    while time.time() - t0 < budget + 0.0001 and stall < 400000 and U > 0:
        bi = random.randrange(nb); B = blks[bi]
        pi = random.randrange(len(B)); p = B[pi]; q = random.randrange(v)
        if q in B: continue
        R = B[:pi] + B[pi+1:]; lr = len(R)
        delta = 0
        if t == 2:
            for i in range(lr):
                x = R[i]
                c = cov[rank2(p, x) if p < x else rank2(x, p)] - 1
                if c == 0: delta += 1
                c = cov[rank2(q, x) if q < x else rank2(x, q)]
                if c == 0: delta -= 1
        else:
            for i in range(lr):
                for j in range(i+1, lr):
                    c = cov[rank3(p, R[i], R[j])] - 1
                    if c == 0: delta += 1
                    c = cov[rank3(q, R[i], R[j])]
                    if c == 0: delta -= 1
        moves += 1
        if delta <= 0:
            if t == 2:
                for i in range(lr):
                    x = R[i]
                    cov[rank2(p, x) if p < x else rank2(x, p)] -= 1
                    cov[rank2(q, x) if q < x else rank2(x, q)] += 1
            else:
                for i in range(lr):
                    for j in range(i+1, lr):
                        cov[rank3(p, R[i], R[j])] -= 1
                        cov[rank3(q, R[i], R[j])] += 1
            B[pi] = q; B.sort(); U += delta
            if U < bestU: bestU = U
            stall = 0
            if U == 0:
                seen = [0]*nt
                for b in blks:
                    L = len(b)
                    for i in range(L):
                        for j in range(i+1, L):
                            if t == 2: seen[rank2(b[i], b[j])] += 1
                            else:
                                for m in range(j+1, L):
                                    seen[rank3(b[i], b[j], b[m])] += 1
                if all(x > 0 for x in seen):
                    out = {"v": v, "k": k, "t": t, "points": "1..v",
                           "blocks": [sorted(x+1 for x in b) for b in blks]}
                    json.dump(out, open('beats/' + fn.split('/')[-1], 'w'))
                    print(f"CRACKED {fn.split('/')[-1]}: {n_full} -> {nb} blocks VERIFIED (descent), {moves} moves")
                    return
        else:
            stall += 1
    print(f"no crack: best U={bestU} with {nb} blocks ({moves} moves)")

main()
