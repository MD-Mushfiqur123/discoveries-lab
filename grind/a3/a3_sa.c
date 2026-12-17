#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>

#define N 10
#define W 6
#define NS 210
#define NVAL 64
#define NPAIR 224

static int SUP[NS][W];
static int inter[NS][NS];
static int shA[NS][NS][5], shB[NS][NS][5];
static unsigned char vals[NVAL][W];
static unsigned char pairs[NPAIR][2][W];

static unsigned char st[NS];
static unsigned char v1[NS][W], v2[NS][W];

static unsigned long long rngs;
static inline unsigned long long rnd64(void){
    rngs ^= rngs << 13; rngs ^= rngs >> 7; rngs ^= rngs << 17; return rngs;
}
static inline int rnd(int m){ return (int)(rnd64() % (unsigned long long)m); }

static inline int cross_conf(int i, int j){
    int c = inter[i][j];
    if (c <= 3) return 0;
    int conf = 0;
    int na = (st[i]==2)?2:(st[i]==1?1:0);
    int nb = (st[j]==2)?2:(st[j]==1?1:0);
    for (int a = 0; a < na; a++){
        const unsigned char *va = a ? v2[i] : v1[i];
        for (int b = 0; b < nb; b++){
            const unsigned char *vb = b ? v2[j] : v1[j];
            int ad = 0;
            for (int t = 0; t < c; t++) ad += (va[shA[i][j][t]] != vb[shB[i][j][t]]);
            if (c == 4){ if (ad == 0) conf++; }
            else { if (ad <= 2) conf++; }
        }
    }
    return conf;
}

static int support_conf(int i){
    if (!st[i]) return 0;
    int c = 0;
    for (int j = 0; j < NS; j++){
        if (j == i || !st[j]) continue;
        c += (i < j) ? cross_conf(i, j) : cross_conf(j, i);
    }
    return c;
}

static int total_conf(void){
    int c = 0;
    for (int i = 0; i < NS; i++){
        if (!st[i]) continue;
        for (int j = i+1; j < NS; j++)
            if (st[j]) c += cross_conf(i, j);
    }
    return c;
}

static int csize(void){
    int s = 0;
    for (int i = 0; i < NS; i++) s += st[i] ? (st[i]==2 ? 2 : 1) : 0;
    return s;
}

int main(int argc, char **argv){
    unsigned long long SECONDS = argc > 1 ? strtoull(argv[1], 0, 10) : 14400ULL;
    const char *tag = argc > 2 ? argv[2] : "c1";
    rngs = 0x9E3779B97F4A7C15ULL ^ (unsigned long long)tag[0] * 1315423911ULL ^ ((unsigned long long)(tag[1]?tag[1]:43) << 8);
    if (!rngs) rngs = 88172645463325252ULL;

    int idx = 0;
    for (int a = 0; a < (1<<N); a++){
        int bc = __builtin_popcount(a);
        if (bc != W) continue;
        int t = 0;
        for (int p = 0; p < N; p++) if (a >> p & 1) SUP[idx][t++] = p;
        idx++;
    }
    for (int i = 0; i < NS; i++)
        for (int j = 0; j < NS; j++){
            int c = 0;
            for (int t = 0; t < W; t++)
                for (int u = 0; u < W; u++)
                    if (SUP[i][t] == SUP[j][u]) c++;
            inter[i][j] = c;
        }
    for (int i = 0; i < NS; i++)
        for (int j = i+1; j < NS; j++){
            if (inter[i][j] != 4 && inter[i][j] != 5) continue;
            int na = 0, nb = 0;
            for (int t = 0; t < W; t++)
                for (int u = 0; u < W; u++)
                    if (SUP[i][t] == SUP[j][u]){ shA[i][j][na++] = t; shB[i][j][nb++] = u; }
        }
    for (int v = 0; v < NVAL; v++)
        for (int t = 0; t < W; t++) vals[v][t] = (v >> t) & 1;
    int np = 0;
    for (int v = 0; v < NVAL; v++){
        unsigned char comp[W];
        for (int t = 0; t < W; t++) comp[t] = 1 - vals[v][t];
        int lt = 0;
        for (int t = 0; t < W; t++) if (vals[v][t] != comp[t]){ lt = vals[v][t] < comp[t]; break; }
        if (lt){ memcpy(pairs[np][0], vals[v], W); memcpy(pairs[np][1], comp, W); np++; }
        for (int keep = 0; keep < W; keep++){
            unsigned char w2[W];
            for (int t = 0; t < W; t++) w2[t] = (t == keep) ? vals[v][t] : 1 - vals[v][t];
            lt = 0;
            for (int t = 0; t < W; t++) if (vals[v][t] != w2[t]){ lt = vals[v][t] < w2[t]; break; }
            if (lt){ memcpy(pairs[np][0], vals[v], W); memcpy(pairs[np][1], w2, W); np++; }
        }
    }
    for (int p = 0; p < np; p++){
        int d = 0;
        for (int t = 0; t < W; t++) d += pairs[p][0][t] != pairs[p][1][t];
        if (d < 5){ fprintf(stderr, "BAD PAIR dist=%d\n", d); return 1; }
    }
    if (np != NPAIR){ fprintf(stderr, "pair count %d\n", np); return 1; }

    memset(st, 0, sizeof st);
    double T = 2.0;
    const double COOL = 0.99993;
    int best = -1;
    unsigned char bst[NS], bv1[NS][W], bv2[NS][W];
    time_t t0 = time(0);
    unsigned long long it = 0, since_save = 0;
    char fnj[256]; snprintf(fnj, sizeof fnj, "/tmp/grind-a3/best_%s.json", tag);
    while ((unsigned long long)(time(0) - t0) < SECONDS){
        it++; since_save++;
        T *= COOL; if (T < 0.02) T = 0.02;
        if (T <= 0.020001 && best > 0){
            memcpy(st, bst, NS); memcpy(v1, bv1, sizeof v1); memcpy(v2, bv2, sizeof v2);
            int k = 3 + rnd(5);
            for (int q = 0; q < k; q++){
                int i = rnd(NS);
                int r = rnd(100);
                if (r < 30) st[i] = 0;
                else if (r < 65){ st[i] = 1; memcpy(v1[i], vals[rnd(NVAL)], W); }
                else { int p = rnd(NPAIR); st[i] = 2; memcpy(v1[i], pairs[p][0], W); memcpy(v2[i], pairs[p][1], W); }
            }
            T = 0.30;
        }
        int i = rnd(NS);
        unsigned char ost = st[i];
        unsigned char ov1[W], ov2[W];
        memcpy(ov1, v1[i], W); memcpy(ov2, v2[i], W);
        int osc = support_conf(i);
        int oldsz = ost ? (ost==2?2:1) : 0;
        int r = rnd(100);
        if (r < 15){ st[i] = 0; }
        else if (r < 50){
            st[i] = 1;
            memcpy(v1[i], vals[rnd(NVAL)], W);
        } else {
            int p = rnd(NPAIR);
            st[i] = 2;
            memcpy(v1[i], pairs[p][0], W); memcpy(v2[i], pairs[p][1], W);
        }
        int nsz = st[i] ? (st[i]==2?2:1) : 0;
        int nsc = support_conf(i);
        int dE = (nsc - osc) - (nsz - oldsz);
        int take = dE <= 0 || (double)(rnd64() >> 11) / 9007199254740992.0 < exp(-dE / T);
        if (!take){
            st[i] = ost; memcpy(v1[i], ov1, W); memcpy(v2[i], ov2, W);
        }
        if (since_save >= 300000){
            since_save = 0;
            if (total_conf() == 0){
                int s = csize();
                if (s > best){
                    best = s;
                    memcpy(bst, st, NS); memcpy(bv1, v1, sizeof v1); memcpy(bv2, v2, sizeof v2);
                    FILE *f = fopen(fnj, "w");
                    fprintf(f, "[");
                    int first = 1;
                    for (int k = 0; k < NS; k++){
                        if (!bst[k]) continue;
                        int cnt = bst[k]==2 ? 2 : 1;
                        for (int m = 0; m < cnt; m++){
                            char word[N+1];
                            for (int q = 0; q < N; q++) word[q] = '0';
                            word[N] = 0;
                            const unsigned char *v = m ? bv2[k] : bv1[k];
                            for (int t = 0; t < W; t++) word[SUP[k][t]] = '1' + v[t];
                            fprintf(f, "%s\"%s\"", first ? "" : ",", word); first = 0;
                        }
                    }
                    fprintf(f, "]");
                    fclose(f);
                    fprintf(stderr, "[%s] VALID size=%d T=%.3f it=%llu (%llus)\n", tag, best, T, it, (unsigned long long)(time(0)-t0));
                }
            }
        }
        if (it % 5000000 == 0)
            fprintf(stderr, "[%s] it=%llu size=%d conf=%d T=%.3f (%llus)\n", tag, it, csize(), total_conf(), T, (unsigned long long)(time(0)-t0));
    }
    fprintf(stderr, "[%s] done best=%d\n", tag, best);
    return 0;
}
