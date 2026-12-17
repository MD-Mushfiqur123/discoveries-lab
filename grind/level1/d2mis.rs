// d2mis.rs — Rust port of the bitset ILS maximum-independent-set engine
use std::convert::TryInto;
// for q-ary variable-length insertion-deletion codes.
// Usage: d2mis GRAPH.adj SECONDS TAG [SEED.json]   (GRAPH.adj.words required)
// Writes best_TAG.json on each improvement. No dependencies.

use std::collections::VecDeque;
use std::fs;
use std::io::Write;
use std::time::{Duration, Instant};

struct Graph {
    n: usize,
    nw: usize,
    adj: Vec<u64>, // n rows of nw words
    words: Vec<String>,
}

impl Graph {
    #[inline]
    fn row(&self, v: usize) -> &[u64] {
        let s = v * self.nw;
        &self.adj[s..s + self.nw]
    }
}

fn load(path: &str) -> Graph {
    let bytes = fs::read(path).expect("adj file");
    let rd_i32 = |b: &[u8], o: usize| i32::from_le_bytes([b[o], b[o + 1], b[o + 2], b[o + 3]]) as usize;
    let n = rd_i32(&bytes, 0);
    let _r = rd_i32(&bytes, 4);
    let nw = (n + 63) / 64;
    let mut adj = vec![0u64; n * nw];
    for i in 0..n * nw {
        let o = 8 + i * 8;
        adj[i] = u64::from_le_bytes(bytes[o..o + 8].try_into().unwrap());
    }
    let wtxt = fs::read_to_string(format!("{}.words", path)).ok();
    let mut words: Vec<String> = Vec::new();
    if let Some(t) = wtxt {
        for line in t.lines() {
            if words.len() == n {
                break;
            }
            words.push(line.trim().to_string());
        }
    }
    while words.len() < n {
        words.push(String::new());
    }
    Graph { n, nw, adj, words }
}

fn parse_seed(path: &str, g: &Graph) -> Vec<usize> {
    let t = fs::read_to_string(path).expect("seed file");
    let mut out = Vec::new();
    let mut idx: std::collections::HashMap<&str, usize> = std::collections::HashMap::new();
    for (i, w) in g.words.iter().enumerate() {
        idx.insert(w.as_str(), i);
    }
    let mut it = t.split('"');
    it.next();
    while let Some(chunk) = it.next() {
        if let Some(&v) = idx.get(chunk) {
            out.push(v);
        }
        it.next();
    }
    out
}

struct State<'a> {
    g: &'a Graph,
    chosen: Vec<u64>, // bitset of chosen vertices
    blocked: Vec<u64>, // chosen | neighbors(chosen)
    count: usize,
}

impl<'a> State<'a> {
    fn new(g: &'a Graph) -> Self {
        State { g, chosen: vec![0u64; g.nw], blocked: vec![0u64; g.nw], count: 0 }
    }
    #[inline]
    fn take(&mut self, v: usize) {
        let row = self.g.row(v);
        for i in 0..self.g.nw {
            self.blocked[i] |= row[i];
        }
        self.blocked[v >> 6] |= 1u64 << (v & 63);
        self.chosen[v >> 6] |= 1u64 << (v & 63);
        self.count += 1;
    }
    #[inline]
    fn drop(&mut self, v: usize) {
        // recompute blocked from scratch (cheap enough at kick time)
        self.chosen[v >> 6] &= !(1u64 << (v & 63));
        self.count -= 1;
        for i in 0..self.g.nw {
            self.blocked[i] = self.chosen[i];
        }
        for v2 in 0..self.g.n {
            if self.chosen[v2 >> 6] >> (v2 & 63) & 1 == 1 {
                let row = self.g.row(v2);
                for i in 0..self.g.nw {
                    self.blocked[i] |= row[i];
                }
            }
        }
    }
    fn greedy_fill(&mut self, rng: &mut Rng) {
        loop {
            // pick min-degree available vertex (degree counted within free set)
            let mut best_v: i64 = -1;
            let mut best_d: i32 = i32::MAX;
            let mut v = 0usize;
            while v < self.g.n {
                let w = v + 64 - ((v & 63) + 1);
                let mask_all = if v + 64 <= self.g.n { u64::MAX } else { (1u64 << (self.g.n - v)) - 1 };
                let _ = w;
                let free = !self.blocked[v >> 6] & mask_all << (v & 63);
                let mut m = free;
                while m != 0 {
                    let u = v + m.trailing_zeros() as usize;
                    let row = self.g.row(u);
                    let mut d = 0i32;
                    for i in 0..self.g.nw {
                        d += (row[i] & !self.blocked[i]).count_ones() as i32;
                    }
                    if d < best_d {
                        best_d = d;
                        best_v = u as i64;
                        if d == 0 {
                            break;
                        }
                    }
                    m &= m - 1;
                }
                v += 64;
                if best_d == 0 {
                    break;
                }
            }
            let v = match best_v {
                -1 => break,
                x => x as usize,
            };
            self.take(v);
            let _ = rng;
        }
    }
    fn kick(&mut self, rng: &mut Rng, k: usize) {
        for _ in 0..k {
            if self.count == 0 {
                break;
            }
            loop {
                let v = rng.below(self.g.n);
                if self.chosen[v >> 6] >> (v & 63) & 1 == 1 {
                    self.drop(v);
                    break;
                }
            }
        }
    }
}

// xorshift64* rng
struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 {
        let mut x = self.0;
        x ^= x >> 12;
        x ^= x << 25;
        x ^= x >> 27;
        self.0 = x;
        x.wrapping_mul(0x2545F4914F6CDD1D)
    }
    fn below(&mut self, n: usize) -> usize {
        (self.next() % n as u64) as usize
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 4 {
        eprintln!("usage: d2mis GRAPH.adj SECONDS TAG [SEED.json]");
        std::process::exit(2);
    }
    let g = load(&args[1]);
    let secs: u64 = args[2].parse().unwrap();
    let tag = args[3].clone();
    let seed = if args.len() > 4 { parse_seed(&args[4], &g) } else { Vec::new() };
    eprintln!("[{}] parsed seed {}", tag, seed.len());
    eprintln!("[{}] N={} W64={} seed={}", tag, g.n, g.nw, seed.len());

    let mut rng = Rng(0x9E3779B97F4A7C15 ^ std::process::id() as u64);
    let mut st = State::new(&g);
    for &v in &seed {
        if st.blocked[v >> 6] >> (v & 63) & 1 == 0 {
            st.take(v);
        }
    }
    eprintln!("[{}] initial takes done count={}", tag, st.count);
    st.greedy_fill(&mut rng);
    eprintln!("[{}] greedy done", tag);
    let mut best_count = st.count;
    let mut best_words: Vec<String> = (0..g.n)
        .filter(|&v| st.chosen[v >> 6] >> (v & 63) & 1 == 1)
        .map(|v| g.words[v].clone())
        .collect();
    eprintln!("[{}] greedy seed={}", tag, best_count);

    let out = format!("best_{}.json", tag);
    let start = Instant::now();
    let deadline = start + Duration::from_secs(secs);
    let mut iters: u64 = 0;
    while Instant::now() < deadline {
        // plateau-walk ILS: remove 1..k random chosen, greedy refill
        let k = 1 + rng.below(9);
        st.kick(&mut rng, k);
        st.greedy_fill(&mut rng);
        iters += 1;
        if st.count > best_count || (st.count == best_count && rng.next() & 1 == 0) {
            if st.count > best_count {
                best_count = st.count;
                best_words = (0..g.n)
                    .filter(|&v| st.chosen[v >> 6] >> (v & 63) & 1 == 1)
                    .map(|v| g.words[v].clone())
                    .collect();
                eprintln!("[{}] restart NEW BEST {} ({}s)", tag, best_count, start.elapsed().as_secs());
                if let Ok(mut f) = fs::File::create(&out) {
                    let js: Vec<String> = best_words.iter().map(|w| format!("\"{}\"", w)).collect();
                    let _ = writeln!(f, "[{}]", js.join(","));
                }
            } else if st.count == best_count {
                // keep equal-size state 50% of time (plateau walk)
                best_words = (0..g.n)
                    .filter(|&v| st.chosen[v >> 6] >> (v & 63) & 1 == 1)
                    .map(|v| g.words[v].clone())
                    .collect();
            }
        }
    }
    eprintln!("[{}] done iters={} best={}", tag, iters, best_count);
    println!("{} {} {}", tag, best_count, iters);
    let _ = VecDeque::<u8>::new(); // silence unused import if edited
}
