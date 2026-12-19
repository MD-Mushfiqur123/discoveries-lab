/*
 * d2tabu.c — tabu/penalty local search for binary insertion-deletion codes,
 * bitset-accelerated. Finds SIZE binary words of length <= MAXLEN with
 * pairwise ID-distance >= D, seeded from a witness (e.g. Craftly's 16-word
 * D2-12-7 for the beat attempt to 17).
 *
 * Usage: d2tabu SIZE D MAXLEN SECONDS SEED.json OUT.json [RNG]
 * On success (cost = 0): writes OUT.json + prints "FOUND <size>" and exits 0.
 * ID-distance(x,y) = |x| + |y| - 2*LCS(x,y).
 *
 * Acceleration: the full universe compatibility graph (8190 x 8190 bits)
 * is built once; every conflict query is a popcount. When cost <= 2 an
 * EXHAUSTIVE 2-swap repair runs — if any pair replacement finishes the
 * code, it is found immediately.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>

#define MAXW 12
#define NU   8190            /* 2^1 + ... + 2^12 words of length 1..12 */
#define NB   ((NU + 63) / 64) /* 128 uint64 words per bitset */

static uint64_t adj[NU][NB];  /* adj[u][.] : universe words compatible with u */
static int ulen[NU];
static int SIZE, D, MAXLEN;

static int code[64];
static int ncode;
static long long tabu_until[NU];
static unsigned char frozen[64];
static int freelist[64];
static int nfree = 0;

static inline int u64_rng(uint64_t *s) {
    *s ^= *s << 13; *s ^= *s >> 7; *s ^= *s << 17;
    return (int)(*s & 0x7fffffff);
}

static int lcs_bits(uint16_t a, int la, uint16_t b, int lb) {
    int dp[13][13];
    for (int j = 0; j <= lb; j++) dp[0][j] = 0;
    for (int i = 1; i <= la; i++) {
        dp[i][0] = 0;
        int ai = (a >> (i-1)) & 1;
        for (int j = 1; j <= lb; j++) {
            if (ai == ((int)((b >> (j-1)) & 1))) dp[i][j] = dp[i-1][j-1] + 1;
            else dp[i][j] = dp[i-1][j] >= dp[i][j-1] ? dp[i-1][j] : dp[i][j-1];
        }
    }
    return dp[la][lb];
}


static inline void setbit(uint64_t *m, int i) { m[i >> 6] |= 1ULL << (i & 63); }
static inline void clrbit(uint64_t *m, int i) { m[i >> 6] &= ~(1ULL << (i & 63)); }

static uint64_t cm[NB];       /* membership mask of current code */

static void and_mask(uint64_t *out, const uint64_t *mem) {
    /* out = intersection of adj[w] over all w in mem = words compatible with every w */
    for (int k = 0; k < NB; k++) out[k] = ~0ULL;
    for (int k = 0; k < NB; k++) {
        uint64_t x = mem[k];
        while (x) {
            int w = (k << 6) + __builtin_ctzll(x);
            x &= x - 1;
            for (int t = 0; t < NB; t++) out[t] &= adj[w][t];
        }
    }
}

static int fits(int u, const uint64_t *mem) {
    /* u compatible with every word in mem */
    for (int k = 0; k < NB; k++)
        if (mem[k] & ~adj[u][k]) return 0;
    return 1;
}

static int cost_full(void) {
    /* count conflicting pairs inside cm: pair {u,v} conflicts iff v not in adj[u] */
    int idx[64], n = 0;
    for (int k = 0; k < NB; k++) {
        uint64_t x = cm[k];
        while (x) { idx[n++] = (k << 6) + __builtin_ctzll(x); x &= x - 1; }
    }
    int c = 0;
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++)
            if (!((adj[idx[i]][idx[j] >> 6] >> (idx[j] & 63)) & 1)) c++;
    return c;
}

static void write_witness(const char *path) {
    FILE *f = fopen(path, "w");
    if (!f) { fprintf(stderr, "cannot write %s\n", path); return; }
    fprintf(f, "[\n");
    for (int i = 0; i < ncode; i++) {
        int u = code[i];
        fprintf(f, "  \"");
        for (int k = 0; k < ulen[u]; k++) fputc('0' + ((int)(u - ((1 << ulen[u]) - 2)) >> k & 1), f);
        fprintf(f, "\"%s\n", i + 1 < ncode ? "," : "");
    }
    fprintf(f, "]\n");
    fclose(f);
}

int main(int argc, char **argv) {
    if (argc < 7) {
        fprintf(stderr, "usage: %s SIZE D MAXLEN SECONDS SEED.json OUT.json [RNG]\n", argv[0]);
        return 1;
    }
    SIZE = atoi(argv[1]); D = atoi(argv[2]); MAXLEN = atoi(argv[3]);
    int seconds = atoi(argv[4]);
    uint64_t rs = argc > 7 ? (uint64_t)atoll(argv[7]) : 88172645463325252ULL;
    if (!rs) rs = 88172645463325252ULL;

    int nw = 0;
    for (int L = 1; L <= MAXLEN; L++) {
        int base = (1 << L) - 2;
        for (int b = 0; b < (1 << L); b++) ulen[base + b] = L;
        nw += 1 << L;
    }
    if (nw > NU) { fprintf(stderr, "universe too big\n"); return 1; }

    /* build compatibility bitset */
    time_t tb = time(NULL);
    for (int u = 0; u < nw; u++) {
        int Lu = ulen[u];
        uint16_t bu = (uint16_t)(u - ((1 << Lu) - 2));
        for (int v = u; v < nw; v++) {
            int Lv = ulen[v];
            uint16_t bv = (uint16_t)(v - ((1 << Lv) - 2));
            if (Lu + Lv - 2 * lcs_bits(bu, Lu, bv, Lv) >= D) {
                setbit(adj[u], v);
                setbit(adj[v], u);
            }
        }
    }
    fprintf(stderr, "bitset built in %lds\n", (long)(time(NULL) - tb));

    /* load seed */
    {
        FILE *f = fopen(argv[5], "r");
        if (f) {
            static char buf[1 << 16];
            size_t n = fread(buf, 1, sizeof(buf) - 1, f);
            buf[n] = 0;
            fclose(f);
            for (size_t i = 0; i < n && ncode < SIZE; i++) {
                if (buf[i] != '"') continue;
                size_t j = i + 1;
                while (j < n && buf[j] != '"') j++;
                int L = (int)(j - i - 1);
                if (L < 1 || L > MAXLEN) { i = j; continue; }
                int b = 0, valid = 1;
                for (int k = 0; k < L; k++) {
                    if (buf[i+1+k] == '1') b |= 1 << k;
                    else if (buf[i+1+k] != '0') { valid = 0; break; }
                }
                if (valid) code[ncode++] = (1 << L) - 2 + b;
                i = j;
            }
        }
    }
    int nseed = ncode;
    int seed_ok = 1;
    for (int i = 0; i < nseed && seed_ok; i++)
        for (int j = i + 1; j < nseed && seed_ok; j++)
            if (!((adj[code[i]][code[j] >> 6] >> (code[j] & 63)) & 1)) seed_ok = 0;

    while (ncode < SIZE) {
        int u = u64_rng(&rs) % nw;
        int dup = 0;
        for (int i = 0; i < ncode; i++) if (code[i] == u) { dup = 1; break; }
        if (!dup) code[ncode++] = u;
    }

    memset(cm, 0, sizeof(cm));
    for (int i = 0; i < ncode; i++) setbit(cm, code[i]);
    int cost = cost_full();
    fprintf(stderr, "seed n=%d ok=%d cost=%d\n", nseed, seed_ok, cost);

    double T = 1.2, Tmin = 0.03;
    long long it = 0;
    time_t t0 = time(NULL);
    int bestcost = cost;
    int last_epoch = -1;
    int nrebuild = SIZE / 3 < 1 ? 1 : SIZE / 3;

    while (cost > 0 && (int)(time(NULL) - t0) < seconds) {
        it++;
        long long el = (long long)(time(NULL) - t0);
        long long cyc = el / 30;
        if (cyc != last_epoch) {
            last_epoch = cyc;
            memset(frozen, 0, sizeof(frozen));
            if (seed_ok && nseed >= SIZE - 1) {
                int picked = 0;
                while (picked < nrebuild) {
                    int i = u64_rng(&rs) % nseed;
                    if (!frozen[i]) { frozen[i] = 1; picked++; }
                }
            }
            nfree = 0;
            for (int i = 0; i < ncode; i++) if (!frozen[i]) freelist[nfree++] = i;
            T = 1.2;
        }
        T = T * 0.99995 < Tmin ? Tmin : T * 0.99995;

        if (cost <= 2 && (it & 4095) == 0) {
            /* exhaustive 2-swap repair via bitset intersection:
               u must fit everything except the two replaced words;
               v must fit everything incl. u  =>  v in AND of adj[w] over cm3 */
            int p = -1, q = -1;
            for (int a = 0; a < ncode && p < 0; a++)
                for (int b = a + 1; b < ncode; b++)
                    if (!((adj[code[a]][code[b] >> 6] >> (code[b] & 63)) & 1)) { p = a; q = b; break; }
            if (p >= 0) {
                int wp = code[p], wq = code[q];
                uint64_t cm2[NB];
                memcpy(cm2, cm, sizeof(cm2));
                clrbit(cm2, wp); clrbit(cm2, wq);
                int done = 0;
                for (int u = 0; u < nw && !done; u++) {
                    if ((cm2[u >> 6] >> (u & 63)) & 1) continue;
                    if (!fits(u, cm2)) continue;
                    uint64_t mu[NB];
                    memcpy(mu, cm2, sizeof(mu));
                    setbit(mu, u);
                    uint64_t m[NB];
                    and_mask(m, mu);
                    clrbit(m, u);
                    for (int k = 0; k < NB; k++) m[k] &= ~cm2[k];
                    for (int k = 0; k < NB && !done; k++) {
                        if (m[k]) {
                            int v = (k << 6) + __builtin_ctzll(m[k]);
                            code[p] = u; code[q] = v;
                            done = 1;
                        }
                    }
                }
                /* exhaustive-guided 3-swap: also free one more slot r */
                if (!done && (it & 65535) == 0) {
                    for (int tri = 0; tri < 8 && !done; tri++) {
                        int r = u64_rng(&rs) % ncode;
                        if (r == p || r == q) continue;
                        int wr = code[r];
                        uint64_t cm3[NB];
                        memcpy(cm3, cm2, sizeof(cm3));
                        clrbit(cm3, wr);
                        for (int u = 0; u < nw && !done; u++) {
                            if ((cm3[u >> 6] >> (u & 63)) & 1) continue;
                            if (!fits(u, cm3)) continue;
                            uint64_t mu[NB];
                            memcpy(mu, cm3, sizeof(mu));
                            setbit(mu, u);
                            uint64_t mv[NB];
                            and_mask(mv, mu);
                            clrbit(mv, u);
                            for (int k = 0; k < NB; k++) mv[k] &= ~cm3[k];
                            int vt[256], nv = 0;
                            for (int k = 0; k < NB && nv < 256; k++) {
                                uint64_t x = mv[k];
                                while (x && nv < 256) {
                                    vt[nv++] = (k << 6) + __builtin_ctzll(x);
                                    x &= x - 1;
                                }
                            }
                            for (int vi = 0; vi < nv && !done; vi++) {
                                int v = vt[vi];
                                uint64_t mw[NB];
                                for (int t = 0; t < NB; t++) mw[t] = mv[t] & adj[v][t];
                                clrbit(mw, v); clrbit(mw, u);
                                for (int k = 0; k < NB; k++) mw[k] &= ~cm3[k];
                                for (int k = 0; k < NB && !done; k++) {
                                    if (mw[k]) {
                                        int w = (k << 6) + __builtin_ctzll(mw[k]);
                                        code[p] = u; code[q] = v; code[r] = w;
                                        done = 1;
                                    }
                                }
                            }
                        }
                    }
                }
                if (done) {
                    memset(cm, 0, sizeof(cm));
                    for (int i = 0; i < ncode; i++) setbit(cm, code[i]);
                    cost = cost_full();
                    if (cost == 0) {
                        write_witness(argv[6]);
                        printf("FOUND %d\n", ncode);
                        fflush(stdout);
                        return 0;
                    }
                }
            }
        }

        if (nfree == 0) continue;
        int i = freelist[u64_rng(&rs) % nfree];
        int wi = code[i];

        if ((it & 63) == 0) {
            /* greedy burst: best of 256 sampled candidates */
            int bestu = -1, bestdc = 1000000;
            for (int k = 0; k < 256; k++) {
                int u = u64_rng(&rs) % nw;
                if (u == wi || ((cm[u >> 6] >> (u & 63)) & 1)) continue;
                uint64_t x[NB];
                for (int t = 0; t < NB; t++) x[t] = adj[u][t] & cm[t];
                clrbit(x, wi);
                int newc = 0, oldc = 0;
                for (int t = 0; t < NB; t++) {
                    uint64_t y = adj[wi][t] & cm[t];
                    newc += __builtin_popcountll(x[t]);
                    oldc += __builtin_popcountll(y);
                }
                int dc = oldc - newc;
                if (dc < bestdc) { bestdc = dc; bestu = u; }
            }
            if (bestu >= 0 && bestdc <= 0) {
                clrbit(cm, wi); setbit(cm, bestu);
                code[i] = bestu;
                cost += bestdc;
                tabu_until[wi] = it + 60 + u64_rng(&rs) % 60;
            }
        } else {
            /* annealing step */
            int u = u64_rng(&rs) % nw;
            if (u != wi && !((cm[u >> 6] >> (u & 63)) & 1) && tabu_until[u] <= it) {
                int newc = 0, oldc = 0;
                for (int t = 0; t < NB; t++) {
                    uint64_t x = adj[u][t] & cm[t];
                    if (t == (wi >> 6)) x &= ~(1ULL << (wi & 63));
                    newc += __builtin_popcountll(x);
                    oldc += __builtin_popcountll(adj[wi][t] & cm[t]);
                }
                /* adj counts COMPATIBILITY: delta conflicts = compat(wi) - compat(u) */
                int dc = oldc - newc;
                int acc = dc <= 0 || (double)u64_rng(&rs) / 2147483648.0 < exp(-dc / T);
                if (acc) {
                    clrbit(cm, wi); setbit(cm, u);
                    code[i] = u;
                    cost += dc;
                    tabu_until[wi] = it + 30 + u64_rng(&rs) % 30;
                }
            }
        }

        if (cost < bestcost) bestcost = cost;
        if (cost == 0) {
            write_witness(argv[6]);
            printf("FOUND %d\n", ncode);
            fflush(stdout);
            return 0;
        }
        if ((it & 0xfffff) == 0) {
            printf("it=%lld cost=%d best=%d T=%.3f t=%llds\n", it, cost, bestcost, T, el);
            fflush(stdout);
        }
    }
    printf("TIMEUP best=%d it=%lld\n", bestcost, it);
    return 2;
}
