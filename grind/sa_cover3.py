import json, sys, time, random

def main():
    fn, target, budget = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    random.seed(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    d = json.load(open(fn))
    v, k, t = d['v'], d['k'], d['t']
    assert t == 2
    blocks0 = [sorted(x - 1 for x in b) for b in d['blocks']]
    n_full = len(blocks0)
    C1 = list(range(v + 1)); C2 = [i*(i-1)//2 for i in range(v+1)]
    nt = C2[v]
    def rank2(a, b): return C1[a]+C2[b] if a < b else C1[b]+C2[a]

    best_drop, best_unc = None, None
    for i in range(n_full):
        rest = blocks0[:i] + blocks0[i+1:]
        seen = set()
        for b in rest:
            for ii in range(k):
                for jj in range(ii+1, k):
                    seen.add(rank2(b[ii], b[jj]))
        unc = nt - len(seen)
        if best_unc is None or unc < best_unc:
            best_unc, best_drop = unc, rest
    blks = [list(b) for b in best_drop]
    nb = len(blks)
    cov = [0]*nt
    for b in blks:
        for i in range(k):
            for j in range(i+1, k):
                cov[rank2(b[i], b[j])] += 1
    U = sum(1 for x in cov if x == 0)
    print(f"start: {nb} blocks, uncovered={U}", flush=True)
    best_state = ([list(b) for b in blks], U); bestU = U
    t0 = time.time(); moves = 0; lp = t0
    PHASE1 = budget * 0.55
    while True:
        el = time.time() - t0
        if el >= budget: break
        T = (0.35 * (1 - el/PHASE1) + 0.02) if el < PHASE1 else 0.0
        two_block = moves % 7 == 3
        if two_block and nb >= 2:
            bi = random.randrange(nb); bj = random.randrange(nb)
            if bi == bj: continue
            B1, B2 = blks[bi], blks[bj]
            pi = random.randrange(k); pj = random.randrange(k)
            p, q = B1[pi], B2[pj]
            if p == q: continue
            if q in B1 or p in B2: continue
            R1 = B1[:pi] + B1[pi+1:]; R2 = B2[:pj] + B2[pj+1:]
            delta = 0
            for (R, outp, inq) in ((R1, p, q), (R2, q, p)):
                for x in R:
                    c = cov[rank2(outp, x) if outp < x else rank2(x, outp)] - 1
                    if c == 0: delta += 1
                    c = cov[rank2(inq, x) if inq < x else rank2(x, inq)]
                    if c == 0: delta -= 1
        else:
            bi = random.randrange(nb)
            B = blks[bi]
            pi = random.randrange(len(B))
            p = B[pi]; q = random.randrange(v)
            if q in B: continue
            R = B[:pi] + B[pi+1:]
            delta = 0
            for i in range(len(R)):
                x = R[i]
                c = cov[rank2(p, x) if p < x else rank2(x, p)] - 1
                if c == 0: delta += 1
                c = cov[rank2(q, x) if q < x else rank2(x, q)]
                if c == 0: delta -= 1
        moves += 1
        if delta <= 0 or (T > 0 and random.random() < 2.718281828 ** (-delta / T)):
            if two_block:
                B1[pi] = q; B2[pj] = p
                for (R, outp, inq) in ((R1, p, q), (R2, q, p)):
                    for x in R:
                        cov[rank2(outp, x) if outp < x else rank2(x, outp)] -= 1
                        cov[rank2(inq, x) if inq < x else rank2(x, inq)] += 1
                B1.sort(); B2.sort()
            else:
                for i in range(len(R)):
                    x = R[i]
                    cov[rank2(p, x) if p < x else rank2(x, p)] -= 1
                    cov[rank2(q, x) if q < x else rank2(x, q)] += 1
                B[pi] = q; B.sort()
            U += delta
            if U < bestU:
                bestU = U; best_state = ([list(b) for b in blks], U)
            if U == 0:
                seen = [0]*nt
                for b in blks:
                    for i in range(k):
                        for j in range(i+1, k):
                            seen[rank2(b[i], b[j])] += 1
                if all(x > 0 for x in seen):
                    out = {"v": v, "k": k, "t": 2, "points": "1..v",
                           "blocks": [sorted(x+1 for x in b) for b in blks]}
                    json.dump(out, open('beats/' + fn.split('/')[-1], 'w'))
                    print(f"CRACKED {fn.split('/')[-1]}: {n_full} -> {nb} blocks VERIFIED, {moves} moves, {el:.0f}s", flush=True)
                    return
        if time.time() - lp > 25:
            lp = time.time()
            print(f"  {el:.0f}s moves={moves} U={U} best={bestU}", flush=True)
    blks, U = best_state
    cov = [0]*nt
    for b in blks:
        for i in range(k):
            for j in range(i+1, k):
                cov[rank2(b[i], b[j])] += 1
    unc_pairs = [(a, b) for a in range(v) for b in range(a+1, v) if cov[rank2(a, b)] == 0]
    print(f"no crack: best U={U} with {len(blks)} blocks ({moves} moves)")
    print(f"uncovered pairs (0-indexed): {unc_pairs}")
    json.dump(unc_pairs, open(f'/tmp/leave_{v}_{k}_{t}.json', 'w'))

main()
