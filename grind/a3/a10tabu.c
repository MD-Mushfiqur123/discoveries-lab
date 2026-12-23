#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <math.h>

#define NMAX 131072
#define MWMAX 2048

static int NN, WW, WLEN, TARGET;
static uint64_t *adj;
#define ADJ(i, k) adj[(size_t)(i) * (size_t)WW + (k)]
static char words[NMAX][16];
static int inS[NMAX], members[NMAX], mpos[NMAX], mcount = 0;
static int confcnt[NMAX];
static int tabuUntil[NMAX];
static uint64_t rngs = 88172645463325252ULL;
static long gcost = 0;
static long itersSinceBest = 0;
static long kicks = 0;
#define KICK_BASE 60000000L

static inline uint64_t rnd(void) {
    rngs ^= rngs << 13; rngs ^= rngs >> 7; rngs ^= rngs << 17;
    return rngs;
}

static inline int conf_with_set(int w) {
    int c = 0;
    for (int t = 0; t < mcount; t++)
        if ((ADJ(w, members[t] >> 6) >> (members[t] & 63)) & 1) c++;
    return c;
}

static inline int pair_conf(int a, int b) {
    return (int)((ADJ(a, b >> 6) >> (b & 63)) & 1);
}

static void add_word(int w) {
    members[mcount] = w;
    mpos[w] = mcount;
    inS[w] = 1;
    mcount++;
}

static void del_pos(int p) {
    int w = members[p];
    members[p] = members[--mcount];
    mpos[members[p]] = p;
    inS[w] = 0;
}

static int try_repair(void) {
    int C[8], nC = 0;
    for (int t = 0; t < mcount && nC < 8; t++)
        if (confcnt[members[t]] > 0) C[nC++] = members[t];
    if (nC == 0 || nC > 4) return 0;
    for (int a = 0; a < nC; a++) {
        for (int x = 0; x < NN; x++) {
            if (inS[x]) continue;
            int c = 0;
            for (int t = 0; t < mcount && !c; t++) {
                int m2 = members[t];
                if (m2 == C[a]) continue;
                if ((ADJ(x, m2 >> 6) >> (m2 & 63)) & 1) c = 1;
            }
            if (!c) {
                int p = mpos[C[a]];
                del_pos(p);
                add_word(x);
                return 1;
            }
        }
    }
    if (nC >= 2) {
        for (int side = 0; side < 2; side++) {
            int pk = C[side];
            for (int t2 = 0; t2 < mcount; t2++) {
                int r = members[t2];
                if (r == C[0] || r == C[1]) continue;
                static int fr[NMAX];
                int nf = 0;
                for (int x = 0; x < NN; x++) {
                    if (inS[x] || x == pk || x == r) continue;
                    int c = 0;
                    for (int t = 0; t < mcount && !c; t++) {
                        int m2 = members[t];
                        if (m2 == pk || m2 == r) continue;
                        if ((ADJ(x, m2 >> 6) >> (m2 & 63)) & 1) c = 1;
                    }
                    if (!c) fr[nf++] = x;
                }
                for (int i = 0; i < nf; i++)
                    for (int j2 = i + 1; j2 < nf; j2++)
                        if (!pair_conf(fr[i], fr[j2])) {
                            int p1 = mpos[pk], p2 = mpos[r];
                            del_pos(p1 > p2 ? p1 : p2);
                            del_pos(p1 > p2 ? p2 : p1);
                            add_word(fr[i]);
                            add_word(fr[j2]);
                            return 1;
                        }
                if (nf >= 3) {
                    int g1 = -1, g2 = -1, g3 = -1;
                    g1 = 0;
                    for (int i = 1; i < nf && g2 < 0; i++)
                        if (!pair_conf(fr[i], fr[g1])) g2 = i;
                    if (g2 >= 0)
                        for (int i = g2 + 1; i < nf && g3 < 0; i++)
                            if (!pair_conf(fr[i], fr[g1]) && !pair_conf(fr[i], fr[g2])) g3 = i;
                    if (g3 >= 0) {
                        int p1 = mpos[pk], p2 = mpos[r];
                        del_pos(p1 > p2 ? p1 : p2);
                        del_pos(p1 > p2 ? p2 : p1);
                        add_word(fr[g1]);
                        add_word(fr[g2]);
                        add_word(fr[g3]);
                        return 1;
                    }
                }
            }
        }
    }
    for (int a = 0; a < nC; a++) {
        for (int b = a + 1; b < nC; b++) {
            static int fr[NMAX];
            int nf = 0;
            for (int x = 0; x < NN; x++) {
                if (inS[x] || x == C[a] || x == C[b]) continue;
                int c = 0;
                for (int t = 0; t < mcount && !c; t++) {
                    int m2 = members[t];
                    if (m2 == C[a] || m2 == C[b]) continue;
                    if ((ADJ(x, m2 >> 6) >> (m2 & 63)) & 1) c = 1;
                }
                if (!c) fr[nf++] = x;
            }
            for (int i = 0; i < nf; i++)
                for (int j2 = i + 1; j2 < nf; j2++)
                    if (!pair_conf(fr[i], fr[j2])) {
                        int p1 = mpos[C[a]], p2 = mpos[C[b]];
                        del_pos(p1 > p2 ? p1 : p2);
                        del_pos(p1 > p2 ? p2 : p1);
                        add_word(fr[i]);
                        add_word(fr[j2]);
                        return 1;
                    }
        }
    }
    return 0;
}


static long exact_recompute(void) {
    long c = 0;
    for (int t = 0; t < mcount; t++) {
        confcnt[members[t]] = conf_with_set(members[t]);
        c += confcnt[members[t]];
    }
    return c / 2;
}

/* a10 kick: ruin & recreate — drop k words (conflict-biased), greedily refill
 * with randomization. Escapes the fixed-size swap valley that a9 could not. */
static void do_kick(void) {
    int k = 2 + (int)(rnd() % 7);
    if (k > mcount / 4) k = mcount / 4;
    for (int i = 0; i < k && mcount > 4; i++) {
        int p, nbad = 0, badlist[64];
        for (int t = 0; t < mcount && nbad < 64; t++)
            if (confcnt[members[t]] > 0) badlist[nbad++] = t;
        if (nbad > 0 && (rnd() & 1)) p = badlist[rnd() % nbad];
        else p = (int)(rnd() % mcount);
        del_pos(p);
    }
    while (mcount < TARGET) {
        int bestc = 1 << 30, pick[64], npick = 0;
        for (int x = 0; x < NN; x++) {
            if (inS[x]) continue;
            int c = conf_with_set(x);
            if (c < bestc) { bestc = c; npick = 1; pick[0] = x; }
            else if (c == bestc && npick < 64) pick[npick++] = x;
        }
        if (npick == 0) { int w = (int)(rnd() % NN); if (!inS[w]) add_word(w); }
        else add_word(pick[rnd() % npick]);
    }
    memset(tabuUntil, 0, sizeof tabuUntil);
    gcost = exact_recompute();
    kicks++;
    itersSinceBest = 0;
    fprintf(stderr, "[tabu] KICK #%ld dropped=%d cost=%d size=%d\n",
            kicks, k, (int)gcost, mcount);
}

static void save_code(const char *tag) {
    char path[256];
    snprintf(path, sizeof path, "tabu_%s.json", tag);
    FILE *f = fopen(path, "w");
    fprintf(f, "[");
    for (int t = 0; t < mcount; t++) fprintf(f, "%s\"%s\"", t ? "," : "", words[members[t]]);
    fprintf(f, "]");
    fclose(f);
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: a9tabu GRAPH SECONDS TAG SEED.json TARGET [RNG]\n"); return 1; }
    int tlim = atoi(argv[2]);
    const char *tag = argv[3];
    TARGET = atoi(argv[5]);
    if (argc > 6) { rngs = strtoull(argv[6], 0, 10); if (!rngs) rngs = 88172645463325252ULL; }

    FILE *f = fopen(argv[1], "rb");
    if (!f) { fprintf(stderr, "no graph\n"); return 1; }
    uint32_t hdr[2];
    if (fread(hdr, 4, 2, f) != 2) return 1;
    NN = hdr[0]; WW = hdr[1];
    if (NN > NMAX || WW > MWMAX) { fprintf(stderr, "graph too big (%d > %d or %d > %d)\n", NN, NMAX, WW, MWMAX); return 1; }
    adj = malloc((size_t)NN * (size_t)WW * 8);
    if (!adj) { fprintf(stderr, "oom\n"); return 1; }
    for (int i = 0; i < NN; i++)
        if (fread(adj + (size_t)i * (size_t)WW, 8, WW, f) != (size_t)WW) { fprintf(stderr, "graph short\n"); return 1; }
    fclose(f);
    char wpath[300];
    snprintf(wpath, sizeof wpath, "%s.words", argv[1]);
    f = fopen(wpath, "r");
    for (int i = 0; i < NN; i++) fscanf(f, "%15s", words[i]);
    WLEN = strlen(words[0]);
    fclose(f);

    static char seedbuf[1 << 20];
    int bl = 0;
    f = fopen(argv[4], "rb");
    if (f) {
        bl = (int)fread(seedbuf, 1, sizeof seedbuf - 1, f);
        seedbuf[bl] = 0;
        fclose(f);
    }
    for (int i = 0; i + WLEN <= bl; i++) {
        int ok = seedbuf[i] >= '0' && seedbuf[i] <= '2';
        for (int t = 1; ok && t < WLEN; t++) ok = seedbuf[i + t] >= '0' && seedbuf[i + t] <= '2';
        if (!ok) continue;
        if (i > 0 && seedbuf[i - 1] >= '0' && seedbuf[i - 1] <= '2') continue;
        if (i + WLEN < bl && seedbuf[i + WLEN] >= '0' && seedbuf[i + WLEN] <= '2') continue;
        for (int j = 0; j < NN; j++)
            if ((int)strlen(words[j]) == WLEN && !strncmp(words[j], seedbuf + i, WLEN)) {
                if (!inS[j]) add_word(j);
                break;
            }
    }
    /* quoted-token loader: exact-match JSON string tokens (variable-length words OK) */
    for (int i = 0; i < bl; i++) {
        if (seedbuf[i] != '"') continue;
        int q = i + 1;
        while (q < bl && seedbuf[q] != '"') q++;
        if (q >= bl) break;
        int tl = q - i - 1;
        if (tl == 0 || (tl == 1 && seedbuf[i + 1] == '-')) {
            for (int j = 0; j < NN; j++)
                if (words[j][0] == '-' && words[j][1] == 0) {
                    if (!inS[j]) add_word(j);
                    break;
                }
        } else if (tl > 0 && tl < 16)
            for (int j = 0; j < NN; j++)
                if ((int)strlen(words[j]) == tl && !strncmp(words[j], seedbuf + i + 1, tl)) {
                    if (!inS[j]) add_word(j);
                    break;
                }
        i = q;
    }
    fprintf(stderr, "[tabu] seed=%d target=%d\n", mcount, TARGET);
    while (mcount < TARGET) {
        int bestc = 1 << 30, pick = -1;
        for (int x = 0; x < NN; x++) {
            if (inS[x]) continue;
            int c = conf_with_set(x);
            if (c < bestc) { bestc = c; pick = x; }
        }
        if (pick < 0) break;
        add_word(pick);
    }
    while (mcount > TARGET) del_pos((int)(rnd() % mcount));

    long cost = 0;
    for (int t = 0; t < mcount; t++) cost += conf_with_set(members[t]);
    cost /= 2;
    fprintf(stderr, "[tabu] start cost=%d size=%d\n", (int)cost, mcount);

    memset(confcnt, 0, sizeof confcnt);
    memset(tabuUntil, 0, sizeof tabuUntil);
    for (int t = 0; t < mcount; t++) confcnt[members[t]] = conf_with_set(members[t]);

    time_t start = time(0);
    long deadline = start + tlim;
    long iters = 0, acc = 0;
    int best_cost = 1 << 30;
    double T = 0.5;
    static int bestS[NMAX];
    int bestSize = mcount;

    while (time(0) < deadline) {
        iters++;
        if (cost <= 2 && cost > 0 && (iters & 0xFFFF) == 0) {
            if (try_repair()) {
                cost = 0;
                for (int t = 0; t < mcount; t++) confcnt[members[t]] = conf_with_set(members[t]);
                for (int t = 0; t < mcount; t++) cost += confcnt[members[t]];
                cost /= 2;
                fprintf(stderr, "[tabu] REPAIRED to cost=%d (iters=%ld)\n", (int)cost, iters);
            }
        }
        if (cost <= 0) {
            cost = 0;
            for (int t = 0; t < mcount; t++) confcnt[members[t]] = conf_with_set(members[t]);
            for (int t = 0; t < mcount; t++) cost += confcnt[members[t]];
            cost /= 2;
        }
        if (cost == 0) {
            fprintf(stderr, "[tabu] FEASIBLE size=%d iters=%ld\n", mcount, iters);
            save_code(tag);
            printf("FOUND %d\n", mcount);
            return 0;
        }
        if ((iters & 0xFFFFF) == 0) {
            long el = time(0) - start;
            long cyc = 60;
            long ph = el % cyc;
            if (ph < 20) {
                if (mcount != bestSize || cost != best_cost) {
                    memcpy(members, bestS, sizeof(int) * bestSize);
                    for (int t = 0; t < bestSize; t++) { inS[members[t]] = 1; mpos[members[t]] = t; }
                    mcount = bestSize;
                    for (int t = 0; t < mcount; t++) confcnt[members[t]] = conf_with_set(members[t]);
                    cost = best_cost;
                }
                T = 0.5;
            } else {
                T = 0.5 * (1.0 - (double)(ph - 20) / (cyc - 20)) + 0.02;
            }
            itersSinceBest += 0x100000;
            long ke = KICK_BASE / 2 + (long)(rnd() % KICK_BASE);
            if (itersSinceBest > ke) {
                do_kick();
                cost = gcost;
                T = 0.35;
            }
            fprintf(stderr, "[tabu] iters=%ld cost=%d best=%d T=%.2f acc=%ld k=%ld\n", iters, (int)cost, best_cost, T, acc, kicks);
        }
        int badlist[512], nbad = 0;
        for (int t = 0; t < mcount && nbad < 512; t++)
            if (confcnt[members[t]] > 0) badlist[nbad++] = t;
        int p;
        if (nbad > 0 && (rnd() & 1)) p = badlist[rnd() % nbad];
        else p = (int)(rnd() % mcount);
        int u = members[p];
        int v = -1, cvb = 1 << 30, cuvb = 0;
        for (int s2 = 0; s2 < 6; s2++) {
            int c = (int)(rnd() % NN);
            if (inS[c]) continue;
            if ((int)(iters & 0x3FFFFFFF) < tabuUntil[c]) continue;
            int cc = pair_conf(u, c);
            int cvc = conf_with_set(c);
            if (cvc - cc < cvb) { cvb = cvc - cc; cuvb = cc; v = c; }
        }
        if (v < 0) continue;
        int cuv = cuvb, cv = cvb + cuv;
        int delta = (cv - cuv) - confcnt[u];
        int newcost = (int)cost + delta;
        int accept = 0;
        if (newcost <= cost) accept = 1;
        else {
            double lam = 1.0 / T;
            if ((double)(rnd() % 1000000) / 1000000.0 < exp(-(double)(newcost - cost) * lam)) accept = 1;
        }
        if (accept) {
            del_pos(p);
            add_word(v);
            tabuUntil[u] = (int)(iters & 0x3FFFFFFF) + 60 + (int)(rnd() % 60);
            for (int t = 0; t < mcount; t++) {
                int w = members[t];
                confcnt[w] += pair_conf(w, v) - pair_conf(w, u);
            }
            confcnt[v] = cv - cuv;
            cost = newcost;
            acc++;
            if (cost < best_cost) {
                cost = 0;
                for (int t = 0; t < mcount; t++) confcnt[members[t]] = conf_with_set(members[t]);
                for (int t = 0; t < mcount; t++) cost += confcnt[members[t]];
                cost /= 2;
            }
            if (cost < best_cost) {
                best_cost = (int)cost;
                bestSize = mcount;
                memcpy(bestS, members, sizeof(int) * mcount);
                itersSinceBest = 0;
                fprintf(stderr, "[tabu] NEW LOW cost=%d (iters=%ld)\n", (int)cost, iters);
            }
        }
    }
    fprintf(stderr, "[tabu] done best_cost=%d iters=%ld\n", best_cost, iters);
    /* dump best configuration even without FEASIBLE: records can be recovered
       by dropping the (few) conflicting words later */
    if (best_cost > 0 && bestSize > 0) {
        memcpy(members, bestS, sizeof(int) * bestSize);
        for (int t = 0; t < bestSize; t++) { inS[members[t]] = 1; mpos[members[t]] = t; }
        mcount = bestSize;
        char path[256];
        snprintf(path, sizeof path, "best_%s.json", tag);
        FILE *bf = fopen(path, "w");
        fprintf(bf, "[");
        for (int t = 0; t < mcount; t++) fprintf(bf, "%s\"%s\"", t ? "," : "", words[members[t]]);
        fprintf(bf, "]");
        fclose(bf);
        fprintf(stderr, "[tabu] DUMPED best_%s.json size=%d cost=%d\n", tag, mcount, best_cost);
    }
    return 0;
}
