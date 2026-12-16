# GPU/CLOUD KIT — d2g কোথাও চালানোর এক-ব্যাগ সমাধান

সত্য-অবস্থা: d2g এখন **CPU-threads** ইঞ্জিন (GPU-shaped ডিজাইন, কিন্তু এখনো CUDA
পোর্ট হয়নি)। এই কিট দিয়ে আজই Colab/Kaggle-এর **CPU**-তে চালানো যায় (২-৪ কোর);
CUDA পোর্ট হলে একই কিট থেকেই GPU চলবে। কোনো ভুয়া দাবি নেই।

## Colab-এ চালানো (৩ সেল)

সেল ১ (ক্লোন + বিল্ড, ~3 মিনিট):
```bash
!git clone https://github.com/MD-Mushfiqur123/discoveries-lab.git
%cd discoveries-lab/grind/rustkernel
!cargo build --release 2>&1 | tail -1
```

সেল ২ (differential gate):
```python
!cp ../../beats/D2-12-3-482.json /tmp/bench_code.json
!./target/release/d2g chain --code /tmp/bench_code.json --m 2 --max-deg 2 --budget 600 --dpr 2 --threads 2 --max-combos 40000 | tail -1
```
গুরুত্বপূর্ণ: সংখ্যাটা কোড ফাইলের ওপর নির্ভর করে (রিপোর beats ফাইলে 13560, পুরনো sandbox bench-এ 16808)। আসল শর্ত = CPU ও GPU উভয় রানে **হুবহু একই** সংখ্যা ও হুবহু একই sorted লাইন।

সেল ৩ (আসল খোঁজা — দীর্ঘ ধাপ):
```bash
!./target/release/d2g chain --code /tmp/bench_code.json --m 3 --max-deg 2 --budget 10800 --dpr 2 --threads 2 --max-combos 5000000000 | tee /tmp/gpu_run.log | tail -2
```
`*** BEAT` দেখা দিলেই নতুন রেকর্ড — সঙ্গে সঙ্গে 2-method verify করতে হবে (নিচে)।

## Kaggle-এ চালানো

Notebook → Settings → Accelerator: None (CPU) বা GPU (CUDA পোর্টের পরে)।
সেশন 12h — তাই `--budget 40000` দিয়ে চালান, শেষে লগ ডাউনলোড করে এখানে জমা দিন।

## Beat পেলে কী করবেন (বাধ্যতামূলক নিয়ম)

1. লগের `*** BEAT ...` লাইনের words + বর্তমান 482 কোড মিলিয়ে candidate বানান
2. এই রেপোতে: `python3 -m grind.lab.verify <candidate.json> 12 3`
3. `VALID` না হলে কোনো দাবি নয় — কখনোই না

## পথচিত্র

| ধাপ | অবস্থা |
|---|---|
| d2g (GPU-shaped, level-synchronous) | ✅ লেখা, differential-প্রমাণিত |
| frontier dedup (lossless) | ✅ করা |
| এই কিট (cloud CPU) | ✅ এই ফাইল |
| CUDA/wgpu পোর্ট | 🔶 v0.1 লেখা (`grind/gpucuda/d2g_cuda.cu`) — নিচের গেট পাস না করা পর্যন্ত engineering-in-progress |

## CUDA পোর্ট v0.1 (d2g_cuda) — Colab GPU সেল

**সততার নিয়ম:** এই ফাইল কখনো কম্পাইল/চালানো হয়নি (sandbox-এ nvcc নেই)।
প্রথম চালানোতে কম্পাইল এরর বা গেট ব্যর্থতা **স্বাভাবিক** — লগ পুরোটা রাখো,
সংশোধন করব। গেট পাস না হওয়া পর্যন্ত কোনো ফলাফলের দাবি নেই।

সেল C1 (ক্লোন + কম্পাইল, T4 GPU runtime):
```bash
!git clone https://github.com/MD-Mushfiqur123/discoveries-lab.git
%cd discoveries-lab
!nvcc -O2 -o /tmp/d2g_cuda grind/gpucuda/d2g_cuda.cu 2>&1 | tail -20
```
কম্পাইল এরর হলে এরর লাইনগুলোই প্রথম কাজের তালিকা।

সেল C2 (adj baseline ডাউম্প + রেফারেন্স):
```python
%cd /content/discoveries-lab
!cp grind/beats/D2-12-3-482.json /tmp/bench_code.json
!cp /tmp/bench_code.json /tmp/code.json
# CPU রেফারেন্স (Rust d2g, ছোট স্টেজ):
%cd grind/rustkernel
!cargo build --release 2>&1 | tail -1
!./target/release/d2g chain --code /tmp/bench_code.json --m 2 --max-deg 2 --budget 600 --dpr 2 --threads 1 --max-combos 40000 --dump-adj /tmp/adj.bin --refill-dump /tmp/cpu.txt | tail -1
# প্রত্যাশা: chain DONE solved=13560 tmo=0 (রিপোর beats ফাইলের জন্য), /tmp/cpu.txt-এও সেই সংখ্যক লাইন
```

সেল C3 (GPU differential gate — হুবহু একই কম্বো সেট):
```bash
%cd /content/discoveries-lab
!/tmp/d2g_cuda --code /tmp/bench_code.json --adj /tmp/adj.bin --m 2 --max-deg 2 --max-combos 40000 --refill-dump /tmp/gpu.txt
!sort /tmp/cpu.txt > /tmp/cpu_s.txt && sort /tmp/gpu.txt > /tmp/gpu_s.txt
!wc -l /tmp/cpu.txt /tmp/gpu.txt && diff /tmp/cpu_s.txt /tmp/gpu_s.txt && echo "GATE PASS ✅" || echo "GATE FAIL ❌ — কোনো দাবি নয়, লগ জমা দাও"
```
**PASS শর্ত:** দুটো ফাইলেই সমান সংখ্যক লাইন (রিপোর beats ফাইলে ~13560), `diff` খালি (sorted), `oom=0`।
PASS-এর পরেই সেল ৩-এর মতো আসল খোঁচা GPU-তে চালানো শুরু হবে (v0.2 batching)।
