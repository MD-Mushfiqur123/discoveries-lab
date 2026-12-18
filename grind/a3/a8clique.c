#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define NW 26
#define N 1616
#define BUDGET 10

static uint64_t clist[N][3];
static uint64_t adj[N][NW];
static int S[32], nS = 0;
static uint64_t U[3];
static long long nodes = 0;
static int bestgain = -7, bestsize = 0, bestusize = 8;
static int found = 0;
static int listsize[N];

static int popc3(const uint64_t *m) {
    return __builtin_popcountll(m[0]) + __builtin_popcountll(m[1]) + __builtin_popcountll(m[2]);
}

static void dfs(int start) {
    nodes++;
    if ((nodes & 0xFFFFFFFLL) == 0) {
        fprintf(stderr, "nodes=%lld nS=%d bestgain=%d\n", nodes, nS, bestgain);
    }
    int us = popc3(U);
    int gain = nS - us;
    if (gain > bestgain || (gain == bestgain && nS > bestsize)) {
        bestgain = gain; bestsize = nS; bestusize = us;
    }
    if (gain >= 1 && nS >= 2) {
        printf("FOUND: |S|=%d |U|=%d gain=%d\nS:", nS, us, gain);
        for (int t = 0; t < nS; t++) printf(" %d", S[t]);
        printf("\nNODES %lld\n", nodes);
        found = 1;
        return;
    }
    if (found) return;
    for (int w = start; w < N; w++) {
        if (listsize[w] + 0 > BUDGET) continue;
        uint64_t nu[3] = { U[0] | clist[w][0], U[1] | clist[w][1], U[2] | clist[w][2] };
        if (popc3(nu) > BUDGET) continue;
        int ok = 1;
        for (int t = 0; t < nS; t++) {
            int s = S[t];
            if (!((adj[s][w >> 6] >> (w & 63)) & 1)) { ok = 0; break; }
        }
        if (!ok) continue;
        uint64_t keep0 = U[0], keep1 = U[1], keep2 = U[2];
        U[0] = nu[0]; U[1] = nu[1]; U[2] = nu[2];
        S[nS++] = w;
        dfs(w + 1);
        nS--;
        U[0] = keep0; U[1] = keep1; U[2] = keep2;
        if (found) return;
    }
}

int main(void) {
    FILE *f = fopen("cliques/clists.bin", "rb");
    if (!f || fread(clist, 24, N, f) != N) { fprintf(stderr, "cl read fail\n"); return 1; }
    fclose(f);
    f = fopen("cliques/cadj.bin", "rb");
    if (!f || fread(adj, NW * 8, N, f) != N) { fprintf(stderr, "adj read fail\n"); return 1; }
    fclose(f);
    for (int i = 0; i < N; i++) listsize[i] = popc3(clist[i]);
    dfs(0);
    if (!found)
        printf("RESULT: no compatible set with gain>=1 within budget %d; bestgain=%d (|S|=%d,|U|=%d); nodes=%lld\n",
               BUDGET, bestgain, bestsize, bestusize, nodes);
    return 0;
}
