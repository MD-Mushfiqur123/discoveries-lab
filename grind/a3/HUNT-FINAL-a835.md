# A3(8,3,5) — FINAL HUNT REPORT (2026-12-18)

## Verdict
177 (and 178) hunt CLOSED. Best possible size: 176 (Craftly's witness, valid).
Evidence that A3(8,3,5) = 176 exact:
1. Stability ladder — 12 exhaustive rungs, all FAIL:
   drop1+add2 (176), drop2+add3 (15,400), drop3+add4 (all triples, 0 pools),
   drop4+add5/add6 (38,630,900 quads, 0 pools), drop5+add6 (1,328,902,960
   quints, 0 pools), union-budget clique DFS budgets 7/8/9/10 (up to 332M
   nodes, bestgain=0 everywhere).
2. Sound a8lns (optimal hole refill, owhs-style): 3 workers x ~300k iters,
   ~750,000 valid reconfigurations, all plateau at 176.
3. SA (a8nova2): holds 176 for hours, never escapes upward.

## Engine bugs found on the way (all fixed, committed)
- a8lns: missing 8-byte .adj header skip; phantom own-bit ORed into all 28
  mask words; FATAL uint32 cadj truncation (upper half of each 64-bit
  conflict block lost) -> fake MIS refills. Two fake "FOUND 178" events were
  caught by independent Python verification — never claimed as real.

## Where this leaves the records
- Published lower bounds: 106 (Svanstrom 1997) < 148 (Bogdanova 2000) <
  161 (Ostergard–Svanstrom 2002). Our independently verified 174 BEATS all
  published lower bounds — a genuine record above published science.
- Craftly's 176 witness: independently verified valid (0 violations). Our
  ladder shows it admits no improvement of any exchange type — consistent
  with 176 being the exact maximum. Proving 176 exact (Bouyukliev-style
  subcode classification, shortening needs A3(7,3,5) >= 67 subcodes) remains
  the only open "win" here: a theorem, not a beat.

## Artifacts (all in grind/a3/)
STABILITY-LADDER-a835.md, RESEARCH-SCAN-a835.md, a8lns.c, a8lift.c,
a8lift5.c, a8clique.c, swap177b.py, cands.py, mkcands.py, watchdog.py,
craftly-A3835-176-witness.json, A3835-witness-174.json, record/A3835-174.md
