#include <stdio.h>
#include <stdint.h>
#include <string.h>

#define NC 238
#define NCODE 176

static uint64_t cmask[NC][3];
static uint64_t adj[NC][4];
static int pool[NC], npool;

static int in_u(const uint64_t *q, const uint64_t *u) {
    if (q[0] & ~u[0]) return 0;
    if (q[1] & ~u[1]) return 0;
    if (q[2] & ~u[2]) return 0;
    return 1;
}
static int compat(int i, int j) { return (adj[i][j >> 6] >> (j & 63)) & 1; }

static int find6(int *out) {
    int idx[7];
    for (int a = 0; a < npool; a++) {
        idx[0] = pool[a];
        for (int b = a + 1; b < npool; b++) {
            if (!compat(idx[0], pool[b])) continue;
            idx[1] = pool[b];
            for (int c = b + 1; c < npool; c++) {
                if (!compat(idx[0], pool[c]) || !compat(idx[1], pool[c])) continue;
                idx[2] = pool[c];
                for (int d = c + 1; d < npool; d++) {
                    if (!compat(idx[0], pool[d]) || !compat(idx[1], pool[d]) || !compat(idx[2], pool[d])) continue;
                    idx[3] = pool[d];
                    for (int e = d + 1; e < npool; e++) {
                        if (!compat(idx[0], pool[e]) || !compat(idx[1], pool[e]) || !compat(idx[2], pool[e]) || !compat(idx[3], pool[e])) continue;
                        idx[4] = pool[e];
                        for (int g = e + 1; g < npool; g++) {
                            if (compat(idx[0], pool[g]) && compat(idx[1], pool[g]) && compat(idx[2], pool[g]) && compat(idx[3], pool[g]) && compat(idx[4], pool[g])) {
                                idx[5] = pool[g];
                                memcpy(out, idx, 6 * sizeof(int));
                                return 1;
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

    long long tested = 0, big = 0;
    int out[8];
    uint64_t u[3];
    for (int a = 0; a < NCODE; a++)
    for (int b = a + 1; b < NCODE; b++)
    for (int c = b + 1; c < NCODE; c++)
    for (int d = c + 1; d < NCODE; d++)
    for (int e0 = d + 1; e0 < NCODE; e0++) {
        memset(u, 0, 24);
        u[a >> 6] |= 1ULL << (a & 63);
        u[b >> 6] |= 1ULL << (b & 63);
        u[c >> 6] |= 1ULL << (c & 63);
        u[d >> 6] |= 1ULL << (d & 63);
        u[e0 >> 6] |= 1ULL << (e0 & 63);
        npool = 0;
        for (int i = 0; i < NC; i++) if (in_u(cmask[i], u)) pool[npool++] = i;
        tested++;
        if (npool >= 6) {
            big++;
            if (find6(out)) {
                printf("FOUND 178: drop5 = %d %d %d %d %d, add6 cand idx", a, b, c, d, e0);
                for (int t = 0; t < 6; t++) printf(" %d", out[t]);
                printf("\nTESTED %lld BIG %lld\n", tested, big);
                return 0;
            }
        }
        if ((tested & 0xFFFFFFF) == 0) { fflush(stdout); }
    }
    printf("RESULT: drop5+add6 fails; tested %lld quints, %lld with pool>=6\n", tested, big);
    return 0;
}
