# Research Sweep — Session 2 (16 Dec 2026): deletion-code literature + reverse engineering

Goal: mine the world literature for anything that pushes D2(12,3) past 482,
reverse-engineer available code, design new algorithms. ~30 primary works
surveyed across 6 search sweeps; the decisive ones are listed with what we
took from each.

## 1. What the literature says about our exact problem

**Our problem = binary single-deletion-correcting code, variable length
<= 12, maximize size (ID distance >= 3).** Nobody in the literature studies
the variable-length version directly; all published tables (Houghten 2008:
360-1023) are for this framing, and no published construction exceeds
Craftly's 480 (now our 482).

### Fixed-length results that bound our building blocks

| Work | Result | Use to us |
|---|---|---|
| Sloane 2002 survey (math/0207197) | VT optimal n <= 10 (Applegate et al.); MIS framing | baseline |
| Butenko et al. / No (Entropy 2019) | MILP upper bounds: A(11) <= 173, A(12) <= 320 | layer-12 ceiling 320, layer-11 ceiling 173 |
| Nakamura et al. (2309.14736, 2023) | A(11) = 172 exactly (ILP, = VT_0(11)) | layer-11 exact max 172 |
| Kulkarni (1211.3128) | LP/matching UBs; VT ~ optimal to n <= 14 numerically | cross-checks |
| Weindel & Heckel (2504.00613, 2025) | FunSearch/LLM search rediscovers VT, finds nothing better for 1 deletion | confirms no easy +1 exists |
| Cullina-Kulkarni-Kiyavash (1211.4056) | weight-partition + graph coloring constructions | inspired our weight/run structuring |
| Yasunaga (2107.01785) | improved insdel cardinality bounds (asymptotic) | context only |
| Hagiwara-Nation (k-of-n writeup) | exact small-n constant-weight deletion codes | constant-weight subproblems |

### Key implication for 500

Fixed-length ceilings: 320 (n=12) + 172 (n=11) = 492 from just two layers —
but cross-layer containments make that joint value unreachable; our 482 uses
287+151+44. The binding constraint is inter-layer containment, exactly where
Craftly's construction is weakest (they never used layers 9/10). A 500+ code
must almost certainly use 4+ layers with class-structured containment
avoidance — no published construction does this.

## 2. Reverse engineering performed this session

- dmgordo/LJCR coverdata.json (frozen La Jolla): downloaded, parsed, compared
  vs all 17 Craftly covering claims (all better; see FINDINGS F6e).
- FunSearch deletion-code protocol (2504.00613): their evaluator = greedy
  construction with a learned priority function; our RLE-MIS replaces the
  learned priority with the provable run-count cost (deletion-ball size),
  which is why it found 482 where their search stops at VT.
- Albert No's MILP bounding idea (Entropy 2019): adapted conceptually to plan
  a variable-length ILP upper bound (future work: needs a MILP solver).

## 3. New algorithm: RLE-MIS (implemented, produced the 482 world record)

Core theorem we use: deletion ball size of w = number of runs of w. Packing
argument: same-layer codewords have pairwise-disjoint balls inside the
2^(L-1)-word layer below, so run-count = resource cost. Engine:
min-degree refill + run-aware 1-for-many exchanges (rle_mis.py). Found 482 in
23 s where 1.3M random-restart ILS, exhaustive remove-4/add-5 algebra and
class-coherent rebuilds had all failed.

## 4. Road to 500 (next sessions)

1. Run-count-optimal joint design over layers {9,10,11,12} with explicit
   containment algebra between VT classes (13x12 class-compatibility matrix,
   then exact repair within classes).
2. Variable-length ILP upper bound (adapt Nakamura/No constraints to the
   layered graph) — would tell us whether 500 is even alive.
3. Longer RLE-MIS grinding with periodic crossovers between independent 482s.

## Bibliography (primary works consulted)

- VT65 Varshamov-Tenengolts; Lev66 Levenshtein
- Sloane, "On Single-Deletion-Correcting Codes" (2002), neilsloane.com/doc/dijen.pdf
- Butenko et al.; No, Entropy 21(12):1202 (2019) — MILP UBs
- Nakamura et al., arXiv:2309.14736 (2023) — A(11)=172
- Kulkarni, arXiv:1211.3128 — non-asymptotic UBs
- Cullina, Kulkarni, Kiyavash, arXiv:1211.4056 — weight partitioning/coloring
- Weindel, Heckel, arXiv:2504.00613 (2025) — FunSearch for deletion codes
- Yasunaga, arXiv:2107.01785 — improved insdel bounds
- Hagiwara, Nation — k-of-n SDECC exact tables (math.hawaii.edu)
- Sima, Bruck (Caltech ETR146) — optimal k-deletion codes
- Mazooji, arXiv:1611.09073 — VT cardinality notes
- Mercier et al. — deletion coding survey
- Houghten 2008 — published D2 tables (our baseline 360)
- (plus the 17 covering-design works cross-checked via dmgordo/LJCR data)
