import json, subprocess, sys, time, os, glob

os.chdir('/workspace/github__MD-Mushfiqur123__discoveries-lab/grind')
LOG = open('LOOP_LOG.md', 'a')

def log(msg):
    LOG.write(f"- {time.strftime('%Y-%m-%d %H:%M')} — {msg}\n")
    LOG.flush()
    print(msg, flush=True)

def best_size(fn):
    return len(json.load(open(fn)))

def count_conflicts(fn):
    # independent full verify before promoting
    code = json.load(open(fn))
    def lcs_ge(a, b, need):
        la, lb = len(a), len(b)
        if min(la, lb) < need: return False
        prev = [0]*(lb+1)
        for i in range(1, la+1):
            ai = a[i-1]; cur = [0]*(lb+1); mx = 0
            for j in range(1, lb+1):
                v = prev[j-1]+1 if ai == b[j-1] else (cur[j-1] if cur[j-1] >= prev[j] else prev[j])
                cur[j] = v
                if v > mx: mx = v
            if mx + (la-i) < need: return False
            prev = cur
        return prev[lb] >= need
    byL = {}
    for i, w in enumerate(code):
        byL.setdefault(len(w), []).append(i)
    for L, idxs in byL.items():
        for L2 in range(max(0, L-2), min(13, L+3)):
            if L2 not in byL: continue
            for i in idxs:
                for j in byL[L2]:
                    if j <= i: continue
                    la, lb = len(code[i]), len(code[j])
                    if lcs_ge(code[i], code[j], (la+lb-3)//2 + 1):
                        return True
    return False

BEST = 'beats/D2-12-3-481.json'
cur = best_size(BEST)
log(f"overnight loop start, current best {cur}")

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 100
while True:
    r = subprocess.run(['python3', 'mis_full.py', str(seed), '560'],
                       capture_output=True, text=True)
    tail = (r.stdout or '').strip().splitlines()[-1:] or ['(no output)']
    log(f"round seed {seed}: {tail[0]}")
    # promote any improvement found
    for f in glob.glob('beats/D2-12-3-*-seed*.json'):
        n = best_size(f)
        if n > cur:
            if not count_conflicts(f):
                log(f"IMPROVEMENT {cur} -> {n} in {f} — but failed verify, discarding")
                os.rename(f, f + '.INVALID')
                continue
            cur = n
            os.rename(BEST, f'beats/archive-{BEST.split("/")[-1]}')
            os.rename(f, BEST)
            log(f"*** PROMOTED new best: {n} words ({f}) — full verify passed")
            subprocess.run(['git', 'add', '--', 'beats/', 'LOOP_LOG.md'])
            subprocess.run(['git', 'commit', '-m', f'Record: D2(12,3) -> {n} (overnight loop)'])
            subprocess.run(['git', 'push'])
        else:
            os.remove(f)
    seed += 1
