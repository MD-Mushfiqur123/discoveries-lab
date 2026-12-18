/* a8kick: structure-aware ILS for ternary constant-weight MIS.
 * Kicks: (A) k random drops, (B) drop all chosen of 1 support,
 * (C) drop all chosen of 2 supports, (D) many random drops.
 * Usage: a8kick GRAPH.adj SECONDS TAG [SEED.json] [RNGSEED]
 * Writes best_TAG.json. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#define DELIMS "\"[] ,\t\r\n"

static int N, NW;
static unsigned long long *adj;
static char **words;

static int nsup;
static int *suplist[512];  /* word indices per support */
static int supcnt[512];
static int *bestset, bestsize, *curset, curcnt;
static unsigned long long *chosen, *blocked;

static void take(int v) {
    const unsigned long long *av = adj + (size_t)v * NW;
    for (int i = 0; i < NW; i++) blocked[i] |= av[i];
    blocked[v >> 6] |= 1ULL << (v & 63);
    chosen[v >> 6] |= 1ULL << (v & 63);
    curcnt++;
}
static void recompute_blocked(void) {
    memset(blocked, 0, NW * 8);
    for (int v = 0; v < N; v++)
        if (chosen[v >> 6] >> (v & 63) & 1) {
            const unsigned long long *av = adj + (size_t)v * NW;
            for (int i = 0; i < NW; i++) blocked[i] |= av[i];
            blocked[v >> 6] |= 1ULL << (v & 63);
        }
}
static void drop(int v) {
    chosen[v >> 6] &= ~(1ULL << (v & 63));
    curcnt--;
    recompute_blocked();
}
static void drop_light(int v) {
    chosen[v >> 6] &= ~(1ULL << (v & 63));
    curcnt--;
}
static unsigned long long rs = 88172645463325252ULL;
static unsigned long long xr(void) {
    rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17;
    return rs;
}
static int below(int n) { return (int)(xr() % (unsigned)n); }

static void greedy_fill(void) {
    for (;;) {
        int best_v = -1, best_d = 1 << 30, ties = 0;
        for (int v = 0; v < N; v++) {
            if (blocked[v >> 6] >> (v & 63) & 1) continue;
            const unsigned long long *av = adj + (size_t)v * NW;
            int d = 0;
            for (int i = 0; i < NW; i++) d += __builtin_popcountll(av[i] & ~blocked[i]);
            if (d < best_d) { best_d = d; best_v = v; ties = 1; }
            else if (d == best_d) { ties++; if (below(ties) == 0) best_v = v; }
        }
        if (best_v < 0) break;
        take(best_v);
    }
}

static void save_best(const char *tag) {
    char ofn[600]; snprintf(ofn, sizeof ofn, "best_%s.json", tag);
    FILE *o = fopen(ofn, "w");
    fprintf(o, "[");
    int first = 1;
    for (int v = 0; v < N; v++)
        if (chosen[v >> 6] >> (v & 63) & 1) {
            fprintf(o, "%s\"%s\"", first ? "" : ",", words[v]);
            first = 0;
        }
    fprintf(o, "]\n");
    fclose(o);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: a8kick GRAPH.adj SECONDS TAG [SEED.json] [RNGSEED]\n"); return 2; }
    int tlim = atoi(argv[2]);
    const char *tag = argv[3];
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror("adj"); return 1; }
    fread(&N, 4, 1, f); int R; fread(&R, 4, 1, f);
    NW = (N + 63) / 64;
    adj = malloc((size_t)N * NW * 8);
    for (int i = 0; i < N; i++) fread(adj + (size_t)i * NW, 8, NW, f);
    fclose(f);
    words = malloc(N * sizeof(char *));
    char wfn[600]; snprintf(wfn, sizeof wfn, "%s.words", argv[1]);
    f = fopen(wfn, "r");
    char line[64];
    for (int i = 0; i < N; i++) {
        if (!fgets(line, sizeof line, f)) { fprintf(stderr, "words short\n"); return 1; }
        int L = strlen(line); while (L && (line[L-1]=='\n'||line[L-1]=='\r')) line[--L]=0;
        words[i] = strdup(line);
    }
    fclose(f);
    /* supports: group words by nonzero-position bitmask */
    {
        int mask[N];
        int *tmp[256]; int tmpcnt[256]; int tmpid[256];
        for (int s = 0; s < 256; s++) { tmp[s] = NULL; tmpcnt[s] = 0; tmpid[s] = -1; }
        for (int i = 0; i < N; i++) {
            int m = 0;
            for (int p = 0; words[i][p]; p++) if (words[i][p] != '0') m |= 1 << p;
            mask[i] = m;
        }
        nsup = 0;
        for (int i = 0; i < N; i++) {
            int m = mask[i];
            if (tmpid[m] < 0) { tmpid[m] = nsup; tmp[nsup] = malloc(N * sizeof(int)); tmpcnt[nsup] = 0; nsup++; }
            int s = tmpid[m];
            tmp[s][tmpcnt[s]++] = i;
        }
        for (int s = 0; s < nsup; s++) { suplist[s] = tmp[s]; supcnt[s] = tmpcnt[s]; }
        
    }
    fprintf(stderr, "[a8kick] N=%d supports=%d\n", N, nsup);
    chosen = calloc(NW, 8); blocked = calloc(NW, 8);
    bestset = malloc(N * sizeof(int)); curset = malloc(N * sizeof(int));
    bestsize = 0; curcnt = 0;
    if (argc > 4) {
        FILE *sf = fopen(argv[4], "r");
        if (sf) {
            char buf[262144]; size_t got = fread(buf, 1, sizeof buf - 1, sf); buf[got] = 0; fclose(sf);
            for (char *p = strtok(buf, DELIMS); p; p = strtok(NULL, DELIMS)) {
                for (int i = 0; i < N; i++) if (strcmp(words[i], p) == 0) {
                    if (!(blocked[i >> 6] >> (i & 63) & 1)) take(i);
                    break;
                }
            }
            fprintf(stderr, "[a8kick] seed loaded=%d\n", curcnt);
        }
    }
    if (argc > 5) rs = strtoull(argv[5], NULL, 10) | 1ULL;
    greedy_fill();
    fprintf(stderr, "[a8kick] greedy=%d\n", curcnt);
    if (curcnt > bestsize) bestsize = curcnt;
    save_best(tag);
    time_t start = time(NULL), deadline = start + tlim;
    long long iters = 0;
    double T0 = 0.35, Tend = 0.008;
    long long total_est = 30000000LL;
    while (time(NULL) < deadline) {
        double frac = (double)(time(NULL) - start) / (double)tlim;
        if (frac > 1.0) frac = 1.0;
        double T;
        T = T0 + (Tend - T0) * frac;
        int type = below(10);
        int drops = 0;
        if (type <= 3) drops = 1 + below(8);
        else if (type <= 5) {
            int s = below(nsup);
            for (int k = 0; k < supcnt[s]; k++) {
                int v = suplist[s][k];
                if (chosen[v >> 6] >> (v & 63) & 1) drop_light(v);
            }
        } else if (type <= 7) {
            for (int r = 0; r < 2; r++) {
                int s = below(nsup);
                for (int k = 0; k < supcnt[s]; k++) {
                    int v = suplist[s][k];
                    if (chosen[v >> 6] >> (v & 63) & 1) drop_light(v);
                }
            }
        } else drops = 10 + below(21);
        for (int k = 0; k < drops; k++) {
            int tries = 0;
            for (;;) {
                int v = below(N);
                if (chosen[v >> 6] >> (v & 63) & 1) { drop_light(v); break; }
                if (++tries > 4 * N) break;
            }
        }
        recompute_blocked();
        /* SA-style refill: mix greedy takes with random free takes */
        for (;;) {
            int free_v = -1;
            int tries = 0;
            while (tries < 64) {
                int v = below(N);
                if (!(blocked[v >> 6] >> (v & 63) & 1)) { free_v = v; break; }
                tries++;
            }
            if (free_v < 0) {
                /* fall back to one greedy take */
                int best_v = -1, best_d = 1 << 30, ties = 0;
                for (int v = 0; v < N; v++) {
                    if (blocked[v >> 6] >> (v & 63) & 1) continue;
                    const unsigned long long *av = adj + (size_t)v * NW;
                    int d = 0;
                    for (int i = 0; i < NW; i++) d += __builtin_popcountll(av[i] & ~blocked[i]);
                    if (d < best_d) { best_d = d; best_v = v; ties = 1; }
                    else if (d == best_d) { ties++; if (below(ties) == 0) best_v = v; }
                }
                if (best_v < 0) break;
                take(best_v);
            } else {
                take(free_v);
            }
        }
        iters++;
        if (curcnt > bestsize) {
            bestsize = curcnt;
            fprintf(stderr, "[a8kick] NEW BEST %d (%lds iters=%lld T=%.3f)\n", bestsize, (long)(time(NULL) - start), iters, T);
            save_best(tag);
        }
        if (curcnt < bestsize - 3) {
            memset(chosen, 0, NW * 8); curcnt = 0;
            recompute_blocked();
            greedy_fill();
        }
    }
    fprintf(stderr, "[a8kick] done best=%d iters=%lld\n", bestsize, iters);
    printf("%s %d %lld\n", tag, bestsize, iters);
    return 0;
}
