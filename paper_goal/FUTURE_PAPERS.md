# PAPER GOAL — ভবিষ্যতের রিসার্চ পেপার প্ল্যান

তৈরি: 2026-12-16 | মালিক: Md Mushfiqur Rahim | ক্যাম্পেইন: D2(12,3), verified 482

## সোনার নিয়ম (সব পেপারের আগে)

1. যতক্ষণ না প্রতিটা দাবির witness + 2-method verification রেডি, লেখা শুরু নয়।
2. প্রতিটা পেপারের সাথে যাবে: কোড + witness + চালানোর নির্দেশ — যে কেউ যাচাই করতে পারবে।
3. ভুল ধরা পড়লে FINDINGS.md-র মতো খোলাখুলি সংশোধন (F22b মডেল)।
4. টার্গেট: প্রথমে arXiv preprint / GitHub release (তারিখ-স্ট্যাম্প), পরে জার্নাল/কনফারেন্স।

---

## Paper 1 — এখনই লেখার যোগ্য (উপাদান প্রায় শেষ)

**Title:** "A Verified Best-Known Variable-Length Binary Insertion-Deletion Correcting Code: D2(12,3) ≥ 482"

- **মূল দাবি:** ভেরিফায়েড 482-শব্দের কোড (প্রকাশিত best 480-কে হারায়, পুরনো lower bound 360)।
- **যা হাতে আছে:** witness JSON, 2-method ভেরিফায়ার (115,921 জোড়া + 20k র‍্যান্ডম),
  negative results F12-F21 (insertion/removal/chain exhaustion, সব exact, সব zero beat)।
- **বাকি:** পরিচ্ছেদ আকারে লেখা, exhaustion-গুলোর completeness আরেকবার cross-check, GitHub release + DOI।
- **রিস্ক:** কম — সবই মেশিন-ভেরিফায়েড।
- **ইস্যু হলে:** 483+ পেলে সংখ্যা আপডেট হবে।

## Paper 2 — D-পথ (গণিত, সবচেয়ে মূল্যবান)

**Title:** "Improved Upper Bounds for Variable-Length Insertion-Deletion Codes at Small Block Lengths"

- **মূল দাবি (সম্ভাব্য):** 1023 ছাদ নামিয়ে আনা (Kulkarni–Kiyavash 1211.3128-র bound
  আমাদের variable-length ঘরে হিসাব + ISIT 2024 Singleton-type + Johnson-type 2605.25090)।
- **যা হাতে আছে:** Yasunaga হুবহু ইমপ্ল (F22/F22b — d=3-তে অকেজো প্রমাণিত)।
- **বাকি:** K-K bound-এর হুবহু ফর্মুলা তোলা + ইমপ্ল + হিসাব; নতুন ছাদ < 1023 হলেই পেপার।
- **রিস্ক:** মাঝারি — নতুন bound নাও নামতে পারে; তখন "small-n তুলনা" হিসেবে ছোট নোট।

## Paper 3 — মেথড/সফটওয়্যার পেপার

**Title:** "Three Independent Engines, One Answer: Certified Search for Deletion-Correcting Codes"

- **মূল দাবি:** Python ↔ Rust-recursive ↔ Rust-frontier ট্রিপল differential আর্কিটেকচার;
  35.2M+ কম্বো exact exhaustion; frontier dedup (lossless) অপটিমাইজেশন।
- **যা হাতে আছে:** সব ইঞ্জিন + ডিফারেনশিয়াল প্রমাণ + 33 টেস্ট।
- **বাকি:** GPU হার্ডওয়্যারে d2g চালিয়ে তুলনা (Colab/Kaggle) — তখন পেপার আরও শক্ত হবে।
- **টার্গেট:** সফটওয়্যার/মেথডস জার্নাল বা DCC short paper।

## Paper 4 — শর্তসাপেক্ষ (জিতলেই)

**Title:** "New Best-Known Codes for the Baker-Flack-Houghten Tables" (483+, একাধিক cell)

- Craftly-র 56 claim-এর বাকিগুলো হারালে একাধিক cell → একটাই কম্বিনেশনাল পেপার।
- শর্ত: প্রতিটা cell-এ witness + ভেরিফায়ার + independent reproduction।

## Paper 5 — লম্বা মেয়াদ

**Title:** "Stochastic Local Search for Insertion-Deletion Codes: ILS/LNS/SA Baselines and Tuning"

- msfq/lens/xover ফার্মের সিস্টেম্যাটিক তুলনা — শুধু তখনই যখন 30+ দিনের ডেটা জমে।

---

## ক্রম (সিদ্ধান্ত যোগ্য)

| ধাপ | কাজ | কখন |
|---|---|---|
| ১ | Paper 1 ড্রাফট (482 নোট) | loop500-এর ভেরডিক্টের পর |
| ২ | K-K bound হিসাব (Paper 2 গবেষণা) | চলমান লক্ষ্য (D) |
| ৩ | GitHub release + Zenodo DOI (Paper 1-এর প্রায়োরিটি) | Paper 1 ড্রাফটের সাথে |
| ৪ | Houghten-কে ইমেইল (Paper 1-এর প্রাথমিক সংস্করণ সহ) | তোমার সবুজ সংকেতে |
