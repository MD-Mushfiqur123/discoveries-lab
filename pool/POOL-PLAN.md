# ONE POOL — পুরো আর্মি এক প্রবলেমে

নিয়ম: সব অ্যাকাউন্ট একসাথে **শুধু একটা** প্রবলেম আক্রমণ করবে।
টার্গেট `pool/TARGET.txt`-এ লেখা — এক লাইন, ফরম্যাট:

```
<engine> <param1> <param2> <param3>
a3 → n d w target        (যেমন: a3 9 4 8 59)
d2 → size d maxlen       (যেমন: d2 17 7 12)
d3 → n d target          (যেমন: d3 9 8 22)
```

## MAbidH+1 front (21 Dec 2026)

MAbidH/insdel-codes (third party) published 15 explicit codes, 13 larger than
Craftly's 16-Dec-2026 values. All 15 verified VALID by our independent
LCS-DP verifier (two-method: their check.py + ours). Codes stored in
`grind/seeds/mabidh/` — use them as seeds, hunt +1 (new best published record).

## Round queue (সহজ → কঠিন)

| Round | প্রবলেম | MAbidH | Craftly | টার্গেট | seed |
|---|---|---|---|---|---|
| 1 | D3(9,8) | 21 | 20 | **22** | `grind/seeds/mabidh/D3-9-8-21.json` |
| 2 | D3(9,7) | 23 | 22 | **24** | `D3-9-7-23.json` |
| 3 | D3(8,6) | 42 | 40 | **43** | `D3-8-6-42.json` |
| 4 | D3(8,5) | 50 | 49 | **51** | `D3-8-5-50.json` |
| 5 | D3(7,4) | 140 | 136 | **141** | `D3-7-4-140.json` |
| 6 | D3(7,3) | 180 | 175 | **181** | `D3-7-3-180.json` |
| 7 | D3(9,6) | 84 | 82 | **85** | `D3-9-6-84.json` |
| 8 | D3(9,5) | 103 | 100 | **104** | `D3-9-5-103.json` |
| 9 | D3(8,4) | 350 | 334 | **351** | `D3-8-4-350.json` |
| 10 | D3(8,3) | 444 | 431 | **445** | `D3-8-3-444.json` |
| 11 | D2(12,6) | 42 | — | **43** | `D2-12-6-42.json` (d2-hunt) |
| 12 | D2(11,6) | 26 | — | **27** | `D2-11-6-26.json` (d2-hunt) |
| 13 | D2(12,5) | 54 | 52 | **55** | `D2-12-5-54.json` (d2-hunt) |
| 14 | D2(11,5) | 35 | 34 | **36** | `D2-11-5-35.json` (d2-hunt) |
| 15 | D2(11,3) | 262 | 261 | **263** | `D2-11-3-262.json` (d2-hunt) |
| 16 | D2(12,7) | — | 16 (NOEXT) | **17** | পুরনো wall, cost=1 |
| 17 | A3(9,4,8) | — | 58 (TIE) | **59** | পুরনো wall, cost=1 |

Switch rule: 48 ঘণ্টা কোনো FEASIBLE না এলে পরের round; FEASIBLE+2-method verify
হলে witness findings branch-এ, তারপর পরের round। d2 rounds-এ d2-hunt চালাতে হবে
(pool ফাঁকা input দিলেই), d3 rounds-এ d3-hunt (seed input-এ উপরের seed path দিলে
MAbidH কোড থেকে শুরু, ফাঁকা রাখলে random start)।
