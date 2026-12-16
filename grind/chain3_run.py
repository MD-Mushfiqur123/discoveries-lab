import sys, time, json
sys.path.insert(0, '/workspace/github__MD-Mushfiqur123__discoveries-lab/grind')
from dgraph import build_graph
from lab.chain_attacks import build_pool, chain_attack

space, adj = build_graph(12, 3)
NS = len(space)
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

pool = build_pool(space, adj, S, idx, pc, max_deg=2)
print('chain3 pool (deg<=2): %d words' % len(pool), flush=True)
log = lambda s: print('[chain3]', s, flush=True)
beats, solved, tmo = chain_attack(space, adj, S, idx, pc, bits, NB, pool,
                                  m=3, time_budget=3400, log=log,
                                  deadline_per_repair=1.5)
print('chain3 DONE solved=%d tmo=%d beats=%d' % (solved, tmo, len(beats)), flush=True)
json.dump(beats, open('/tmp/grind/chain3_beats.json', 'w'))
