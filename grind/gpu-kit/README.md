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

সেল ২ (differential gate — হুবহু 16,808 আসতে হবে):
```python
!cp ../../beats/D2-12-3-482.json /tmp/bench_code.json
!./target/release/d2g chain --code /tmp/bench_code.json --m 2 --max-deg 2 --budget 600 --dpr 2 --threads 2 --max-combos 40000 | tail -1
```
আউটপুট `chain DONE solved=16808 tmo=0 beats=0` হলে ইঞ্জিন নির্ভরযোগ্য ✅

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
| CUDA/wgpu পোর্ট | ⬜ বাকি — d2g-র frontier লুপ সরাসরি parallel, পোর্ট সহজ |
