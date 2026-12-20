import json, math
from collections import Counter
import numpy as np
import pandas as pd

d = json.load(open('/workspace/sis/submission_v3.csv.sources.json'))
df = pd.read_csv('/workspace/sis/submission_v3.csv')
sc = {}
for n, g in df.groupby('n'):
    g = g.sort_values('square_id')
    r = np.abs(np.cos(g.angle.values))/2 + np.abs(np.sin(g.angle.values))/2
    L = max((g.x.values+r).max()-(g.x.values-r).min(), (g.y.values+r).max()-(g.y.values-r).min())
    sc[int(n)] = L/math.sqrt(n) - 1

worst = sorted(sc.items(), key=lambda kv: -kv[1])[:20]
print('worst 20 by per-puzzle score:')
for n, s in worst:
    print(f'  n={n} score={s:.3f} src={d[str(n)][1]}')
print('total score:', round(sum(sc.values()), 4))
big = sorted(((n, s) for n, s in sc.items() if n >= 500), key=lambda kv: -kv[1])[:10]
print('worst big-n (>=500):', [(n, round(s,3)) for n, s in big])
