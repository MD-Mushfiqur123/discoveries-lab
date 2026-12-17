#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* q-ary variable-length ID-code conflict graph.
   Words: all q-ary strings of length 1..n.
   Conflict iff ins/del distance = |u|+|v|-2*LCS(u,v) <= R.
   Output: binary file: int32 N, int32 R, then N rows of ceil(N/64) uint64 words. */

static int Q, NMAX, R;
static char **words;
static int *wlen;
static int NW;

static void gen(int q, int n){
    long total = 1; /* empty word */
    long p = 1;
    for (int L = 1; L <= n; L++){ p *= q; total += p; }
    NW = (int)total;
    words = malloc(sizeof(char*) * NW);
    wlen = malloc(sizeof(int) * NW);
    int idx = 0;
    /* include the empty word (length 0) — Houghten tables count it */
    words[0] = strdup(""); wlen[0] = 0; idx = 1;
    for (int L = 1; L <= n; L++){
        long cnt = 1; for (int i = 0; i < L; i++) cnt *= q;
        for (long v = 0; v < cnt; v++){
            char *s = malloc(L + 2);
            long t = v;
            for (int i = L - 1; i >= 0; i--){ s[i] = (char)('0' + t % q); t /= q; }
            s[L] = 0;
            words[idx] = s; wlen[idx] = L; idx++;
        }
    }
}

static int row[4096], rowprev[4096];

/* returns 1 iff conflict (LCS >= T) */
static inline int conflict(const char *u, int lu, const char *v, int lv, int T){
    if (T <= 0) return 1;
    int best = 0;
    memset(rowprev, 0, sizeof(int) * (lv + 1));
    for (int i = 1; i <= lu; i++){
        row[0] = 0;
        int rowmax = 0;
        char uc = u[i-1];
        for (int j = 1; j <= lv; j++){
            int a = rowprev[j] ;
            int b = row[j-1];
            int m = a > b ? a : b;
            if (uc == v[j-1]){ int d = rowprev[j-1] + 1; if (d > m) m = d; }
            row[j] = m;
            if (m > rowmax) rowmax = m;
        }
        if (rowmax > best) best = rowmax;
        if (best + (lu - i) < T) return 0;
        memcpy(rowprev, row, sizeof(int) * (lv + 1));
    }
    return rowprev[lv] >= T;
}

int main(int argc, char **argv){
    if (argc < 5){ fprintf(stderr, "usage: d2graph q n R out.adj [seed.json]\n"); return 1; }
    Q = atoi(argv[1]); NMAX = atoi(argv[2]); R = atoi(argv[3]);
    gen(Q, NMAX);
    fprintf(stderr, "N=%d words\n", NW);
    int W64 = (NW + 63) / 64;
    unsigned long long *adj = calloc((size_t)NW * W64, 8);
    long pairs = 0, confs = 0;
    for (int i = 0; i < NW; i++){
        for (int j = i + 1; j < NW; j++){
            pairs++;
            int lu = wlen[i], lv = wlen[j];
            int T = (lu + lv - R + 1) / 2; if (T < 0) T = 0;
            if ((lu + lv) % 2 != (lu + lv - R) % 2) { /* careful: conflict iff 2LCS >= lu+lv-R; use T=(lu+lv-R+1)/2 works for any parity */ }
            if (conflict(words[i], lu, words[j], lv, T)){
                confs++;
                adj[(size_t)i * W64 + (j >> 6)] |= 1ULL << (j & 63);
                adj[(size_t)j * W64 + (i >> 6)] |= 1ULL << (i & 63);
            }
        }
        if (i % 500 == 0) fprintf(stderr, "row %d/%d confs=%ld\n", i, NW, confs);
    }
    fprintf(stderr, "pairs=%ld conflicts=%ld\n", pairs, confs);
    FILE *f = fopen(argv[4], "wb");
    fwrite(&NW, 4, 1, f); fwrite(&R, 4, 1, f);
    fwrite(adj, 8, (size_t)NW * W64, f);
    fclose(f);
    /* also dump words list */
    char wfn[512]; snprintf(wfn, sizeof wfn, "%s.words", argv[4]);
    f = fopen(wfn, "w");
    for (int i = 0; i < NW; i++) fprintf(f, "%s\n", words[i]);
    fclose(f);
    return 0;
}
