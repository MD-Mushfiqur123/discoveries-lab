import json, sys
import pandas as pd

def side(xs, ys, angs):
    import math
    xsmin = xsmax = ysmin = ysmax = None
    for x, y, a in zip(xs, ys, angs):
        r = abs(math.cos(a))/2 + abs(math.sin(a))/2
        xsmin = x-r if xsmin is None else min(xsmin, x-r)
        xsmax = x+r if xsmax is None else max(xsmax, x+r)
        ysmin = y-r if ysmin is None else min(ysmin, y-r)
        ysmax = y+r if ysmax is None else max(ysmax, y+r)
    return max(xsmax-xsmin, ysmax-ysmin)

src, out = sys.argv[1], sys.argv[2]
df = pd.read_csv(src)
cands = {}
for n, g in df.groupby("n"):
    n = int(n)
    g = g.sort_values("square_id")
    L = side(g.x.values, g.y.values, g.angle.values)
    cands[str(n)] = {"side": repr(L), "squares": [[repr(x), repr(y), repr(a)] for x, y, a in zip(g.x, g.y, g.angle)]}
json.dump(cands, open(out, "w"))
print(out, "puzzles:", len(cands))
