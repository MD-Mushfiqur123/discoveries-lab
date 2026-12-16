import itertools
from collections import defaultdict

def build_graph(n, d):
    space = []
    for L in range(0, n+1):
        for tup in itertools.product((0, 1), repeat=L):
            space.append(''.join(map(str, tup)))
    NS = len(space)
    by_len = defaultdict(list)
    for i, w in enumerate(space): by_len[len(w)].append(i)
    adj = [0]*NS

    def del_variants(w, t):
        if t == 0: return {w}
        return set(''.join(c for k, c in enumerate(w) if k not in comb)
                   for comb in itertools.combinations(range(len(w)), t))

    def K_len(la, lb):
        return (la + lb - d)//2 + 1

    for L, ids in sorted(by_len.items()):
        K = K_len(L, L)
        if K <= 0:
            for a in range(len(ids)):
                for b in range(a+1, len(ids)):
                    adj[ids[a]] |= 1 << ids[b]; adj[ids[b]] |= 1 << ids[a]
            continue
        m = L - K
        groups = defaultdict(list)
        for i in ids:
            for v in del_variants(space[i], m):
                groups[v].append(i)
        for g in groups.values():
            for a in range(len(g)):
                for b in range(a+1, len(g)):
                    adj[g[a]] |= 1 << g[b]; adj[g[b]] |= 1 << g[a]

    for L in range(0, n):
        for g in range(1, min(d, n-L+1)):
            if L+g > n: continue
            K = K_len(L, L+g)
            if not by_len[L] or not by_len[L+g]: continue
            if K <= 0:
                for i in by_len[L]:
                    for j in by_len[L+g]:
                        adj[i] |= 1 << j; adj[j] |= 1 << i
                continue
            t = L - K
            vdict = defaultdict(list)
            for i in by_len[L]:
                for v in del_variants(space[i], t):
                    vdict[v].append(i)
            for j in by_len[L+g]:
                u = space[j]
                for v in del_variants(u, g+t):
                    if v in vdict:
                        for i in vdict[v]:
                            adj[i] |= 1 << j; adj[j] |= 1 << i
    return space, adj
