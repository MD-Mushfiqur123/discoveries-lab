import json, sys, time, random

def main():
    wit, state_fn, budget = sys.argv[1], sys.argv[2], float(sys.argv[3])
    W = int(sys.argv[4]) if len(sys.argv) > 4 else 400
    random.seed(int(sys.argv[5]) if len(sys.argv) > 5 else 1)
    d = json.load(open(wit))
    v, k, t = d['v'], d['k'], d['t']
    st = json.load(open(state_fn))
    blks = [list(b) for b in st['blocks']]
    nb = len(blks)
    C1 = list(range(v + 1)); C2 = [i*(i-1)//2 for i in range(v+1)]
    if t == 2:
        nt = C2[v]
        def rk(a, b): return C1[a]+C2[b] if a < b else C1[b]+C2[a]
        def pairs(b):
            for i in range(len(b)):
                for j in range(i+1, len(b)):
                    yield rk(b[i], b[j])
    cov = [0]*nt
    for b in blks:
        for tr in pairs(b): cov[tr] += 1
    U = sum(1 for x in cov if x == 0)
    print(f"beam repair: {nb} blocks, U={U}")
    idx = [[] for _ in range(v)]
    for i, b in enumerate(blks):
        for x in b: idx[x].append(i)
    def uncovered_pairs():
        return [tr for tr in range(nt) if cov[tr] == 0]
    def tr_to_pair(tr):
        # inverse colex for pairs: find a,b
        # C2[b] <= tr < C2[b+1]
        import bisect
        b = bisect.bisect_right(C2, tr) - 1
        a = tr - C2[b]
        return a, b
    t0 = time.time()
    beam = [(U, tuple(tuple(b) for b in blks))]
    depth = 0
    while time.time() - t0 < budget:
        depth += 1
        children = []
        for U0, btm in beam:
            # rebuild cov for this state lazily? keep cov per state materialized only for expansion
            pass
        # expansion needs cov per state: store cov in beam entries
        # rebuild approach: recompute cov for each beam state (nb*k2 small)
        newbeam = []
        for U0, btm in beam:
            bl = [list(b) for b in btm]
            cv = [0]*nt
            idx2 = [[] for _ in range(v)]
            for i, b in enumerate(bl):
                for x in b: idx2[x].append(i)
                for tr in pairs(b): cv[tr] += 1
            unc = [tr for tr in range(nt) if cv[tr] == 0]
            if not unc:
                # WIN
                seen = [0]*nt
                for b in bl:
                    for tr in pairs(b): seen[tr] += 1
                assert all(x > 0 for x in seen)
                out = {"v": v, "k": k, "t": t, "points": "1..v",
                       "blocks": [sorted(x+1 for x in b) for b in bl]}
                json.dump(out, open('beats/' + wit.split('/')[-1], 'w'))
                print(f"CRACKED {wit.split('/')[-1]}: {len(json.load(open(wit))['blocks'])} -> {nb} blocks VERIFIED (beam depth {depth})")
                return
            cand = []
            for tr in unc:
                a, b = tr_to_pair(tr)
                for (tgt, other) in ((b, a), (a, b)):
                    for i in idx2[other]:
                        B = bl[i]
                        if tgt in B: continue
                        for x in B:
                            if x == other: continue
                            R = [y for y in B if y != x]
                            delta = 0
                            for y in R:
                                trr = rk(x, y)
                                if cv[trr] == 1: delta += 1
                                trr = rk(tgt, y)
                                if cv[trr] == 0: delta -= 1
                            cand.append((U0 + delta, i, x, tgt, btm))
            cand.sort(key=lambda c: c[0])
            for c in cand[:W // max(1, len(beam))]:
                U1, i, x, tgt, btm = c
                bl2 = [list(b) for b in btm]
                bl2[i].remove(x); bl2[i].append(tgt); bl2[i].sort()
                newbeam.append((U1, tuple(tuple(b) for b in bl2)))
        if not newbeam:
            print("beam dead")
            break
        newbeam.sort(key=lambda c: c[0])
        # dedupe by blocks signature
        seen = set(); ded = []
        for U1, btm in newbeam:
            key = btm
            if key in seen: continue
            seen.add(key); ded.append((U1, btm))
            if len(ded) >= W: break
        beam = ded
        print(f"  depth {depth}: best U={beam[0][0]}, beam={len(beam)}, {time.time()-t0:.0f}s")
    print(f"no crack; final best U={beam[0][0]}")

main()
