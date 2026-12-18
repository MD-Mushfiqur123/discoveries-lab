#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define NC 238
#define NCODE 176

static uint64_t cmask[NC][3];
static uint64_t adj[NC][4];

static int in_u(const uint64_t *q, const uint64_t *u) {
    for (int i = 0; i < 3; i++) if (q[i] & ~u[i]) return 0;
    return 1;
}
static int compat(int i, int j) { return (adj[i][j >> 6] >> (j & 63)) & 1; }

static int pool[NC], npool;

static int find_k_clique(int need, int *out) {
    int idx[8];
    for (int a = 0; a < npool; a++) {
        idx[0] = pool[a];
        for (int b = a + 1; b < npool; b++) {
            if (!compat(idx[0], pool[b])) continue;
            idx[1] = pool[b];
            for (int c = b + 1; c < npool; c++) {
                if (!compat(idx[0], pool[c]) || !compat(idx[1], pool[c])) continue;
                idx[2] = pool[c];
                if (need == 3) { memcpy(out, idx, 3 * sizeof(int)); return 1; }
                for (int d = c + 1; d < npool; d++) {
                    if (!compat(idx[0], pool[d]) || !compat(idx[1], pool[d]) || !compat(idx[2], pool[d])) continue;
                    idx[3] = pool[d];
                    if (need == 4) { memcpy(out, idx, 4 * sizeof(int)); return 1; }
                    for (int e = d + 1; e < npool; e++) {
                        int ok = compat(idx[0], pool[e]) && compat(idx[1], pool[e]) && compat(idx[2], pool[e]) && compat(idx[3], pool[e]);
                        if (ok) {
                            idx[4] = pool[e];
                            if (need == 5) { memcpy(out, idx, 5 * sizeof(int)); return 1; }
                            for (int g = e + 1; g < npool; g++) {
                                int ok2 = compat(idx[0], pool[g]) && compat(idx[1], pool[g]) && compat(idx[2], pool[g]) && compat(idx[3], pool[g]) && compat(idx[4], pool[g]);
                                if (ok2) { idx[5] = pool[g]; memcpy(out, idx, 6 * sizeof(int)); return 1; }
                            }
                        }
                    }
                }
            }
        }
    }
    return 0;
}

int main(void) {
    FILE *f = fopen("candmasks.bin", "rb");
    if (!f || fread(cmask, 24, NC, f) != NC) { fprintf(stderr, "mask read fail\n"); return 1; }
    fclose(f);
    f = fopen("candadj.bin", "rb");
    if (!f || fread(adj, 32, NC, f) != NC) { fprintf(stderr, "adj read fail\n"); return 1; }
    fclose(f);

    long tested = 0, big = 0;
    int out[8];
    uint64_t u[3];
    for (int a = 0; a < NCODE; a++)
    for (int b = a + 1; b < NCODE; b++)
    for (int c = b + 1; c < NCODE; c++)
    for (int d = c + 1; d < NCODE; d++) {
        memset(u, 0, 24);
        u[a >> 6] |= 1ULL << (a & 63);
        u[b >> 6] |= 1ULL << (b & 63);
        u[c >> 6] |= 1ULL << (c & 63);
        u[d >> 6] |= 1ULL << (d & 63);
        npool = 0;
        for (int i = 0; i < NC; i++) if (in_u(cmask[i], u)) pool[npool++] = i;
        tested++;
        if (npool >= 5) {
            big++;
            if (find_k_clique(5, out)) {
                printf("FOUND 178: drop4 = %d %d %d %d, add5 cand idx", a, b, c, d);
                for (int t = 0; t < 5; t++) printf(" %d", out[t]);
                printf("\n");
                printf("TESTED %ld BIG %ld\n", tested, big);
                return 0;
            }
            if (npool >= 6 && find_k_clique(6, out)) {
                printf("FOUND 179: drop4 = %d %d %d %d, add6 cand idx", a, b, c, d);
                for (int t = 0; t < 6; t++) printf(" %d", out[t]);
                printf("\n");
                printf("TESTED %ld BIG %ld\n", tested, big);
                return 0;
            }
        }
    }
    printf("RESULT: drop4+add5 (and add6) fails; tested %ld quads, %ld with pool>=5\n", tested, big);
    return 0;
}
