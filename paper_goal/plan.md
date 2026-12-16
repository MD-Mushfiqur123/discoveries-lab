# PLAN.md — সব Discovery-র মাস্টার লগ (আমার জায়গা)

আপডেট: 2026-12-16 | সত্যি-সূত্র: grind/FINDINGS.md (বিস্তারিত), এখানে সারসংক্ষেপ

## 🏆 মূল ফলাফল

| জিনিস | মান | প্রমাণ |
|---|---|---|
| আমাদের সেরা কোড | **D2(12,3) ≥ 482** (আগে 481) | grind/beats/D2-12-3-482.json + 2-method ভেরিফায়ার VALID |
| প্রকাশিত সেরা (Craftly সহ) | 480 | ইন্টারনেট স্ক্যান |
| পুরনো একাডেমিক lower bound (2008) | 360 | Baker-Flack-Houghten |
| ছাদ (upper bound) | **839** (F23: K-K per-slice, ছিল 1023) |

## 🔍 Exhaustive Negative Results (সব exact, সব zero beat — মানে "ওই জায়গায় আর নেই")

| # | আক্রমণ | স্ক্যান | ফল |
|---|---|---|---|
| F12 | single-insertion | 7,709 | 0 |
| F13 | double-insertion | 724k+ | 0 |
| F14 | 2-removal | 115,921 | 0 |
| F15 | 3-removal | 34,220 | 0 |
| F16 | 4-removal | 91,390 | 0 |
| F18 | chain3 (triples) | 848,046 | 0 |
| F19 | 4/5-word small-pool | সব | 0 |
| F20 | chain4 tier3 (Rust) | 35,208,615 | 0 (28,942,543 exact) |

## ⚙️ ইঞ্জিনিয়ারিং Discovery

| # | জিনিস | প্রমাণ |
|---|---|---|
| F20 | Rust d2kernel (recursive BnB) ~93-112k combo/s | Python-এর সাথে differential মিল |
| F21 | d2f (iterative) + d2g (GPU-shaped frontier) | 967,932 refill-এ তিন ইঞ্জিন হুবহু এক |
| — | d2g frontier-dedup (lossless) | 150k-combo হেড-টু-হেড: প্রতিটা চেকপয়েন্টে হুবহু মিল, দ্রুততর |
| — | ইঞ্জিন ফার্ম: 9 প্রসেস, 6h self-healing supervisor | চলছে |

## 📐 গণিত (Bounds) Discovery

| # | জিনিস | ফল |
|---|---|---|
| F22 | Yasunaga Thm1+Thm2 হুবহু ইমপ্ল (arXiv 2107.01785) | দেখা হলো (দ্রষ্টব্য: d=5 ধরেছিলাম) |
| F22b | **সংশোধন:** আমাদের কোড min distance 3, d=3-তে Yasunaga অকেজো (L=12 → 1521 > 1023) | ছাদ 1023 অপরিবর্তিত; 501+ খোলা |
| — | Miss হওয়া সাহিত্য sweep | Kulkarni–Kiyavash 1211.3128 (ছাদ নামানোর প্রধান প্রার্থী), ISIT 2024 Singleton-type, arXiv 2605.25090 |

## 🧾 সততার নজির (ভুলগুলোও রেকর্ডে)

- F7b, F8, F11, F15: প্রাথমিক পর্বের সংশোধনগুলো — লুকাইনি, FINDINGS-এ আছে
- F22 → F22b: ভুল premise নিজেই ধরে সংশোধন
- verifier-এর সত্য: আমাদের কোড min ins/del distance **3** (2-deletion নয়)

## ▶️ এখন চলছে

- loop500 m=5: 670M+ স্ক্যান, 0 beats — পরে m=4 deg≤3, m=6
- verdict_watcher: beat পেলে auto 2-method verify + stage verdict auto-push
- D-পথ: K-K bound হিসাব → ছাদ 1023 নামানোর চেষ্টা

## 🎯 টার্গেট ল্যাডার

```
482 ──> 501 (এখনকার লড়াই) ──> 500+ যুগ ──> ছাদ নামানো (গণিত) ──> Paper 1-5
```
