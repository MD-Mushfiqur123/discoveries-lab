import json, time
from dgraph import build_graph
exec(open('/tmp/grind/three_removal.py').read().split("t0 = time.time()")[0].replace("print('exhaustive", "#print('exhaustive"))
t0 = time.time()
beats = []; solved = 0; tmo = 0
degS = [(pc(adj[v] & S), v) for v in Slist]
degS.sort()
order = [v for _, v in degS]
P = 40
print('exhaustive 4-removal on %d lowest-degree words: %d quads' % (P, 1), flush=True)
import itertools
cnt = 0
for quad in itertools.combinations(range(P), 4):
    if time.time()-t0 > 3500: break
    Skeep = S
    for t in quad: Skeep &= ~(1 << order[t])
    sz, ok = exact_refill(Skeep, time.time() + 1.0)
    if ok: solved += 1
    else: tmo += 1
    if sz > NB:
        beats.append(([space[order[t]] for t in quad], sz))
        print('*** BEAT: 4-removal -> %d' % sz, flush=True)
    cnt += 1
    if cnt % 5000 == 0:
        print('quads=%d solved=%d tmo=%d beats=%d (%.0fs)' % (cnt, solved, tmo, len(beats), time.time()-t0), flush=True)
print('DONE quads=%d solved=%d tmo=%d beats=%d time=%.0fs' % (cnt, solved, tmo, len(beats), time.time()-t0), flush=True)
json.dump(beats, open('/tmp/grind/four_removal_beats.json', 'w'))
