# Research scan — A3(8,3,5), 2026-12-18 (post-ladder)

## 1. Östergård–Svanström 2002 (EJC 9(1)#R41) — full PDF re-fetched
- Constructive LBs (Table 3): A3(7,3,4) >= 60, A3(7,3,5) >= 72, A3(8,3,5) >= 161 (C7, 23 orbit reps — matches our reconstruction).
- Shortening equation (2): (n,d,w;M) code has (n-1,d,w;>=M(n-w)/n) and (n-1,d,w-1;>=wM/((q-1)n)) subcodes.
- Their proof style: classify subcodes up to equivalence (nauty), then clique-fill the extension.

## 2. Shortening arithmetic vs 176 exact (NEW, checked by hand)
- Zero-shortening: M <= floor(8/3 * A3(7,3,5)). To force M<=176 needs A3(7,3,5)<=66 — IMPOSSIBLE, published LB is 72. This route can NEVER prove 176.
- Symbol-shortening: M <= floor(16/5 * A3(7,3,4)). Needs A3(7,3,4)<=55 — impossible (LB 60).
- Corollary: published shortening gives UB(8,3,5) >= 192, so the window 177..192 is mathematically open. 177 would NOT contradict any published bound.
- BUT the full Bouyukliev extension proof can still work: every (8,3,5;177) code has a coordinate with >= ceil(3*177/8) = 67 zeros (WLOG position 8). So: classify ALL (7,3,5) subcodes of size 67..72 up to equivalence, then for each, exact-MIS the extension words (weight-5 length-8 words at distance >= 3 from subcode); if |C0| + MIS < 177 for every C0, then A3(8,3,5) <= 176 = EXACT (LB = Craftly's 176 witness).

## 3. Bouyukliev, "Maximal Cliques in Graphs and Some New Upper Bounds for Constant-Weight Codes" (moi.math.bas.bg, I. Bouyukliev)
- Proved A(15,6,8) <= 74 by full classification: unique (11,6,8;2) -> ... -> 84,600 inequivalent (14,6,8;35) codes, 120h on Win98.
- Template = exactly the extension proof above. Feasible scale for us: (7,3,5) subcode space = 672 words (C(7,5)*2^5).

## 4. owhs/code-table-improvements METHOD file (read in full)
- orbit+clique method is standard: Kramer–Mesner 1976; Kohnert 2007; Laaksonen–Östergård 2017 (binary), 2019 (ternary/quaternary/quinary); Cliquer (Niskanen–Östergård 2002) for exact max-weight clique.
- GEM: "Repacking published records" = large-neighbourhood search where the hole is refilled OPTIMALLY. "The gain came from refilling larger holes than the original searches did." (A3(15,5) 7812 -> 7929, A5(9,5) 857 -> 893.)
- => For our 176: implement a8lns — remove ALL words in a random region (e.g. one support's 64-word block, or ball of radius 2 around a codeword), refill the hole with EXACT MIS (region is small), keep if not smaller. Upgrade path for the nova engine.
- Their results.html covers unrestricted ternary A3(n,d) and mixed codes; they do NOT attack constant-weight A3(n,d,w). A3(8,3,5) untouched by them.

## 5. Literature status
- No post-2002 published work on A3(8,3,5) found (checked: arXiv 2003.00483, 2011.04932 = l1-metric/d=2w-2, weight-4/6 works; codetables.de = linear codes; aeb.win.tue.nl = binary A(n,d,w) + unrestricted ternary).
- Best published window: LB 161 (2002) ... our verified 174 ... Craftly 176 ... published UB ~192-224.

## Plan queue
1. a8lns (optimal hole refill) on 176 seed — the owhs gem.
2. SA workers continue (nova5/7/8).
3. If 177 found: 2-method verify, commit witness.
4. Long-shot theorem track: (7,3,5;67..72) classification + extension MIS -> A3(8,3,5)=176 exact proof (Bouyukliev method).
