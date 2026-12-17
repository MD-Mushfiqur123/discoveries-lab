# Colab GPU gate kit — D2(12,3) CUDA engine (v0.1)

Branch: `vibe/cuda-tpool-fix` (F24/F24b + CUDA fixes, head 70e5ce6).
Honesty rule: `d2g_cuda` was never compiled in the sandbox (no nvcc).
First-run compile errors or gate failures are NORMAL — keep the full log,
no result claims until GATE PASS.

## CELL 1 — recovery + build (T4 GPU runtime, ~5 min)

```bash
!rm -rf /content/discoveries-lab
!git clone https://github.com/MD-Mushfiqur123/discoveries-lab.git /content/discoveries-lab
%cd /content/discoveries-lab
!git checkout vibe/cuda-tpool-fix
!nvcc -O2 -o /tmp/d2g_cuda grind/gpucuda/d2g_cuda.cu 2>&1 | tail -20
%cd grind/rustkernel
!cargo build --release 2>&1 | tail -1
```

Compile error hole `tail -20` er full output rakho — seg fault / error line
gulo thik korar first task list.

## CELL 2 — quick gate, deg<=1 (~2 min)

```bash
%cd /content/discoveries-lab
!cp grind/beats/D2-12-3-482.json /tmp/bench_code.json
!./grind/rustkernel/target/release/d2g chain --code /tmp/bench_code.json --m 2 --max-deg 1 --budget 600 --dpr 2 --threads 2 --max-combos 40000 --dump-adj /tmp/adj.bin --refill-dump /tmp/cpu.txt | tail -1
!/tmp/d2g_cuda --code /tmp/bench_code.json --adj /tmp/adj.bin --m 2 --max-deg 1 --max-combos 40000 --refill-dump /tmp/gpu.txt
!sort /tmp/cpu.txt > /tmp/cpu_s.txt && sort /tmp/gpu.txt > /tmp/gpu_s.txt
!wc -l /tmp/cpu.txt /tmp/gpu.txt && diff /tmp/cpu_s.txt /tmp/gpu_s.txt && echo "QUICK GATE PASS ✅" || echo "QUICK GATE FAIL ❌ — no claim, keep log"
```

Prediction (from CPU analysis): on deg<=1 the refill dump should show
solved = 51 of 13560 combos. The binding condition is CPU and GPU dumps
being EXACTLY equal (same count, same sorted lines), whatever the count is.

## CELL 3 — heavy gate, deg=2 (background, ~30-60 min)

```bash
%cd /content/discoveries-lab
!nohup bash -c './grind/rustkernel/target/release/d2g chain --code /tmp/bench_code.json --m 2 --max-deg 2 --budget 3600 --dpr 2 --threads 2 --max-combos 40000 --refill-dump /tmp/cpu2.txt > /tmp/cpu2.log 2>&1' > /dev/null 2>&1 &
!nohup bash -c '/tmp/d2g_cuda --code /tmp/bench_code.json --adj /tmp/adj.bin --m 2 --max-deg 2 --max-combos 40000 --refill-dump /tmp/gpu2.txt > /tmp/gpu2.log 2>&1' > /dev/null 2>&1 &
echo "heavy gate running in background"
```

## CELL 4 — poll + final diff (rerun until both files exist)

```bash
!wc -l /tmp/cpu2.txt /tmp/gpu2.txt 2>/dev/null || echo "still running..."
!sort /tmp/cpu2.txt > /tmp/cpu2_s.txt && sort /tmp/gpu2.txt > /tmp/gpu2_s.txt
!diff /tmp/cpu2_s.txt /tmp/gpu2_s.txt && echo "HEAVY GATE PASS ✅ — CUDA engine trusted" || echo "HEAVY GATE FAIL ❌ — keep both logs"
!tail -3 /tmp/gpu2.log
```

## After HEAVY GATE PASS

- GPU hunt v0.2 (batched long run) gets written next — report the pass
  with both logs first.
- Meanwhile the CPU long run (the actual 483 hunt) can start now:

```bash
!nohup bash -c './grind/rustkernel/target/release/d2g chain --code /tmp/bench_code.json --m 3 --max-deg 2 --budget 10800 --dpr 2 --threads 2 --max-combos 5000000000 > /tmp/hunt.log 2>&1' > /dev/null 2>&1 &
!tail -2 /tmp/hunt.log
```

`*** BEAT` in /tmp/hunt.log => candidate only. 2-method verify
(`python3 -m grind.lab.verify <candidate.json> 12 3`) before ANY claim.
