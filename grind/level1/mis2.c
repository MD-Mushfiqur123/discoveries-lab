#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

/* Fast ILS MIS with availability bitsets. usage: mis2 adj seconds tag */
static int N, W64, R;
static unsigned long long *adj;
static char (*wstr)[64];

static unsigned long long rngs = 88172645463325252ULL;
static inline unsigned long long rnd64(void){ rngs ^= rngs << 13; rngs ^= rngs >> 7; rngs ^= rngs << 17; return rngs; }
static inline int rnd(int m){ return (int)(rnd64() % (unsigned long long)m); }

static unsigned long long *chosen_mask; /* W64 */
static unsigned long long *avail;       /* W64 */
static unsigned char *inset;
static unsigned long long *valid;

static inline void setbit(unsigned long long *m, int i){ m[i>>6] |= 1ULL << (i & 63); }
static inline void clrbit(unsigned long long *m, int i){ m[i>>6] &= ~(1ULL << (i & 63)); }
static inline int getbit(const unsigned long long *m, int i){ return (m[i>>6] >> (i & 63)) & 1ULL; }

static void rebuild_avail(void){
    memcpy(avail, chosen_mask, W64 * 8); /* start from chosen to keep them out */
    for (int t = 0; t < W64; t++){
        unsigned long long cm = chosen_mask[t];
        while (cm){
            int b = __builtin_ctzll(cm); cm &= cm - 1;
            int v = (t << 6) + b;
            const unsigned long long *a = adj + (size_t)v * W64;
            for (int s = 0; s < W64; s++) avail[s] &= ~a[s];
        }
    }
    for (int t = 0; t < W64; t++) avail[t] &= ~chosen_mask[t] & valid[t];
}
static unsigned long long *valid;

static void apply_via_mask(int v){
    setbit(chosen_mask, v); inset[v] = 1;
    const unsigned long long *a = adj + (size_t)v * W64;
    for (int s = 0; s < W64; s++) avail[s] &= ~a[s];
    clrbit(avail, v);
}

static int greedy_fill(int randomize){
    int added = 0;
    for (;;){
        int total = 0;
        for (int t = 0; t < W64; t++) total += __builtin_popcountll(avail[t]);
        if (!total) return added;
        int pick = -1;
        if (!randomize){
            static int cand[16384];
            int nc = 0;
            for (int t = 0; t < W64 && nc < 16384; t++){
                unsigned long long m = avail[t];
                while (m && nc < 16384){
                    int b = __builtin_ctzll(m); m &= m - 1;
                    cand[nc++] = (t << 6) + b;
                }
            }
            if (!nc) return added;
            long bd = 1L << 60;
            int tries = nc < 24 ? nc : 24;
            for (int s = 0; s < tries; s++){
                int v = cand[rnd(nc)];
                long d = 0;
                const unsigned long long *a = adj + (size_t)v * W64;
                for (int s2 = 0; s2 < W64; s2++) d += __builtin_popcountll(a[s2] & avail[s2]);
                if (d < bd){ bd = d; pick = v; }
            }
        } else {
            int r = rnd(total), c = 0, found = -1;
            for (int t = 0; t < W64 && found < 0; t++){
                unsigned long long m = avail[t];
                int pc = __builtin_popcountll(m);
                if (c + pc > r){
                    unsigned long long mm = m;
                    int need = r - c;
                    for (int q = 0; q < need; q++) mm &= mm - 1;
                    found = (t << 6) + __builtin_ctzll(mm);
                    break;
                }
                c += pc;
            }
            pick = found;
        }
        if (pick < 0) return added;
        setbit(chosen_mask, pick); inset[pick] = 1;
        const unsigned long long *a = adj + (size_t)pick * W64;
        for (int s = 0; s < W64; s++) avail[s] &= ~a[s];
        clrbit(avail, pick);
        added++;
    }
}

static int count_chosen(void){
    int c = 0;
    for (int t = 0; t < W64; t++) c += __builtin_popcountll(chosen_mask[t]);
    return c;
}

int main(int argc, char **argv){
    unsigned long long SECONDS = argc > 2 ? strtoull(argv[2], 0, 10) : 600ULL;
    const char *tag = argc > 3 ? argv[3] : "d1";
    rngs ^= ((unsigned long long)tag[0] * 0x1000193ULL);
    FILE *f = fopen(argv[1], "rb");
    if (!f){ fprintf(stderr, "no adj\n"); return 1; }
    fread(&N, 4, 1, f); fread(&R, 4, 1, f);
    W64 = (N + 63) / 64;
    adj = malloc((size_t)N * W64 * 8);
    fread(adj, 8, (size_t)N * W64, f);
    fclose(f);
    wstr = malloc((size_t)N * 64);
    valid = malloc(W64 * 8);
    memset(valid, 0xff, W64 * 8);
    if (N & 63) valid[W64-1] = (1ULL << (N & 63)) - 1;
    char wfn[512]; snprintf(wfn, sizeof wfn, "%s.words", argv[1]);
    f = fopen(wfn, "r");
    { char line[256];
      for (int i = 0; i < N; i++){
          if (!fgets(line, sizeof line, f)){ fprintf(stderr, "words file short\n"); return 1; }
          line[strcspn(line, "\r\n")] = 0;
          strncpy(wstr[i], line, 63); wstr[i][63] = 0;
      } }
    fclose(f);
    fprintf(stderr, "[%s] N=%d W64=%d R=%d\n", tag, N, W64, R);

    chosen_mask = calloc(W64, 8);
    avail = malloc(W64 * 8);
    inset = calloc(N, 1);
    memcpy(avail, valid, W64 * 8);
    if (argc > 4){
        /* seed from witness file (JSON array of quoted words) */
        FILE *sf = fopen(argv[4], "r");
        if (sf){
            char buf[65536];
            size_t got = fread(buf, 1, sizeof buf - 1, sf); buf[got] = 0; fclose(sf);
            int seeded = 0;
            for (char *p = buf; *p; ){
                while (*p && *p != '"') p++;
                if (!*p) break;
                p++;
                char *e = p; while (*e && *e != '"') e++;
                *e = 0;
                for (int v = 0; v < N; v++){
                    if (strcmp(wstr[v], p) == 0){
                        if (!inset[v] && !getbit(chosen_mask, v)){
                            /* check availability */
                            const unsigned long long *a = adj + (size_t)v * W64;
                            int ok = 1;
                            for (int t = 0; t < W64 && ok; t++) if (avail[t] >> (v & 63) & 1ULL) { }
                            if (getbit(avail, v)){ apply_via_mask(v); seeded++; }
                        }
                        break;
                    }
                }
                p = e + 1;
            }
            fprintf(stderr, "[%s] seeded %d words from %s\n", tag, seeded, argv[4]);
        }
    }
    greedy_fill(0);
    int best = count_chosen();
    unsigned char *bestset = malloc(N); memcpy(bestset, inset, N);
    fprintf(stderr, "[%s] greedy seed=%d\n", tag, best);

    int prev_cur = best;
    time_t t0 = time(0);
    unsigned long long it = 0, stall = 0;
    char fnj[256]; snprintf(fnj, sizeof fnj, "best_%s.json", tag);
    while ((unsigned long long)(time(0) - t0) < SECONDS){
        it++;
        /* plateau walk: keep current state if equal to best, else rebuild from best */
        if (prev_cur < best || (prev_cur == best && (rnd64() & 1))){
            memset(chosen_mask, 0, W64 * 8);
            memset(inset, 0, N);
            for (int v = 0; v < N; v++) if (bestset[v]){ setbit(chosen_mask, v); inset[v] = 1; }
            rebuild_avail();
        } else {
            rebuild_avail();
        }
        int k = 1 + rnd(9);
        for (int q = 0; q < k; q++){
            /* remove random chosen */
            int total = count_chosen();
            if (!total) break;
            int r = rnd(total) + 1, c = 0, v = -1;
            for (int t = 0; t < W64 && v < 0; t++){
                unsigned long long m = chosen_mask[t];
                while (m){
                    int b = __builtin_ctzll(m); m &= m - 1;
                    if (++c == r){ v = (t << 6) + b; break; }
                }
            }
            if (v >= 0){ clrbit(chosen_mask, v); inset[v] = 0; }
        }
        rebuild_avail();
        greedy_fill(it & 1);
        int cur = count_chosen();
        if (cur > best){
            best = cur; memcpy(bestset, inset, N); stall = 0;
            FILE *g = fopen(fnj, "w");
            fprintf(g, "[");
            int first = 1;
            for (int v = 0; v < N; v++) if (bestset[v]) { fprintf(g, "%s\"%s\"", first ? "" : ",", wstr[v]); first = 0; }
            fprintf(g, "]");
            fclose(g);
            fprintf(stderr, "[%s] it=%llu NEW BEST %d (%llus)\n", tag, it, best, (unsigned long long)(time(0)-t0));
        }
        prev_cur = cur;
        if (cur <= best) stall++;
        if (stall > 150){
            stall = 0;
            memset(chosen_mask, 0, W64 * 8);
            memset(inset, 0, N);
            memcpy(avail, valid, W64 * 8);
            greedy_fill(1);
            cur = count_chosen();
            if (cur > best){
                best = cur; memcpy(bestset, inset, N);
                fprintf(stderr, "[%s] restart NEW BEST %d (%llus)\n", tag, best, (unsigned long long)(time(0)-t0));
            }
        }
    }
    fprintf(stderr, "[%s] done best=%d\n", tag, best);
    return 0;
}
