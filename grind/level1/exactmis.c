/* exactmis: exact maximum independent set via branch-and-bound with greedy
 * coloring bound. Usage: exactmis GRAPH.adj [TIME_LIMIT_SEC] [SEED.json]
 * Prints progress; writes best word list to exact_result.json if SEED given
 * (needs GRAPH.adj.words present). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int N, NW;
static unsigned long long *adj;
static char **words;
static int *bestset, bestsize, *curset;
static long long nodes;
static time_t deadline;

static int popcnt(unsigned long long x) { return __builtin_popcountll(x); }

static int popcount_mask(const unsigned long long *m) {
    int c = 0;
    for (int i = 0; i < NW; i++) c += popcnt(m[i]);
    return c;
}

static int first_bit(const unsigned long long *m) {
    for (int i = 0; i < NW; i++) if (m[i]) return i * 64 + __builtin_ctzll(m[i]);
    return -1;
}

static void clr_bit(unsigned long long *m, int v) { m[v >> 6] &= ~(1ULL << (v & 63)); }

/* greedy coloring of candidate subgraph: #color classes is a valid upper
 * bound on the independent-set size (each class is independent) */
static int coloring_bound(const unsigned long long *cand) {
    unsigned long long rem[NW], class_[NW];
    memcpy(rem, cand, NW * 8);
    int colors = 0;
    while (popcount_mask(rem)) {
        colors++;
        memset(class_, 0, NW * 8);
        for (int v = 0; v < N; v++) {
            if (!(rem[v >> 6] >> (v & 63) & 1)) continue;
            const unsigned long long *av = adj + (size_t)v * NW;
            int ok = 1;
            for (int i = 0; i < NW; i++) if (av[i] & class_[i]) { ok = 0; break; }
            if (ok) class_[v >> 6] |= 1ULL << (v & 63);
        }
        for (int i = 0; i < NW; i++) rem[i] &= ~class_[i];
    }
    return colors;
}

static void reorder(unsigned long long *dst, const unsigned long long *src, const int *map) {
    for (int i = 0; i < N; i++) {
        if (!(src[map[i] >> 6] >> (map[i] & 63) & 1)) continue;
        dst[i >> 6] |= 1ULL << (i & 63);
    }
}

static void expand(unsigned long long *cand, int size) {
    if (time(NULL) > deadline) return;
    nodes++;
    if (size > bestsize) {
        bestsize = size;
        memcpy(bestset, curset, size * sizeof(int));
        fprintf(stderr, "[exact] NEW BEST %d (nodes=%lld)\n", bestsize, nodes);
    }
    if (!cand[0] && popcount_mask(cand) == 0) return;
    int bound = size + coloring_bound(cand);
    if (bound <= bestsize) return;
    while (popcount_mask(cand)) {
        if (time(NULL) > deadline) return;
        if (size + popcount_mask(cand) <= bestsize) return;
        int v = -1, dmin = 1 << 30, m = 0;
        for (int u = 0; u < N; u++) {
            if (!(cand[u >> 6] >> (u & 63) & 1)) continue;
            const unsigned long long *au = adj + (size_t)u * NW;
            int d = 0;
            for (int i = 0; i < NW; i++) d += popcnt(au[i] & cand[i]);
            if (d < dmin) { dmin = d; v = u; if (!d) break; }
        }
        curset[size] = v;
        unsigned long long next[4096 / 64 * 64];
        memset(next, 0, sizeof next);
        for (int i = 0; i < NW; i++) next[i] = cand[i] & ~adj[(size_t)v * NW + i];
        clr_bit(next, v);
        expand(next, size + 1);
        clr_bit(cand, v);
    }
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: exactmis GRAPH.adj [SECONDS] [SEED.json]\n"); return 2; }
    int tlim = argc > 2 ? atoi(argv[2]) : 600;
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror("adj"); return 1; }
    int R;
    fread(&N, 4, 1, f); fread(&R, 4, 1, f);
    NW = (N + 63) / 64;
    adj = malloc((size_t)N * NW * 8);
    for (int i = 0; i < N; i++) fread(adj + (size_t)i * NW, 8, NW, f);
    fclose(f);
    words = malloc(N * sizeof(char*));
    char wfn[600]; snprintf(wfn, sizeof wfn, "%s.words", argv[1]);
    f = fopen(wfn, "r");
    char line[64];
    for (int i = 0; i < N; i++) {
        if (!fgets(line, sizeof line, f)) { fprintf(stderr, "words short\n"); return 1; }
        int L = strlen(line); while (L && (line[L-1]=='\n'||line[L-1]=='\r')) line[--L]=0;
        words[i] = strdup(line);
    }
    fclose(f);
    bestset = malloc(N * sizeof(int)); curset = malloc(N * sizeof(int));
    bestsize = 0; nodes = 0;
    if (argc > 4) {
        FILE *sf = fopen(argv[4], "rb");
        if (sf) {
            static char buf[1 << 20];
            int bl = fread(buf, 1, sizeof buf - 1, sf);
            buf[bl] = 0;
            fclose(sf);
            int L = strlen(words[0]);
            for (int i = 0; i + L <= bl; i++) {
                int ok = buf[i] >= '0' && buf[i] <= '2';
                for (int t = 1; ok && t < L; t++) ok = buf[i + t] >= '0' && buf[i + t] <= '2';
                if (!ok) continue;
                if (i > 0 && buf[i - 1] >= '0' && buf[i - 1] <= '2') continue;
                if (i + L < bl && buf[i + L] >= '0' && buf[i + L] <= '2') continue;
                for (int j = 0; j < N; j++)
                    if (words[j][L] == 0 && !strncmp(words[j], buf + i, L)) {
                        int dup = 0;
                        for (int t = 0; t < bestsize; t++) if (bestset[t] == j) dup = 1;
                        if (!dup) bestset[bestsize++] = j;
                        break;
                    }
            }
            fprintf(stderr, "[exact] incumbent=%d\n", bestsize);
        }
    }
    time(&deadline); deadline += tlim;
    fprintf(stderr, "[exact] N=%d R=%d limit=%ds\n", N, R, tlim);
    unsigned long long cand[4096 / 64 * 64];
    memset(cand, 0, sizeof cand);
    for (int i = 0; i < N; i++) cand[i >> 6] |= 1ULL << (i & 63);
    expand(cand, 0);
    printf("exactmis: best=%d nodes=%lld time_up=%s\n", bestsize, nodes, time(NULL) > deadline - tlim ? "yes" : "no");
    if (argc > 3) {
        char ofn[600]; snprintf(ofn, sizeof ofn, "exact_%s.json", argv[3]);
        FILE *o = fopen(ofn, "w");
        fprintf(o, "[");
        for (int i = 0; i < bestsize; i++) fprintf(o, "%s\"%s\"", i ? "," : "", words[bestset[i]]);
        fprintf(o, "]\n");
        fclose(o);
        printf("wrote %s\n", ofn);
    }
    return 0;
}
