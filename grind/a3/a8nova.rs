// a8nova — next-gen MIS solver for the A3(8,3,5) conflict graph.
// Architecture gems:
//   1. cnt[] block-count state: take/drop in O(deg)=O(46) instead of O(chosen*W64)
//   2. true Metropolis SA with reheating on new records
//   3. neighbor lists (cache-friendly) instead of bitset rows
//   4. xorshift128+ rng
// Usage: a8nova GRAPH.adj SECONDS TAG [SEED.json] [RNGSEED]
// Writes best_TAG.json (JSON array of words).

use std::env;
use std::fs;
use std::time::{Duration, Instant};

struct Rng(u64, u64);
impl Rng {
    fn new(seed: u64) -> Rng {
        let mut s = seed.wrapping_mul(0x9E3779B97F4A7C15) | 1;
        s ^= s >> 30; s = s.wrapping_mul(0xBF58476D1CE4E5B9); s ^= s >> 27;
        s = s.wrapping_mul(0x94D049BB133111EB); s ^= s >> 31;
        Rng(s, s.wrapping_add(0x9E3779B97F4A7C15))
    }
    #[inline]
    fn next(&mut self) -> u64 {
        let (mut x, mut y) = (self.0, self.1);
        x ^= x << 23;
        x ^= x >> 17;
        x ^= y ^ (y >> 26);
        self.0 = y; self.1 = x;
        y.wrapping_add(x)
    }
    #[inline]
    fn below(&mut self, n: usize) -> usize { (self.next() % n as u64) as usize }
    #[inline]
    fn unit(&mut self) -> f64 { (self.next() >> 11) as f64 / (1u64 << 53) as f64 }
}

struct Graph {
    n: usize,
    adj: Vec<Vec<u32>>,     // neighbor lists
    words: Vec<String>,
}

fn load(path: &str) -> Graph {
    let bytes = fs::read(path).expect("adj file");
    let rd_u32 = |b: &[u8], o: usize| -> usize {
        u32::from_le_bytes([b[o], b[o+1], b[o+2], b[o+3]]) as usize
    };
    let n = rd_u32(&bytes, 0);
    let w64 = rd_u32(&bytes, 4);
    let mut adj = vec![Vec::with_capacity(64); n];
    for i in 0..n {
        let row_off = 8 + i * w64 * 8;
        for k in 0..w64 {
            let mut chunk = [0u8; 8];
            chunk.copy_from_slice(&bytes[row_off + k*8 .. row_off + k*8 + 8]);
            let mut m = u64::from_le_bytes(chunk);
            while m != 0 {
                let j = k * 64 + m.trailing_zeros() as usize;
                adj[i].push(j as u32);
                m &= m - 1;
            }
        }
    }
    let wtxt = fs::read_to_string(format!("{}.words", path)).expect("words file");
    let words: Vec<String> = wtxt.lines().map(|s| s.trim().to_string()).collect();
    assert_eq!(words.len(), n, "words count mismatch");
    Graph { n, adj, words }
}

struct State<'a> {
    g: &'a Graph,
    chosen: Vec<bool>,
    cnt: Vec<i32>,          // cnt[v] = number of chosen neighbors of v
    count: usize,
}
impl<'a> State<'a> {
    fn new(g: &'a Graph) -> State<'a> {
        State { g, chosen: vec![false; g.n], cnt: vec![0; g.n], count: 0 }
    }
    #[inline]
    fn is_free(&self, v: usize) -> bool { !self.chosen[v] && self.cnt[v] == 0 }
    #[inline]
    fn take(&mut self, v: usize) {
        self.chosen[v] = true;
        for &w in &self.g.adj[v] { self.cnt[w as usize] += 1; }
        self.count += 1;
    }
    #[inline]
    fn drop(&mut self, v: usize) {
        self.chosen[v] = false;
        for &w in &self.g.adj[v] { self.cnt[w as usize] -= 1; }
        self.count -= 1;
    }
    fn random_free(&self, rng: &mut Rng) -> Option<usize> {
        let n = self.g.n;
        let start = rng.below(n);
        for k in 0..n {
            let v = (start + k) % n;
            if self.is_free(v) { return Some(v); }
        }
        None
    }
    fn random_chosen(&self, rng: &mut Rng) -> Option<usize> {
        if self.count == 0 { return None; }
        loop {
            let v = rng.below(self.g.n);
            if self.chosen[v] { return Some(v); }
        }
    }
    fn greedy_fill(&mut self, rng: &mut Rng) {
        loop {
            let mut best_v: i64 = -1;
            let mut best_d = i32::MAX;
            let start = rng.below(self.g.n);
            for k in 0..self.g.n {
                let v = (start + k) % self.g.n;
                if !self.is_free(v) { continue; }
                let mut d = 0i32;
                for &w in &self.g.adj[v] {
                    if self.cnt[w as usize] == 0 { d += 1; }
                }
                if d < best_d { best_d = d; best_v = v as i64; }
            }
            if best_v < 0 { break; }
            self.take(best_v as usize);
        }
    }
    fn supports_of(&self, v: usize) -> u32 {
        let mut m = 0u32;
        for (p, c) in self.g.words[v].bytes().enumerate() { if c != b'0' { m |= 1 << p; } }
        m
    }
    fn drop_support(&mut self, mask: u32) {
        for v in 0..self.g.n {
            if self.chosen[v] && self.supports_of(v) == mask { self.drop(v); }
        }
    }
    fn support_kick1(&mut self, rng: &mut Rng) {
        let v = match self.random_chosen(rng) { Some(v) => v, None => return };
        let m = self.supports_of(v);
        self.drop_support(m);
    }
    fn support_kick2(&mut self, rng: &mut Rng) {
        let v = match self.random_chosen(rng) { Some(v) => v, None => return };
        let m = self.supports_of(v);
        self.drop_support(m);
        let v2 = match self.random_chosen(rng) { Some(v) => v, None => return };
        let m2 = self.supports_of(v2);
        if m2 != m { self.drop_support(m2); }
    }
    #[allow(dead_code)]
    fn support_kick(&mut self, rng: &mut Rng) {
        // drop all chosen words of 1-2 random supports (5 nonzero positions)
        for _ in 0..(1 + rng.below(2)) {
            let target = rng.below(256);   // 8-bit support mask space
            for v in 0..self.g.n {
                if !self.chosen[v] { continue; }
                let w = &self.g.words[v];
                let mut m = 0u32;
                for (p, c) in w.bytes().enumerate() {
                    if c != b'0' { m |= 1 << p; }
                }
                if m == target as u32 {
                    self.drop(v);
                }
            }
        }
        self.greedy_fill(rng);
    }
}

fn save_best(g: &Graph, st: &State, tag: &str) {
    let mut out = String::from("[");
    for v in 0..g.n {
        if st.chosen[v] {
            if out.len() > 1 { out.push(','); }
            out.push('"'); out.push_str(&g.words[v]); out.push('"');
        }
    }
    out.push_str("]\n");
    let _ = fs::write(format!("best_{}.json", tag), out);
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 4 {
        eprintln!("usage: a8nova GRAPH.adj SECONDS TAG [SEED.json] [RNGSEED]");
        std::process::exit(2);
    }
    let g = load(&args[1]);
    let secs: u64 = args[2].parse().unwrap();
    let tag = args[3].clone();
    let mut rng = Rng::new(if args.len() > 5 { args[5].parse().unwrap_or(42) } else { 42 });

    let mut st = State::new(&g);
    let mut best: Vec<usize> = Vec::new();
    if args.len() > 4 {
        if let Ok(seed_txt) = fs::read_to_string(&args[4]) {
            for w in seed_txt.split(|c: char| c == '"' || c == '[' || c == ']' || c == ',' || c.is_whitespace()) {
                if w.len() == 8 {
                    for v in 0..g.n {
                        if g.words[v] == w && st.is_free(v) { st.take(v); break; }
                    }
                }
            }
            eprintln!("[{}] seed={}", tag, st.count);
        }
    }
    st.greedy_fill(&mut rng);
    eprintln!("[{}] greedy={}", tag, st.count);
    if st.count > best.len() { best = (0..g.n).filter(|&v| st.chosen[v]).collect(); save_best(&g, &st, &tag); }

    let start = Instant::now();
    let deadline = start + Duration::from_secs(secs);
    let t0: f64 = 0.50;
    let t1: f64 = 0.004;
    let mut t = t0;
    let mut iters: u64 = 0u64;
    let mut since_best: u64 = 0;
    while Instant::now() < deadline {
        iters += 1;
        since_best += 1;

        // a8kick-style structured kick + mixed refill (on fast cnt-state)
        let mv = rng.below(10);
        if mv <= 3 {
            let k = 1 + rng.below(8);
            for _ in 0..k {
                if let Some(v) = st.random_chosen(&mut rng) { st.drop(v); }
            }
        } else if mv <= 5 {
            st.support_kick1(&mut rng);
        } else if mv <= 7 {
            st.support_kick2(&mut rng);
        } else {
            let k = 10 + rng.below(21);
            for _ in 0..k {
                if let Some(v) = st.random_chosen(&mut rng) { st.drop(v); }
            }
        }
        // refill: 70% random free take, 30% min-degree greedy take
        loop {
            let mut free_v: i64 = -1;
            let start = rng.below(g.n);
            for k in 0..g.n {
                let v = (start + k) % g.n;
                if st.is_free(v) { free_v = v as i64; break; }
            }
            if free_v >= 0 && rng.below(10) < 7 {
                st.take(free_v as usize);
                continue;
            }
            let mut best_v: i64 = -1;
            let mut best_d = i32::MAX;
            let start = rng.below(g.n);
            for k in 0..g.n {
                let v = (start + k) % g.n;
                if !st.is_free(v) { continue; }
                let mut d = 0i32;
                for &w in &g.adj[v] { if st.cnt[w as usize] == 0 { d += 1; } }
                if d < best_d { best_d = d; best_v = v as i64; }
            }
            if best_v < 0 { break; }
            st.take(best_v as usize);
        }
        if st.count > best.len() {
            best = (0..g.n).filter(|&v| st.chosen[v]).collect();
            save_best(&g, &st, &tag);
            since_best = 0;
            eprintln!("[{}] NEW BEST {} ({}s iters={})", tag, best.len(), start.elapsed().as_secs(), iters);
        }
        if since_best % 2_000_000 == 0 && st.count < best.len() {
            // periodic re-anchor to best
            for v in 0..g.n { if st.chosen[v] { st.drop(v); } }
            for &v in &best { st.take(v); }
        }
    }
    eprintln!("[{}] done best={} iters={}", tag, best.len(), iters);
    println!("{} {} {}", tag, best.len(), iters);
}
