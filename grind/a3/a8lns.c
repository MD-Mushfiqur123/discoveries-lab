#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

#define N 1792
#define W64 28
#define MAXM 1616
#define MW 26

static uint64_t mask[N][W64];
static char words[N][9];
static int chosen[N];
static uint64_t keep[W64];
static int total = 0;

static uint64_t rngs;
static uint64_t rnd(void) {
    rngs ^= rngs << 13; rngs ^= rngs >> 7; rngs ^= rngs << 17;
    return rngs;
}

static void set_keep(void) {
    memset(keep, 0, sizeof(keep));
    for (int i = 0; i < N; i++) if (chosen[i]) keep[i >> 6] |= 1ULL << (i & 63);
}

static int support(int i, int *pos) {
    int c = 0;
    for (int k = 0; k < 8; k++) if (words[i][k] != '0') pos[c++] = k;
    return c;
}

static uint64_t cadj[MAXM][MW];
static int bestset[MAXM], curset[MAXM], bestsz, nodecap, nodes, target;

static void bb_update(int *cand, int depth) {
    if (depth > bestsz) {
        bestsz = depth;
        memcpy(bestset, curset, depth * sizeof(int));
    }
}

static void bb(int *cand, int *live, int nlive, int depth) {
    int frames = 0;
    while (1) {
        if (bestsz >= target) return;
        if (nodes++ > nodecap) return;
        if (depth + nlive <= bestsz) return;
        if (nlive == 0) { bb_update(cand, depth); return; }
        int v = live[0];
        for (int t = 0; t < depth; t++)
            if (curset[t] == v) break;
        int rest2[MAXM], nr2 = 0;
        for (int i = 1; i < nlive; i++) {
            int u = live[i];
            if (!((cadj[v][u >> 6] >> (u & 63)) & 1)) rest2[nr2++] = u;
        }
        curset[depth] = v;
        bb(cand, rest2, nr2, depth + 1);
        live++;
        nlive--;
        if (depth + nlive <= bestsz) return;
        if (++frames > 4000000) return;
    }
}

static int greedy_mis(int *cand, int m, int *out) {
    char alive[MAXM];
    int deg[MAXM];
    for (int i = 0; i < m; i++) {
        alive[i] = 1; deg[i] = 0;
        for (int j = 0; j < m; j++)
            if (j != i && ((cadj[i][j >> 6] >> (j & 63)) & 1)) deg[i]++;
    }
    int cnt = 0;
    for (int r = 0; r < m; r++) {
        int bv = -1;
        for (int i = 0; i < m; i++) if (alive[i] && (bv < 0 || deg[i] < deg[bv])) bv = i;
        if (bv < 0) break;
        out[cnt++] = bv;
        alive[bv] = 0;
        for (int j = 0; j < m; j++)
            if (alive[j] && ((cadj[bv][j >> 6] >> (j & 63)) & 1)) alive[j] = 0;
    }
    return cnt;
}

static void save_best(const char *tag) {
    char path[256];
    snprintf(path, sizeof(path), "best_%s.json", tag);
    FILE *f = fopen(path, "w");
    fprintf(f, "[");
    int first = 1;
    for (int i = 0; i < N; i++) if (chosen[i]) {
        if (!first) fprintf(f, ",");
        fprintf(f, "\"%s\"", words[i]);
        first = 0;
    }
    fprintf(f, "]");
    fclose(f);
}

static int cand[MAXM];
static int U[MAXM];

static int check_invariant(int iters) {
    int cnt = 0;
    static uint64_t kk[W64];
    memset(kk, 0, sizeof(kk));
    for (int i = 0; i < N; i++) if (chosen[i]) {
        cnt++;
        kk[i >> 6] |= 1ULL << (i & 63);
    }
    int viol = 0;
    for (int i = 0; i < N; i++) if (chosen[i] && (mask[i][i>>6] & (1ULL << (i&63))) ) {
        /* own bit always set; count conflicts: word i conflicts with chosen j != i */
    }
    for (int i = 0; i < N; i++) if (chosen[i]) {
        for (int q = 0; q < W64; q++) {
            uint64_t mm = mask[i][q] & kk[q];
            if (q == (i >> 6)) mm &= ~(1ULL << (i & 63));
            if (mm) { viol++; break; }
        }
    }
    if (cnt != total || viol > 0) {
        fprintf(stderr, "[INVARIANT FAIL] iters=%d count=%d total=%d viol=%d\n", iters, cnt, total, viol);
        FILE *g = fopen("badset.json", "w");
        fprintf(g, "[");
        int f2 = 1;
        for (int i = 0; i < N; i++) if (chosen[i]) { if (!f2) fprintf(g, ","); fprintf(g, "\"%s\"", words[i]); f2 = 0; }
        fprintf(g, "]");
        fclose(g);
        return 0;
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: a8lns GRAPH SECONDS TAG [SEED.json] [RNG]\n"); return 1; }
    FILE *f = fopen(argv[1], "rb");
    if (!f) { fprintf(stderr, "no graph\n"); return 1; }
    static uint64_t gmask[N][W64];
    uint32_t hdr[2];
    if (fread(hdr, 4, 2, f) != 2 || hdr[0] != N || hdr[1] != W64) { fprintf(stderr, "bad header %u %u\n", hdr[0], hdr[1]); return 1; }
    if (fread(gmask, 8, (size_t)N * W64, f) != (size_t)N * W64) { fprintf(stderr, "graph short\n"); return 1; }
    fclose(f);
    char wpath[300];
    snprintf(wpath, sizeof(wpath), "%s.words", argv[1]);
    f = fopen(wpath, "r");
    for (int i = 0; i < N; i++) fscanf(f, "%8s", words[i]);
    fclose(f);
    for (int i = 0; i < N; i++) {
        for (int k = 0; k < W64; k++)
            mask[i][k] = gmask[i][k];
        mask[i][i >> 6] |= 1ULL << (i & 63);
    }

    rngs = (argc > 5) ? strtoull(argv[5], 0, 10) : 12345;
    if (!rngs) rngs = 12345;

    if (argc > 4) {
        f = fopen(argv[4], "rb");
        if (f) {
            static char buf[65536];
            int bl = fread(buf, 1, 65535, f);
            buf[bl] = 0;
            fclose(f);
            for (int i = 0; i + 8 <= bl; i++) {
                int ok = 1;
                for (int t = 0; t < 8; t++) if (buf[i + t] < '0' || buf[i + t] > '2') { ok = 0; break; }
                if (!ok) continue;
                if (i > 0 && buf[i - 1] >= '0' && buf[i - 1] <= '2') continue;
                if (i + 8 < bl && buf[i + 8] >= '0' && buf[i + 8] <= '2') continue;
                char w[9];
                memcpy(w, buf + i, 8); w[8] = 0;
                for (int j = 0; j < N; j++) if (!strcmp(words[j], w) && !chosen[j]) { chosen[j] = 1; total++; break; }
            }
        }
    }
    set_keep();
    fprintf(stderr, "[lns] seed=%d\n", total);
    save_best(argv[3]);

    time_t start = time(0);
    int deadline = start + atoi(argv[2]);
    long iters = 0, improved = 0, moved = 0, failed = 0;
    int pos[8];
    int out[MAXM];
    int live[MAXM];
    int rest2[MAXM];

    while (time(0) < deadline) {
        iters++;
        uint64_t r = rnd();
        int k = ((r & 63) < 40) ? 6 : (((r & 63) < 56) ? 7 : 5);
        int perm[8] = {0,1,2,3,4,5,6,7};
        for (int i = 7; i > 0; i--) { int j = rnd() % (i + 1); int t = perm[i]; perm[i] = perm[j]; perm[j] = t; }

        int nU = 0;
        for (int i = 0; i < N; i++) {
            if (!chosen[i]) continue;
            int sp = support(i, pos), in = 1;
            for (int t = 0; t < sp && in; t++) {
                in = 0;
                for (int q = 0; q < k; q++) if (perm[q] == pos[t]) { in = 1; break; }
            }
            if (in) U[nU++] = i;
        }
        if (nU == 0) continue;
        for (int t = 0; t < nU; t++) { chosen[U[t]] = 0; keep[U[t] >> 6] &= ~(1ULL << (U[t] & 63)); }
        total -= nU;

        int m = 0;
        for (int j = 0; j < N; j++) {
            if (chosen[j]) continue;
            int freej = 1;
            for (int kk = 0; kk < W64; kk++) if (mask[j][kk] & keep[kk]) { freej = 0; break; }
            if (freej) cand[m++] = j;
        }
        memset(cadj, 0, sizeof(uint64_t) * (size_t)m * MW);
        for (int i = 0; i < m; i++)
            for (int j = i + 1; j < m; j++)
                if ((mask[cand[i]][cand[j] >> 6] >> (cand[j] & 63)) & 1) {
                    cadj[i][j >> 6] |= 1ULL << (j & 63);
                    cadj[j][i >> 6] |= 1ULL << (i & 63);
                }
        int g = greedy_mis(cand, m, out);
        bestsz = g;
        memcpy(bestset, out, g * sizeof(int));
        nodes = 0;
        nodecap = 3000000;
        target = nU + 1;
        for (int i = 0; i < m; i++) live[i] = i;
        bb(cand, live, m, 0);
        int got = bestsz;
        int gain = got - nU;
        int anneal = (gain == -1 && (rnd() & 7) == 0);
        if (gain > 0) {
            for (int t = 0; t < got; t++) chosen[cand[bestset[t]]] = 1;
            total += got;
            improved++;
            fprintf(stderr, "[lns] NEW BEST %d (iters=%ld hole=%d gain=%d t=%lds)\n", total, iters, nU, gain, time(0) - start);
            save_best(argv[3]);
            if (!check_invariant((int)iters)) { printf("INVFAIL %d\n", total); return 2; }
            if (total >= 177) { printf("FOUND %d\n", total); return 0; }
        } else if (anneal) {
            for (int t = 0; t < got; t++) chosen[cand[bestset[t]]] = 1;
            total += got;
            moved++;
        } else if (gain == 0) {
            for (int t = 0; t < got; t++) chosen[cand[bestset[t]]] = 1;
            total += got;
            moved++;
            if (!check_invariant((int)iters)) { printf("INVFAIL-move %d\n", total); return 2; }
        } else {
            for (int t = 0; t < nU; t++) chosen[U[t]] = 1;
            total += nU;
            failed++;
        }
        set_keep();
        if (iters % 200 == 0)
            fprintf(stderr, "[lns] iters=%ld best=%d moved=%ld improved=%ld failed=%ld\n", iters, total, moved, improved, failed);
    }
    fprintf(stderr, "[lns] done best=%d iters=%ld\n", total, iters);
    save_best(argv[3]);
    return 0;
}
