/* D3 conflict-graph builder: ternary words len 0..n, conflict iff ID-dist < d.
   ID-dist(u,v) = |u|+|v|-2*LCS(u,v).  Bit-parallel LCS (Allison-Dix).
   Writes a9tabu binary .adj (N,W then N rows of W u64) + .words ('-' = empty word).
   usage: mk_graph_d3 N D OUT.adj                                        */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static char W[131072][12];
static int LEN[131072];

static inline int lcs(const char *a, int la, const char *b, int lb) {
    if (la > lb) { const char *t = a; a = b; b = t; int ti = la; la = lb; lb = ti; }
    uint64_t Sm[256];
    memset(Sm, 0, sizeof Sm);
    for (int k = 0; k < la; k++) Sm[(unsigned char)a[k]] |= 1ULL << k;
    uint64_t row = 0;
    for (int j = 0; j < lb; j++) {
        uint64_t M = Sm[(unsigned char)b[j]];
        uint64_t x = row | M;
        row = x & ~(x - ((row << 1) | 1));
    }
    return (int)__builtin_popcountll(row);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: mk_graph_d3 n d out.adj\n"); return 1; }
    int n = atoi(argv[1]), d = atoi(argv[2]);
    uint64_t Sm[256];
    int N = 0;
    for (int L = n; L >= 0; L--) {
        long tot = 1;
        for (int k = 0; k < L; k++) tot *= 3;
        for (long c = 0; c < tot; c++) {
            long x = c;
            char buf[12];
            for (int k = L - 1; k >= 0; k--) { buf[k] = (char)('0' + x % 3); x /= 3; }
            memcpy(W[N], buf, (size_t)L);
            W[N][L] = 0;
            LEN[N] = L;
            N++;
        }
    }
    int Wd = (N + 63) / 64;
    FILE *f = fopen(argv[3], "wb");
    if (!f) { perror("out"); return 1; }
    uint32_t hdr[2] = { (uint32_t)N, (uint32_t)Wd };
    fwrite(hdr, 4, 2, f);
    static uint64_t row[2048];
    long pairs = 0, edges = 0;
    for (int i = 0; i < N; i++) {
        memset(row, 0, sizeof(uint64_t) * (size_t)Wd);
        int li = LEN[i];
        const char *wi = W[i];
        for (int j = 0; j < N; j++) {
            if (j == i) continue;
            int lj = LEN[j];
            if (li - lj >= d || lj - li >= d) continue;
            pairs++;
            int dist = li + lj - 2 * lcs(wi, li, W[j], lj);
            if (dist < d) {
                row[j >> 6] |= 1ULL << (j & 63);
                edges++;
            }
        }
        fwrite(row, 8, (size_t)Wd, f);
    }
    fclose(f);
    char wp[512];
    snprintf(wp, sizeof wp, "%s.words", argv[3]);
    f = fopen(wp, "w");
    for (int i = 0; i < N; i++) fprintf(f, "%s\n", W[i][0] ? W[i] : "-");
    fclose(f);
    fprintf(stderr, "N=%d W=%d pairs=%ld edges=%ld\n", N, Wd, pairs, edges);
    return 0;
}
