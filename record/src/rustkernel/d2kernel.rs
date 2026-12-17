use std::env;
use std::fs;
use std::sync::atomic::{AtomicU64, AtomicUsize, Ordering};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

const W: usize = 128;

#[derive(Clone, Copy)]
struct Mask([u64; W]);

impl Mask {
    fn zero() -> Mask { Mask([0u64; W]) }
    fn full(n: usize) -> Mask {
        let mut m = Mask([!0u64; W]);
        let full_words = n / 64;
        let rem = n % 64;
        for i in full_words..W { m.0[i] = 0; }
        if rem > 0 { m.0[full_words] = (1u64 << rem) - 1; }
        m
    }
    fn set(&mut self, i: usize) { self.0[i / 64] |= 1u64 << (i % 64); }
    fn has(&self, i: usize) -> bool { self.0[i / 64] >> (i % 64) & 1 == 1 }
    fn is_zero(&self) -> bool { self.0.iter().all(|&x| x == 0) }
    fn popcount(&self) -> u32 { self.0.iter().map(|x| x.count_ones()).sum() }
    fn lowest(&self) -> usize {
        for (i, &x) in self.0.iter().enumerate() {
            if x != 0 { return i * 64 + x.trailing_zeros() as usize; }
        }
        usize::MAX
    }
    fn bits(&self) -> Vec<usize> {
        let mut out = Vec::new();
        for (i, &x) in self.0.iter().enumerate() {
            let mut y = x;
            while y != 0 {
                let b = y & y.wrapping_neg();
                out.push(i * 64 + b.trailing_zeros() as usize);
                y ^= b;
            }
        }
        out
    }
    fn bits_iter(&self) -> BitsIter<'_> { BitsIter { words: &self.0, w: 0, base: 0, cur: 0 } }
    fn andnot(&self, other: &Mask) -> Mask {
        let mut r = *self;
        for i in 0..W { r.0[i] &= !other.0[i]; }
        r
    }
}

struct BitsIter<'a> { words: &'a [u64], w: usize, base: usize, cur: u64 }
impl<'a> Iterator for BitsIter<'a> {
    type Item = usize;
    fn next(&mut self) -> Option<usize> {
        loop {
            if self.cur != 0 {
                let b = self.cur & self.cur.wrapping_neg();
                self.cur ^= b;
                return Some(self.base * 64 + b.trailing_zeros() as usize);
            }
            if self.w >= self.words.len() { return None; }
            self.cur = self.words[self.w];
            self.base = self.w;
            self.w += 1;
        }
    }
}

impl std::ops::BitOr for Mask {
    type Output = Mask;
    fn bitor(self, o: Mask) -> Mask {
        let mut r = self;
        for i in 0..W { r.0[i] |= o.0[i]; }
        r
    }
}
impl std::ops::BitAnd for Mask {
    type Output = Mask;
    fn bitand(self, o: Mask) -> Mask {
        let mut r = self;
        for i in 0..W { r.0[i] &= o.0[i]; }
        r
    }
}

fn lcs(a: &[u8], b: &[u8]) -> usize {
    let (n, m) = (a.len(), b.len());
    if n == 0 || m == 0 { return 0; }
    let mut prev = vec![0u16; m + 1];
    let mut cur = vec![0u16; m + 1];
    for i in 1..=n {
        for j in 1..=m {
            cur[j] = if a[i - 1] == b[j - 1] { prev[j - 1] + 1 } else { prev[j].max(cur[j - 1]) };
        }
        std::mem::swap(&mut prev, &mut cur);
        cur[0] = 0;
    }
    prev[m] as usize
}

fn gen_space() -> Vec<Vec<u8>> {
    let mut out: Vec<Vec<u8>> = vec![Vec::new()];
    let mut cur: Vec<Vec<u8>> = vec![Vec::new()];
    for _ in 0..12 {
        let mut nxt = Vec::with_capacity(cur.len() * 2);
        for w in &cur {
            let mut a = w.clone(); a.push(b'0'); nxt.push(a);
            let mut b = w.clone(); b.push(b'1'); nxt.push(b);
        }
        out.extend(nxt.iter().cloned());
        cur = nxt;
    }
    out
}

fn parse_code(path: &str) -> Vec<String> {
    let s = fs::read_to_string(path).expect("code file");
    let bytes = s.as_bytes();
    let mut words = Vec::new();
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] == b'"' {
            let start = i + 1;
            let mut j = start;
            while j < bytes.len() && bytes[j] != b'"' { j += 1; }
            words.push(s[start..j].to_string());
            i = j + 1;
        } else { i += 1; }
    }
    words
}

struct Graph {
    words: Vec<Vec<u8>>,
    adj: Vec<Mask>,
}

fn build_graph() -> Graph {
    let words = gen_space();
    let n = words.len();
    let mut adj = vec![Mask::zero(); n];
    for v in 0..n {
        let lv = words[v].len();
        let row = &mut adj[v];
        for u in 0..n {
            if u == v { continue; }
            let lu = words[u].len();
            if (lv as i64 - lu as i64).abs() >= 3 { continue; }
            let d = lv + lu - 2 * lcs(&words[v], &words[u]);
            if d < 3 { row.set(u); }
        }
    }
    Graph { words, adj }
}

fn clique_cover_ub(av: &Mask, adj: &[Mask]) -> i64 {
    let mut remaining = *av;
    let mut cliques: i64 = 0;
    while !remaining.is_zero() {
        cliques += 1;
        let mut bv = usize::MAX;
        let mut bd: i64 = -1;
        for v in remaining.bits_iter() {
            let dd = (adj[v] & remaining).popcount() as i64;
            if dd > bd { bd = dd; bv = v; }
        }
        let mut clique = Mask::zero();
        clique.set(bv);
        let mut cand = remaining & adj[bv];
        while !cand.is_zero() {
            let v = cand.lowest();
            clique.set(v);
            cand = cand & adj[v] & remaining;
        }
        remaining = remaining.andnot(&clique);
    }
    cliques
}

struct Refill<'a> {
    adj: &'a [Mask],
    full: Mask,
    base: i64,
    best: i64,
    best_mask: Mask,
    timed_out: bool,
    deadline: Instant,
}

impl<'a> Refill<'a> {
    fn forbidden_of(skeep: &Mask, adj: &[Mask]) -> Mask {
        let mut f = Mask::zero();
        for v in skeep.bits_iter() { f = f | adj[v]; }
        f
    }

    fn run(&mut self, cand: &Mask) -> i64 {
        let forb = Self::forbidden_of(cand, self.adj);
        let avail = self.full.andnot(&forb).andnot(cand);
        if avail.is_zero() { return cand.popcount() as i64; }
        self.base = cand.popcount() as i64;
        self.best = 0;
        self.best_mask = Mask::zero();
        self.timed_out = false;
        self.bnb(0, Mask::zero(), &avail);
        self.base + self.best
    }

    fn bnb(&mut self, cnt: i64, chosen: Mask, av: &Mask) -> bool {
        if Instant::now() > self.deadline { self.timed_out = true; return false; }
        if av.is_zero() {
            if cnt > self.best { self.best = cnt; self.best_mask = chosen; }
            return true;
        }
        if cnt + clique_cover_ub(av, self.adj) <= self.best { return true; }
        let mut bv = usize::MAX;
        let mut bd: i64 = -1;
        for u in av.bits_iter() {
            let dd = (self.adj[u] & *av).popcount() as i64;
            if dd > bd { bd = dd; bv = u; }
        }
        let mut nb = Mask::zero();
        nb.set(bv);
        let a2 = av.andnot(&nb).andnot(&self.adj[bv]);
        if !self.bnb(cnt + 1, chosen | nb, &a2) { return false; }
        let a3 = av.andnot(&nb);
        self.bnb(cnt, chosen, &a3)
    }
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 2 || args[1] != "chain" {
        eprintln!("usage: d2kernel chain --code FILE --m M --max-deg D --budget SEC --dpr SEC");
        std::process::exit(1);
    }
    let mut code_path = String::new();
    let mut m: usize = 3;
    let mut max_deg: i64 = 2;
    let mut budget: f64 = 2400.0;
    let mut dpr: f64 = 2.0;
    let mut threads: usize = 4;
    let mut max_combos: u64 = u64::MAX;
    let mut i = 2;
    while i < args.len() {
        match args[i].as_str() {
            "--code" => { code_path = args[i + 1].clone(); i += 2; }
            "--m" => { m = args[i + 1].parse().unwrap(); i += 2; }
            "--max-deg" => { max_deg = args[i + 1].parse().unwrap(); i += 2; }
            "--budget" => { budget = args[i + 1].parse().unwrap(); i += 2; }
            "--dpr" => { dpr = args[i + 1].parse().unwrap(); i += 2; }
            "--threads" => { threads = args[i + 1].parse().unwrap(); i += 2; }
            "--max-combos" => { max_combos = args[i + 1].parse().unwrap(); i += 2; }
            _ => { i += 1; }
        }
    }
    let t0 = Instant::now();
    let g = build_graph();
    let n = g.words.len();
    let full = Mask::full(n);
    let widx: std::collections::HashMap<String, usize> = g
        .words
        .iter()
        .enumerate()
        .map(|(i, w)| (String::from_utf8(w.clone()).unwrap(), i))
        .collect();
    let code_words = parse_code(&code_path);
    let mut s = Mask::zero();
    for w in &code_words { s.set(widx[w.as_str()]); }
    let nb = code_words.len() as i64;

    let mut pool: Vec<(i64, usize)> = Vec::new();
    for v in 0..n {
        if s.has(v) { continue; }
        let d = (g.adj[v] & s).popcount() as i64;
        if d <= max_deg { pool.push((d, v)); }
    }
    pool.sort();
    println!("pool (deg<={})={} words", max_deg, pool.len());

    if m > pool.len() {
        println!("chain m={} pool={} combos=0 beats=[]", m, pool.len());
        return;
    }
    let total: u64 = {
        let p = pool.len();
        let mm = m as u64;
        let mut num: u128 = 1;
        for k in 0..mm { num = num * ((p as u128) - (k as u128)) / ((k as u128) + 1); }
        num as u64
    };
    if total > max_combos {
        println!("SKIP stage m={} max-deg={}: combos={} > limit {}", m, max_deg, total, max_combos);
        return;
    }
    println!("chain m={} pool={} combos={}", m, pool.len(), total);


struct Ctx<'a> {
    adj: &'a [Mask],
    pool: &'a [(i64, usize)],
    words: &'a [Vec<u8>],
    s: Mask,
    full: Mask,
    nb: i64,
    m: usize,
    dpr: f64,
    solved: &'a AtomicU64,
    timed: &'a AtomicU64,
    combo: &'a AtomicU64,
    beats: &'a Mutex<Vec<String>>,
    dl: Instant,
    t_start: Instant,
}

impl<'a> Ctx<'a> {
    fn rec(&self, idxs: &mut Vec<usize>, startv: usize, depth: usize) {
        if depth == self.m {
            let mut wmask = Mask::zero();
            for &a in idxs.iter() { wmask.set(self.pool[a].1); }
            let mut ok = true;
            for &a in idxs.iter() {
                let v = self.pool[a].1;
                let mut selfbit = Mask::zero(); selfbit.set(v);
                if !(self.adj[v] & wmask.andnot(&selfbit)).is_zero() { ok = false; break; }
            }
            if ok {
                let mut conf = Mask::zero();
                for &a in idxs.iter() { conf = conf | (self.adj[self.pool[a].1] & self.s); }
                let cand = self.s.andnot(&conf) | wmask;
                let mut rf = Refill { adj: self.adj, full: self.full, base: 0, best: 0, best_mask: Mask::zero(), timed_out: false, deadline: Instant::now() + Duration::from_secs_f64(self.dpr) };
                let sz = rf.run(&cand);
                if rf.timed_out { self.timed.fetch_add(1, Ordering::SeqCst); } else { self.solved.fetch_add(1, Ordering::SeqCst); }
                if sz > self.nb {
                    let ws: Vec<String> = idxs.iter().map(|&a| String::from_utf8(self.words[self.pool[a].1].clone()).unwrap()).collect();
                    let line = format!("{{\"words\":{:?},\"conf\":{},\"size\":{}}}", ws, conf.popcount(), sz);
                    println!("*** BEAT {:?} -> {}", ws, sz);
                    let mut b = self.beats.lock().unwrap();
                    b.push(line);
                    let _ = fs::write("/tmp/grind/rust_beats.json", format!("[{}]\n", b.join(",")));
                }
            }
            let nc = self.combo.fetch_add(1, Ordering::SeqCst) + 1;
            if nc % 50000 == 0 {
                println!("chain m={} {}/{} solved={} tmo={} beats={} ({:.0}s)", self.m, nc, u64::MAX, self.solved.load(Ordering::SeqCst), self.timed.load(Ordering::SeqCst), self.beats.lock().unwrap().len(), self.t_start.elapsed().as_secs_f64());
                use std::io::Write;
                let _ = std::io::stdout().flush();
            }
            return;
        }
        let mut v = startv;
        while v < self.pool.len() {
            if Instant::now() > self.dl { return; }
            idxs.push(v);
            self.rec(idxs, v + 1, depth + 1);
            idxs.pop();
            v += 1;
        }
    }
}
    let solved_c = AtomicU64::new(0);
    let timed_c = AtomicU64::new(0);
    let combo_c = AtomicU64::new(0);
    let beats: Mutex<Vec<String>> = Mutex::new(Vec::new());
    let next_first = AtomicUsize::new(0);
    let t_start = Instant::now();
    let dl = t_start + Duration::from_secs_f64(budget);

    {
        let ctx = Ctx { adj: &g.adj, pool: &pool, words: &g.words, s, full, nb, m, dpr, solved: &solved_c, timed: &timed_c, combo: &combo_c, beats: &beats, dl, t_start };
        std::thread::scope(|sc| {
            for _t in 0..threads {
                sc.spawn(|| {
                    let mut idxs: Vec<usize> = Vec::with_capacity(m);
                    loop {
                        if Instant::now() > dl { break; }
                        let f = next_first.fetch_add(1, Ordering::SeqCst);
                        if f >= pool.len() { break; }
                        idxs.clear();
                        idxs.push(f);
                        ctx.rec(&mut idxs, f + 1, 1);
                    }
                });
            }
        });
    }
    let solved = solved_c.load(Ordering::SeqCst);
    let timed_out = timed_c.load(Ordering::SeqCst);
    let ncombo = combo_c.load(Ordering::SeqCst);
    let solved = solved_c.load(Ordering::SeqCst);
    let timed_out = timed_c.load(Ordering::SeqCst);
    let ncombo = combo_c.load(Ordering::SeqCst);
    println!("chain DONE solved={} tmo={} beats={} ({:.0}s)", solved, timed_out, beats.lock().unwrap().len(), t0.elapsed().as_secs_f64());
    fs::write("/tmp/grind/rust_beats.json", format!("[{}]\n", beats.lock().unwrap().join(","))).ok();
}
