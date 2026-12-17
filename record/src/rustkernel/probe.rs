// probe.rs — engine-side truth for ONE combo, self-contained
use std::fs;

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

type Bs = Vec<u64>;
fn bs_new(n: usize) -> Bs { vec![0u64; (n + 63) / 64] }
fn bs_set(b: &mut Bs, i: usize) { b[i / 64] |= 1u64 << (i % 64); }
fn bs_get(b: &Bs, i: usize) -> bool { (b[i / 64] >> (i % 64)) & 1 == 1 }
fn bs_or(b: &mut Bs, o: &Bs) { for k in 0..b.len() { b[k] |= o[k]; } }
fn bs_pop(b: &Bs) -> usize { b.iter().map(|x| x.count_ones() as usize).sum() }

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let code_path = &args[1];
    let wa = args[2].clone();
    let wb = args[3].clone();
    let words = gen_space();
    let n = words.len();
    let idx = |w: &str| words.iter().position(|x| x == w.as_bytes()).expect("word in space");

    let code = fs::read_to_string(code_path).expect("code file");
    let mut s = bs_new(n);
    let mut i = 0;
    let b = code.as_bytes();
    while i < b.len() {
        if b[i] == b'"' {
            let st = i + 1; let mut j = st;
            while j < b.len() && b[j] != b'"' { j += 1; }
            let w = &code[st..j];
            bs_set(&mut s, idx(w));
            i = j + 1;
        } else { i += 1; }
    }
    let nb = bs_pop(&s);
    println!("|s| = {}", nb);

    let va = idx(&wa);
    let vb = idx(&wb);
    println!("pair: {} (idx {}), {} (idx {})", wa, va, wb, vb);

    let adj = |v: usize| -> Bs {
        let mut r = bs_new(n);
        for u in 0..n {
            if u == v { continue; }
            let (lv, lu) = (words[v].len(), words[u].len());
            if (lv as i64 - lu as i64).abs() >= 3 { continue; }
            if lv + lu - 2 * lcs(&words[v], &words[u]) < 3 { bs_set(&mut r, u); }
        }
        r
    };
    let ra = adj(va);
    let rb = adj(vb);
    let mut conf = bs_new(n);
    bs_or(&mut conf, &ra); bs_or(&mut conf, &rb);
    for k in 0..conf.len() { conf[k] &= s[k]; }
    let cp = bs_pop(&conf);
    println!("conf count = {}", cp);

    let mut cand = bs_new(n);
    for k in 0..cand.len() { cand[k] = s[k] & !conf[k]; }
    bs_set(&mut cand, va); bs_set(&mut cand, vb);
    let cp2 = bs_pop(&cand);
    println!("|cand| = {} (expect {} - {} + 2 = {})", cp2, nb, cp, nb - cp + 2);
    println!("cand valid (mutually non-adjacent): {}", !bs_get(&ra, vb));

    // exact max extension of cand
    let mut forb = bs_new(n);
    for k in 0..forb.len() { forb[k] = cand[k]; }
    for v in 0..n {
        if bs_get(&cand, v) {
            let rv = adj(v);
            bs_or(&mut forb, &rv);
        }
    }
    let mut avail = bs_new(n);
    for k in 0..avail.len() { avail[k] = !forb[k]; }
    for k in 0..avail.len() { avail[k] &= !cand[k]; }
    // trim to n bits
    if n % 64 != 0 {
        let mask = (1u64 << (n % 64)) - 1;
        let last = avail.len() - 1;
        avail[last] &= mask;
    }
    let ap = bs_pop(&avail);
    println!("|avail| = {}", ap);

    // exact DFS max independent set extension
    fn dfs(av: &Bs, adjm: &[Bs], best: &mut usize, cnt: usize, n: usize) {
        if cnt > *best { *best = cnt; }
        // pick lowest set bit
        let mut v = None;
        for k in 0..av.len() {
            if av[k] != 0 { v = Some(k * 64 + av[k].trailing_zeros() as usize); break; }
        }
        let v = match v { None => return, Some(x) => x };
        if cnt + ap_size(av, n) <= *best { return; }
        // include v
        let mut a2 = av.clone();
        a2[v / 64] &= !(1u64 << (v % 64));
        for k in 0..a2.len() { a2[k] &= !adjm[v][k]; }
        dfs(&a2, adjm, best, cnt + 1, n);
        // exclude v
        let mut a3 = av.clone();
        a3[v / 64] &= !(1u64 << (v % 64));
        dfs(&a3, adjm, best, cnt, n);
    }
    fn ap_size(av: &Bs, n: usize) -> usize {
        let mut c = 0;
        for k in 0..av.len() { c += av[k].count_ones() as usize; }
        let _ = n; c
    }

    let adjm: Vec<Bs> = (0..n).map(adj).collect();
    let mut best = 0;
    let t0 = std::time::Instant::now();
    dfs(&avail, &adjm, &mut best, 0, n);
    println!("exact max addition = {} ({:.1?})", best, t0.elapsed());
    println!("TRUE best size = |cand| + maxadd = {}", cp2 + best);
}
