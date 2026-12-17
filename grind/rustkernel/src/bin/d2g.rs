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
    fn andnot(&self, other: &Mask) -> Mask {
        let mut r = *self;
        for i in 0..W { r.0[i] &= !other.0[i]; }
        r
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
        for v in remaining.bits() {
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


struct SCtx<'a> {
    adj: &'a [Mask],
    pool: &'a [(i64, usize)],
    words: &'a [Vec<u8>],
    s: Mask,
    full: Mask,
    nb: i64,
    m: usize,
    dpr: f64,
    max_combos: u64,
    stop: u64,
    refill_dump: Option<&'a Mutex<std::io::BufWriter<fs::File>>>,
    solved: &'a AtomicU64,
    timed: &'a AtomicU64,
    combo: &'a AtomicU64,
    beats: &'a Mutex<Vec<String>>,
    dl: Instant,
    t_start: Instant,
}

struct Frame {
    cnt: i64,
    chosen: Mask,
    av: Mask,
    bv: usize,
    branch: u8,
}
fn refill_frontier(adj: &[Mask], full: &Mask, cand: &Mask, deadline: Instant, timed: &mut bool, nthreads: usize) -> i64 {
    let mut forb = Mask::zero();
    for v in cand.bits() { forb = forb | adj[v]; }
    let avail = full.andnot(&forb).andnot(cand);
    if avail.is_zero() { return cand.popcount() as i64; }
    let base = cand.popcount() as i64;
    let mut best = 0i64;
    type State = (i64, Mask, Mask);
    let mut frontier: Vec<State> = vec![(0, Mask::zero(), avail)];
    const CAP: usize = 120_000;
    while !frontier.is_empty() {
        if Instant::now() > deadline { *timed = true; break; }
        let next: Mutex<Vec<State>> = Mutex::new(Vec::new());
        let bestup: Mutex<i64> = Mutex::new(i64::MIN);
        std::thread::scope(|sc| {
            let chunk = (frontier.len() + nthreads - 1) / nthreads;
            for part in frontier.chunks(chunk.max(1)) {
                sc.spawn(|| {
                    let mut out: Vec<State> = Vec::new();
                    let mut lb = i64::MIN;
                    for &(cnt, chosen, av) in part.iter() {
                        if av.is_zero() {
                            if cnt > lb { lb = cnt; }
                            continue;
                        }
                        if cnt + clique_cover_ub(&av, adj) as i64 <= best { continue; }
                        let mut bv = usize::MAX;
                        let mut bd: i64 = -1;
                        for u in av.bits() {
                            let dd = (adj[u] & av).popcount() as i64;
                            if dd > bd { bd = dd; bv = u; }
                        }
                        let mut nb = Mask::zero();
                        nb.set(bv);
                        out.push((cnt + 1, chosen | nb, av.andnot(&nb).andnot(&adj[bv])));
                        out.push((cnt, chosen, av.andnot(&nb)));
                    }
                    if lb > *bestup.lock().unwrap() { *bestup.lock().unwrap() = lb; }
                    next.lock().unwrap().extend(out);
                });
            }
        });
        let lb = *bestup.lock().unwrap();
        if lb > best { best = lb; }
        let mut nextv = next.into_inner().unwrap();
        if nextv.len() > 4096 {
            nextv.sort_by(|x, y| x.2 .0.as_slice().cmp(y.2 .0.as_slice()));
            nextv.dedup_by(|a, b| {
                if a.2 .0.as_slice() == b.2 .0.as_slice() {
                    if a.0 > b.0 { b.0 = a.0; }
                    true
                } else { false }
            });
        }
        if nextv.len() > CAP {
            for (cnt, chosen, av) in nextv.drain(..) {
                if av.is_zero() { if cnt > best { best = cnt; } continue; }
                let mut mini: Vec<(i64, Mask, Mask)> = vec![(cnt, chosen, av)];
                while let Some((c, ch, a)) = mini.pop() {
                    if Instant::now() > deadline { *timed = true; break; }
                    if a.is_zero() { if c > best { best = c; } continue; }
                    if c + clique_cover_ub(&a, adj) as i64 <= best { continue; }
                    let mut bv = usize::MAX;
                    let mut bd: i64 = -1;
                    for u in a.bits() {
                        let dd = (adj[u] & a).popcount() as i64;
                        if dd > bd { bd = dd; bv = u; }
                    }
                    let mut nb = Mask::zero();
                    nb.set(bv);
                    mini.push((c, ch, a.andnot(&nb)));
                    mini.push((c + 1, ch | nb, a.andnot(&nb).andnot(&adj[bv])));
                }
                if *timed { break; }
            }
            break;
        }
        frontier = nextv;
    }
    base + best
}

fn rec(ctx: &SCtx, idxs: &mut Vec<usize>, startv: usize, depth: usize, nthreads: usize) {
    if ctx.combo.load(Ordering::SeqCst) >= ctx.stop { return; }
    if depth == ctx.m {
        let mut wmask = Mask::zero();
        for &a in idxs.iter() { wmask.set(ctx.pool[a].1); }
        let mut ok = true;
        for &a in idxs.iter() {
            let v = ctx.pool[a].1;
            let mut selfbit = Mask::zero(); selfbit.set(v);
            if !(ctx.adj[v] & wmask.andnot(&selfbit)).is_zero() { ok = false; break; }
        }
        if ok {
            let mut conf = Mask::zero();
            for &a in idxs.iter() { conf = conf | (ctx.adj[ctx.pool[a].1] & ctx.s); }
            let cand = ctx.s.andnot(&conf) | wmask;
            let mut t = false;
            let sz = refill_frontier(ctx.adj, &ctx.full, &cand, Instant::now() + Duration::from_secs_f64(ctx.dpr), &mut t, nthreads);
            if t { ctx.timed.fetch_add(1, Ordering::SeqCst); } else { ctx.solved.fetch_add(1, Ordering::SeqCst); }
            if let Some(w) = ctx.refill_dump {
                use std::io::Write;
                let mut guard = w.lock().unwrap();
                let _ = writeln!(guard, "{}", sz);
            }
            if sz > ctx.nb {
                let ws: Vec<String> = idxs.iter().map(|&a| String::from_utf8(ctx.words[ctx.pool[a].1].clone()).unwrap()).collect();
                let line = format!("{{\"words\":{:?},\"conf\":{},\"size\":{}}}", ws, conf.popcount(), sz);
                println!("*** BEAT {:?} -> {}", ws, sz);
                let mut b = ctx.beats.lock().unwrap();
                b.push(line);
                let _ = fs::write("/tmp/grind/rust_beats.json", format!("[{}]\n", b.join(",")));
            }
        }
        let nc = ctx.combo.fetch_add(1, Ordering::SeqCst) + 1;
        if nc % 20000 == 0 {
            println!("chain m={} {}/{} solved={} tmo={} beats={} ({:.0}s)", ctx.m, nc, u64::MAX, ctx.solved.load(Ordering::SeqCst), ctx.timed.load(Ordering::SeqCst), ctx.beats.lock().unwrap().len(), ctx.t_start.elapsed().as_secs_f64());
            use std::io::Write;
            let _ = std::io::stdout().flush();
        }
        return;
    }
    let mut v = startv;
    while v < ctx.pool.len() {
        if Instant::now() > ctx.dl { return; }
        idxs.push(v);
        rec(ctx, idxs, v + 1, depth + 1, nthreads);
        idxs.pop();
        v += 1;
    }
}
fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 2 || args[1] != "chain" {
        eprintln!("usage: d2g chain --code FILE --m M --max-deg D --budget SEC --dpr SEC --threads N --max-combos N");
        std::process::exit(1);
    }
    let mut code_path = String::new();
    let mut m: usize = 3;
    let mut max_deg: i64 = 2;
    let mut budget: f64 = 2400.0;
    let mut dpr: f64 = 2.0;
    let mut threads: usize = 4;
    let mut max_combos: u64 = u64::MAX;
    let mut stop: u64 = u64::MAX;
    let mut dump_adj: Option<String> = None;
    let mut refill_dump: Option<String> = None;
    let mut pair: Option<(String, String)> = None;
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
            "--stop-combos" => { stop = args[i + 1].parse().unwrap(); i += 2; }
            "--dump-adj" => { dump_adj = Some(args[i + 1].clone()); i += 2; }
            "--pair" => { pair = Some((args[i + 1].clone(), args[i + 2].clone())); i += 3; }
            "--refill-dump" => { refill_dump = Some(args[i + 1].clone()); i += 2; }
            _ => { i += 1; }
        }
    }
    let t0 = Instant::now();
    let g = build_graph();
    let n = g.words.len();
    let full = Mask::full(n);
    if let Some(p) = &dump_adj {
        let mut buf = Vec::with_capacity(g.adj.len() * W);
        for m in &g.adj { buf.extend_from_slice(&m.0); }
        let bytes: Vec<u8> = buf.iter().flat_map(|x| x.to_le_bytes()).collect();
        fs::write(p, &bytes).expect("dump adj");
        println!("adj dumped: {} masks x {} words", g.adj.len(), W);
        return;
    }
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
    if let Some((wa, wb)) = pair {
        let va = g.words.iter().position(|w| String::from_utf8(w.clone()).unwrap() == wa).expect("word a");
        let vb = g.words.iter().position(|w| String::from_utf8(w.clone()).unwrap() == wb).expect("word b");
        let mut conf = Mask::zero();
        conf = conf | (g.adj[va] & s) | (g.adj[vb] & s);
        let cand = s.andnot(&conf) | {
            let mut m = Mask::zero(); m.set(va); m.set(vb); m
        };
        let full = Mask::full(n);
        let mut t = false;
        let sz = refill_frontier(&g.adj, &full, &cand, Instant::now() + Duration::from_secs_f64(60.0), &mut t, 1);
        println!("pair {} {} conf={} cand_pop={} refill={}", wa, wb, conf.popcount(), cand.popcount(), sz);
        return;
    }

    let mut pool: Vec<(i64, usize)> = Vec::new();
    for v in 0..n {
        if s.has(v) { continue; }
        let d = (g.adj[v] & s).popcount() as i64;
        if d <= max_deg { pool.push((d, v)); }
    }
    pool.sort();
    println!("pool (deg<={})={} words", max_deg, pool.len());
    if m > pool.len() { println!("combos=0"); return; }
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

    let solved_c = AtomicU64::new(0);
    let timed_c = AtomicU64::new(0);
    let combo_c = AtomicU64::new(0);
    let beats: Mutex<Vec<String>> = Mutex::new(Vec::new());
    let refill_w = refill_dump.map(|p| Mutex::new(std::io::BufWriter::new(fs::File::create(p).expect("refill dump file"))));
    let next_first = AtomicUsize::new(0);
    let t_start = Instant::now();
    let dl = t_start + Duration::from_secs_f64(budget);

    {
        let ctx = SCtx { adj: &g.adj, pool: &pool, words: &g.words, s, full, nb, m, dpr, max_combos, stop, refill_dump: refill_w.as_ref(), solved: &solved_c, timed: &timed_c, combo: &combo_c, beats: &beats, dl, t_start };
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
                        rec(&ctx, &mut idxs, f + 1, 1, threads);
                    }
                });
            }
        });
    }
    println!("chain DONE solved={} tmo={} beats={} ({:.0}s)", solved_c.load(Ordering::SeqCst), timed_c.load(Ordering::SeqCst), beats.lock().unwrap().len(), t0.elapsed().as_secs_f64());
}
