// d2g_cuda.cu — GPU port of d2g's refill (v0.1, correctness-first).
//
// HONEST STATUS: written without GPU hardware or nvcc — never compiled or
// run. The differential gate is the ONLY acceptance test. Until it passes on
// real hardware this is engineering-in-progress; no result is claimed.
//
// DIFFERENTIAL GATE:
//   CPU: d2g chain --code bench.json --m 2 --max-deg 2 --budget 300 --dpr 2
//        --threads 1 --max-combos 40000 --refill-dump cpu.txt
//        (expect: chain DONE solved=16808, 16808 dump lines)
//   GPU: ./d2g_cuda --code bench.json --adj adj.bin --m 2 --max-deg 2
//        --max-combos 40000 --refill-dump gpu.txt
//   PASS iff sort(cpu.txt) == sort(gpu.txt), both 16808 lines, oom=0.
//
// v0.1 DESIGN (deliberately simple):
//   - one THREAD per combo; refill = serial exact DFS, LIFO worklist of
//     (cnt, av) nodes from a preallocated pool with free-list.
//   - one kernel launch per combo (batch=1) — no batching complexity in
//     v0.1; launch overhead ~50us is acceptable (v0.2 batches after the
//     gate passes).
//   - bound = greedy clique cover (valid UB regardless of greedy choices).
//   - OOM -> honest flag (exit 3); gate requires oom=0.

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <string>
#include <vector>
#include <fstream>
#include <map>
#include <algorithm>

#define NW 128
typedef unsigned long long u64;

struct Node {
    u64 av[NW];
    int cnt;
    int next;
};

#define CK2(x) CK(x)
#define CK(x) do { cudaError_t e = (x); if (e != cudaSuccess) { \
    fprintf(stderr, "CUDA error %s @%d\n", cudaGetErrorString(e), __LINE__); exit(2); } } while (0)

__device__ int dev_popcnt(const u64* a, int n) {
    int s = 0;
    for (int i = 0; i < n; i++) s += __popcll(a[i]);
    return s;
}

__device__ int dev_lowest(const u64* a, int n) {
    for (int i = 0; i < n; i++)
        if (a[i]) {
            u64 b = a[i] & (~a[i] + 1ULL);
            return i * 64 + (__ffsll(b) - 1);
        }
    return -1;
}

__device__ int dev_is_zero(const u64* a, int n) {
    for (int i = 0; i < n; i++) if (a[i]) return 0;
    return 1;
}

__device__ int dev_ccub(const u64* av, const u64* adj, int n) {
    u64 remaining[NW];
    u64 clique[NW];
    u64 candm[NW];
    for (int i = 0; i < n; i++) remaining[i] = av[i];
    int cliques = 0;
    for (;;) {
        if (dev_is_zero(remaining, n)) break;
        cliques++;
        int bv = -1;
        long long bd = -1;
        for (int i = 0; i < n; i++) {
            u64 w = remaining[i];
            while (w) {
                u64 b = w & (~w + 1ULL);
                w ^= b;
                int v = i * 64 + (__ffsll(b) - 1);
                const u64* row = adj + (size_t)v * NW;
                long long dd = 0;
                for (int k = 0; k < n; k++) dd += __popcll(row[k] & remaining[k]);
                if (dd > bd) { bd = dd; bv = v; }
            }
        }
        for (int k = 0; k < NW; k++) clique[k] = 0;
        clique[bv >> 6] |= 1ULL << (bv & 63);
        const u64* brow = adj + (size_t)bv * NW;
        for (int k = 0; k < n; k++) candm[k] = remaining[k] & brow[k];
        for (;;) {
            int v = dev_lowest(candm, n);
            if (v < 0) break;
            clique[v >> 6] |= 1ULL << (v & 63);
            const u64* r2 = adj + (size_t)v * NW;
            for (int k = 0; k < n; k++) candm[k] &= r2[k] & remaining[k];
        }
        for (int k = 0; k < n; k++) remaining[k] &= ~clique[k];
    }
    return cliques;
}

// gridDim=1, blockDim=1: single thread refills exactly one combo
extern "C" __global__ void refill_kernel(
    const u64* adj, const u64* cand, const u64* full, int n,
    int poolCap, int* best_out, int* oom_out, Node* pool)
{
    if (blockIdx.x != 0 || threadIdx.x != 0) return;
    int worklist = -1, freelist = -1, bump = 0;
    long long best = dev_popcnt(cand, n);
    int oom = 0;

    {
        int r = (bump < poolCap) ? bump++ : -1;
        if (r < 0) oom = 1;
        else {
            Node* nd = &pool[r];
            nd->cnt = 0;
            for (int k = 0; k < n; k++) {
                u64 forb = 0;
                u64 c = cand[k];
                while (c) {
                    u64 b = c & (~c + 1ULL);
                    c ^= b;
                    int v = k * 64 + (__ffsll(b) - 1);
                    const u64* row = adj + (size_t)v * NW;
                    for (int j = 0; j < n; j++) forb |= row[j];
                }
                nd->av[k] = full[k] & ~forb & ~cand[k];
            }
            nd->next = worklist;
            worklist = r;
        }
    }

    while (worklist >= 0 && !oom) {
        int idx = worklist;
        Node* nd = &pool[idx];
        worklist = nd->next;

        if (dev_is_zero(nd->av, n)) {
            if ((long long)nd->cnt > best) best = nd->cnt;
            nd->next = freelist; freelist = idx;
            continue;
        }
        long long ub = dev_ccub(nd->av, adj, n);
        if ((long long)nd->cnt + ub <= best) {
            nd->next = freelist; freelist = idx;
            continue;
        }
        int bv = -1;
        long long bd = -1;
        for (int i = 0; i < n; i++) {
            u64 w = nd->av[i];
            while (w) {
                u64 b = w & (~w + 1ULL);
                w ^= b;
                int v = i * 64 + (__ffsll(b) - 1);
                const u64* row = adj + (size_t)v * NW;
                long long dd = 0;
                for (int k = 0; k < n; k++) dd += __popcll(row[k] & nd->av[k]);
                if (dd > bd) { bd = dd; bv = v; }
            }
        }
        u64 bitv = 1ULL << (bv & 63);
        int wv = bv >> 6;
        const u64* brow = adj + (size_t)bv * NW;

        int c1 = (bump < poolCap) ? bump++ : -1;
        int c2 = (bump < poolCap) ? bump++ : -1;
        if (c1 < 0 || c2 < 0) { oom = 1; break; }
        Node* n1 = &pool[c1];
        n1->cnt = nd->cnt + 1;
        for (int k = 0; k < n; k++) n1->av[k] = nd->av[k];
        n1->av[wv] &= ~bitv;
        for (int k = 0; k < n; k++) n1->av[k] &= ~brow[k];
        Node* n2 = &pool[c2];
        n2->cnt = nd->cnt;
        for (int k = 0; k < n; k++) n2->av[k] = nd->av[k];
        n2->av[wv] &= ~bitv;
        n2->next = worklist;
        n1->next = c2;
        worklist = c1;
        nd->next = freelist; freelist = idx;
    }

    *best_out = oom ? -1 : (int)best;
    *oom_out = oom;
}

// host enumeration state (file-scope so the recursive enumerator can use it)
static std::vector<u64> g_adj_h, g_s_h, g_hcand;
static std::vector<std::pair<int, int>> g_pool_h;
static std::vector<std::string> g_words_h;
static std::vector<int> g_idxs;
static std::ofstream g_dump;
static int g_m = 3, g_n = 8191, g_poolcap = 65536;
static long long g_nb = 0, g_stop = -1, g_done = 0, g_skipped = 0, g_beats = 0, g_oomTotal = 0;
static u64 *g_dadj = nullptr, *g_dcand = nullptr, *g_dfull = nullptr;
static Node *g_dpool = nullptr;
static int *g_dbest = nullptr, *g_doom = nullptr;
static int h_best_v = 0, h_oom_v = 0;

static std::vector<std::string> parse_code_json(const std::string& s) {
    std::vector<std::string> words;
    for (size_t i = 0; i < s.size(); i++) {
        if (s[i] == '"') {
            size_t j = i + 1;
            while (j < s.size() && s[j] != '"') j++;
            words.push_back(s.substr(i + 1, j - i - 1));
            i = j;
        }
    }
    return words;
}

int main(int argc, char** argv) {
    std::string codePath, adjPath, dumpPath;
    int m = 3, maxdeg = 2, poolCap = 65536;
    long long maxCombos = -1, stopCombos = -1;
    for (int i = 1; i < argc; i++) {
        std::string a = argv[i];
        auto nx = [&]() { return std::string(argv[++i]); };
        if (a == "--code") codePath = nx();
        else if (a == "--adj") adjPath = nx();
        else if (a == "--m") m = std::stoi(nx());
        else if (a == "--max-deg") maxdeg = std::stoi(nx());
        else if (a == "--max-combos") maxCombos = std::stoll(nx());
        else if (a == "--stop-combos") stopCombos = std::stoll(nx());
        else if (a == "--refill-dump") dumpPath = nx();
        else if (a == "--pool-nodes") poolCap = std::stoi(nx());
    }
    if (codePath.empty() || adjPath.empty()) {
        fprintf(stderr, "usage: d2g_cuda --code F --adj F [--m M --max-deg D --max-combos N --stop-combos N --refill-dump F --pool-nodes N]\n");
        return 1;
    }

    // universe: all binary strings of length 0..12 (8191 words)
    int n = 8191;
    std::vector<std::string> words;
    {
        std::vector<std::string> cur{""};
        for (int len = 0; len <= 12; len++) {
            for (auto& w : cur) words.push_back(w);
            std::vector<std::string> nxw;
            for (auto& w : cur) { nxw.push_back(w + "0"); nxw.push_back(w + "1"); }
            cur = nxw;
        }
    }
    if ((int)words.size() != n) { fprintf(stderr, "universe %zu != %d\n", words.size(), n); return 2; }

    std::vector<u64> adj((size_t)n * NW);
    {
        std::ifstream f(adjPath, std::ios::binary);
        if (!f || !f.read((char*)adj.data(), (std::streamsize)adj.size() * 8)) {
            fprintf(stderr, "adj read failed\n"); return 2;
        }
    }
    std::vector<u64> full(NW, 0);
    for (int i = 0; i < n; i++) full[i >> 6] |= 1ULL << (i & 63);

    std::ifstream cf(codePath);
    std::string cs((std::istreambuf_iterator<char>(cf)), std::istreambuf_iterator<char>());
    auto codeWords = parse_code_json(cs);
    std::vector<u64> s(NW, 0);
    std::map<std::string, int> widx;
    for (int i = 0; i < n; i++) widx[words[i]] = i;
    for (auto& w : codeWords) {
        auto it = widx.find(w);
        if (it == widx.end()) { fprintf(stderr, "code word %s not in universe\n", w.c_str()); return 2; }
        s[it->second >> 6] |= 1ULL << (it->second & 63);
    }
    long long nb = (long long)codeWords.size();

    std::vector<std::pair<int, int>> pool;  // (deg, word index) — Rust order
    for (int v = 0; v < n; v++) {
        if ((s[v >> 6] >> (v & 63)) & 1ULL) continue;
        int deg = 0;
        const u64* row = &adj[(size_t)v * NW];
        for (int k = 0; k < NW; k++) deg += __builtin_popcountll(row[k] & s[k]);
        if (deg <= maxdeg) pool.push_back({deg, v});
    }
    std::sort(pool.begin(), pool.end());
    fprintf(stderr, "pool(deg<=%d)=%zu\n", maxdeg, pool.size());

    unsigned long long P = pool.size();
    if (m > (int)P) { printf("combos=0\n"); return 0; }
    unsigned long long total = 1;
    for (int k = 0; k < m; k++) total = total * (P - k) / (k + 1);
    if (maxCombos >= 0 && total > (unsigned long long)maxCombos) {
        printf("SKIP stage m=%d max-deg=%d: combos=%llu > limit %lld\n", m, maxdeg, total, maxCombos);
        return 0;
    }
    printf("chain m=%d pool=%zu combos=%llu\n", m, pool.size(), total);

    u64* d_adj; CK(cudaMalloc(&d_adj, adj.size() * 8));
    CK(cudaMemcpy(d_adj, adj.data(), adj.size() * 8, cudaMemcpyHostToDevice));
    u64* d_full; CK(cudaMalloc(&d_full, NW * 8));
    CK(cudaMemcpy(d_full, full.data(), NW * 8, cudaMemcpyHostToDevice));
    u64* d_cand; CK(cudaMalloc(&d_cand, NW * 8));
    int* d_best; CK(cudaMalloc(&d_best, 4));
    int* d_oom; CK(cudaMalloc(&d_oom, 4));
    Node* d_pool; CK(cudaMalloc(&d_pool, (size_t)poolCap * sizeof(Node)));

    g_adj_h = adj; g_s_h = s; g_pool_h = pool; g_words_h = words;
    g_hcand.assign(NW, 0); g_idxs.assign(m, 0);
    g_m = m; g_n = n; g_poolcap = poolCap; g_nb = nb; g_stop = stopCombos;
    g_dadj = d_adj; g_dcand = d_cand; g_dfull = d_full; g_dpool = d_pool;
    g_dbest = d_best; g_doom = d_oom;
    if (!dumpPath.empty()) g_dump.open(dumpPath);

    // recursive combination enumeration in Rust order
    struct Rec {
        static void run(int start, int depth) {
            if (g_stop >= 0 && g_done >= g_stop) return;
            if (depth == g_m) {
                bool ok = true;
                for (int a = 0; a < g_m && ok; a++) {
                    int va = g_pool_h[g_idxs[a]].second;
                    for (int b = a + 1; b < g_m && ok; b++) {
                        int vb = g_pool_h[g_idxs[b]].second;
                        if ((g_adj_h[(size_t)va * NW + (vb >> 6)] >> (vb & 63)) & 1ULL) ok = false;
                    }
                }
                if (!ok) { g_skipped++; return; }
                u64 wmask[NW], conf[NW];
                for (int k = 0; k < NW; k++) { wmask[k] = 0; conf[k] = 0; }
                for (int a = 0; a < g_m; a++) {
                    int v = g_pool_h[g_idxs[a]].second;
                    wmask[v >> 6] |= 1ULL << (v & 63);
                    const u64* row = &g_adj_h[(size_t)v * NW];
                    for (int k = 0; k < NW; k++) conf[k] |= row[k] & g_s_h[k];
                }
                for (int k = 0; k < NW; k++) g_hcand[k] = (g_s_h[k] & ~conf[k]) | wmask[k];

                CK2(cudaMemcpy(g_dcand, g_hcand.data(), NW * 8, cudaMemcpyHostToDevice));
                refill_kernel<<<1, 1>>>(g_dadj, g_dcand, g_dfull, g_n, g_poolcap, g_dbest, g_doom, g_dpool);
                CK2(cudaGetLastError());
                CK2(cudaDeviceSynchronize());
                CK2(cudaMemcpy(&h_best_v, g_dbest, 4, cudaMemcpyDeviceToHost));
                CK2(cudaMemcpy(&h_oom_v, g_doom, 4, cudaMemcpyDeviceToHost));
                if (h_oom_v) { g_oomTotal++; return; }
                if (g_dump.is_open()) g_dump << h_best_v << "\n";
                if ((long long)h_best_v > g_nb) {
                    g_beats++;
                    printf("*** BEAT size=%d words=[", h_best_v);
                    for (int a = 0; a < g_m; a++)
                        printf("%s%s", a ? "," : "", g_words_h[g_pool_h[g_idxs[a]].second].c_str());
                    printf("]\n");
                    fflush(stdout);
                }
                g_done++;
            }
            for (int v = start; v < (int)g_pool_h.size(); v++) {
                if (g_stop >= 0 && g_done >= g_stop) return;
                g_idxs[depth] = v;
                run(v + 1, depth + 1);
            }
        }
    };

    Rec::run(0, 0);

    if (g_dump.is_open()) g_dump.close();
    fprintf(stderr, "chain DONE gpu processed=%lld skipped=%lld beats=%lld oom=%lld\n",
            g_done, g_skipped, g_beats, g_oomTotal);
    return (g_oomTotal == 0) ? 0 : 3;
}
