/* mksub: filter full-space .words list by length range, build subgraph .adj
 * conflict iff ins/del distance < 7 (R=6). Usage: mksub IN.words OUT MINL MAXL */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static char **wl;
static int *wlen;
static int n;

static int lcs(const char *a, int la, const char *b, int lb) {
    static int prev[16], cur[16];
    for (int i = 0; i <= la; i++) prev[i] = 0;
    for (int j = 0; j < lb; j++) {
        int best = 0;
        cur[0] = 0;
        for (int i = 0; i < la; i++) {
            int v = (a[i] == b[j]) ? prev[i] + 1 : (prev[i + 1] > best ? prev[i + 1] : best);
            cur[i + 1] = v; best = v;
        }
        for (int i = 0; i <= la; i++) prev[i] = cur[i];
    }
    return prev[la];
}

int main(int argc, char **argv) {
    if (argc != 5) { fprintf(stderr, "usage: mksub IN.words OUT MINL MAXL\n"); return 2; }
    FILE *f = fopen(argv[1], "r");
    if (!f) { perror("in"); return 1; }
    int cap = 16384; wl = malloc(cap * sizeof(char*)); wlen = malloc(cap * sizeof(int)); n = 0;
    char line[64];
    while (fgets(line, sizeof line, f)) {
        int L = strlen(line);
        while (L && (line[L-1] == '\n' || line[L-1] == '\r')) L--;
        line[L] = 0;
        if (L < atoi(argv[3]) || L > atoi(argv[4])) continue;
        if (n == cap) { cap *= 2; wl = realloc(wl, cap * sizeof(char*)); wlen = realloc(wlen, cap * sizeof(int)); }
        wl[n] = strdup(line); wlen[n] = L; n++;
    }
    fclose(f);
    fprintf(stderr, "mksub %s: N=%d len[%d..%d]\n", argv[2], n, atoi(argv[3]), atoi(argv[4]));
    int NW = (n + 63) / 64;
    unsigned long long *adj = calloc((size_t)n * NW, 8);
    long long edges = 0;
    for (int i = 0; i < n; i++) {
        for (int j = i + 1; j < n; j++) {
            if (wlen[i] + wlen[j] - 2 * lcs(wl[i], wlen[i], wl[j], wlen[j]) < 7) {
                adj[(size_t)i * NW + (j >> 6)] |= 1ULL << (j & 63);
                adj[(size_t)j * NW + (i >> 6)] |= 1ULL << (i & 63);
                edges++;
            }
        }
        if ((i & 1023) == 0) fprintf(stderr, "row %d/%d edges=%lld\n", i, n, edges);
    }
    char fn[512];
    snprintf(fn, sizeof fn, "%s.adj", argv[2]);
    f = fopen(fn, "wb");
    fwrite(&n, 4, 1, f); int R = 6; fwrite(&R, 4, 1, f);
    for (int i = 0; i < n; i++) fwrite(adj + (size_t)i * NW, 8, NW, f);
    fclose(f);
    snprintf(fn, sizeof fn, "%s.adj.words", argv[2]);
    f = fopen(fn, "w");
    for (int i = 0; i < n; i++) fprintf(f, "%s\n", wl[i]);
    fclose(f);
    printf("mksub %s N=%d edges=%lld\n", argv[2], n, edges);
    return 0;
}
