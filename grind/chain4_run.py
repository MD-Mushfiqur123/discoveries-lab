import sys, time, json, math
sys.path.insert(0, '/workspace/github__MD-Mushfiqur123__discoveries-lab/grind')
from dgraph import build_graph
from lab.chain_attacks import build_pool, chain_attack

space, adj = build_graph(12, 3)
idx = {w: i for i, w in enumerate(space)}
def bits(m):
    out = []
    while m:
        b = m & -m; out.append(b.bit_length()-1); m ^= b
    return out
def pc(m): return bin(m).count('1')

code, S = json.load(open('/tmp/grind/cand_rle_482.json')), 0
for w in code: S |= 1 << idx[w]
NB = len(code)
log = lambda s: print('[chain4]', s, flush=True)
all_beats = []

for tag, d, m, tb in [('tier1 deg<=1 m=4', 1, 4, 300),
                      ('tier2 deg<=1 m=5', 1, 5, 600),
                      ('tier3 deg<=2 m=4', 2, 4, 2400)]:
    pool = build_pool(space, adj, S, idx, pc, max_deg=d)
    total = math.comb(len(pool), m) if len(pool) >= m else 0
    log('%s: pool=%d combos=%d' % (tag, len(pool), total))
    t0 = time.time()
    beats, solved, tmo = chain_attack(space, adj, S, idx, pc, bits, NB, pool,
                                      m=m, time_budget=tb, log=log,
                                      deadline_per_repair=2.0)
    log('%s DONE solved=%d tmo=%d beats=%d (%.0fs)' % (tag, solved, tmo, len(beats), time.time()-t0))
    if beats:
        all_beats += [{'tier': tag, 'beats': b} for b in beats]
        json.dump(all_beats, open('/tmp/grind/chain4_beats.json', 'w'))
        log('*** BEAT FOUND — verify 2-methods NOW ***')
print('chain4 ALL DONE beats=%d' % len(all_beats), flush=True)
json.dump(all_beats, open('/tmp/grind/chain4_beats.json', 'w'))
