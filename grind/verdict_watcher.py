#!/usr/bin/env python3
"""verdict_watcher: closes the loop on the loop500 driver.

1. BEAT AUTO-VERIFY: the moment rust_beats.json becomes non-empty, builds a
   candidate code (frozen witness + beat words, deduplicated) and runs the
   two-method verifier (grind.lab.verify). Writes BEAT_VERIFIED.txt with the
   full verdict. Writes BEAT_VALID only if the verifier's verdict is VALID.
   It never claims anything beyond what the verifier prints.

2. STAGE VERDICT RECORD: when loop500 records a new stage DONE line in
   PROGRESS.md, rewrites grind/STATUS.md with the verdict and commits+pushes
   it (only that file) so the campaign log stays visible on GitHub.

Run: nohup python3 verdict_watcher.py > /tmp/grind/verdict_watcher.log 2>&1 &
"""

import json
import os
import re
import subprocess
import sys
import time

REPO = "/workspace/github__MD-Mushfiqur123__discoveries-lab"
G = "/tmp/grind"
STATUS = os.path.join(REPO, "grind", "STATUS.md")
FROZEN = os.path.join(G, "frozen_witness.json")


def load_beats():
    try:
        with open(os.path.join(G, "rust_beats.json")) as f:
            b = json.load(f)
        return b if isinstance(b, list) else []
    except Exception:
        return []


def handle_beats():
    beats = load_beats()
    if not beats or os.path.exists(os.path.join(G, "BEAT_VERIFIED.txt")):
        return
    try:
        with open(FROZEN) as f:
            w = json.load(f)
        words = w["code"] if isinstance(w, dict) and "code" in w else w
    except Exception as e:
        open(os.path.join(G, "BEAT_VERIFIED.txt"), "w").write(f"frozen witness unreadable: {e}\n")
        return
    merged = set(words)
    for b in beats:
        if isinstance(b, dict):
            merged.update(b.get("words", []))
    cand = {"code": sorted(merged)}
    with open(os.path.join(G, "beat_candidate.json"), "w") as f:
        json.dump(cand, f)
    r = subprocess.run(
        [sys.executable, "-m", "grind.lab.verify", os.path.join(G, "beat_candidate.json"), "12", "3"],
        cwd=REPO, capture_output=True, text=True, timeout=1800,
    )
    out = r.stdout + r.stderr
    with open(os.path.join(G, "BEAT_VERIFIED.txt"), "w") as f:
        f.write(out)
    if '"verdict": "VALID"' in out or '"verdict":"VALID"' in out:
        open(os.path.join(G, "BEAT_VALID"), "w").write("two-method verifier: VALID\n")
    print(f"[watcher] beat verify exit={r.returncode} size={len(merged)}", flush=True)


def done_lines():
    try:
        with open(os.path.join(G, "PROGRESS.md")) as f:
            prog = f.read()
    except Exception:
        return []
    return re.findall(r"\[loop500\] stage (m=\d+ max-deg=\d+) DONE: (.*)", prog)


def tail_log(path, n=3):
    try:
        with open(path) as f:
            return [l.rstrip() for l in f.readlines()[-n:]]
    except Exception:
        return []


def update_status(seen):
    dones = done_lines()
    new = [x for x in dones if x not in seen]
    if not new:
        return seen
    live_log = None
    m = re.search(r"stage (m=(\d+) max-deg=(\d+)) budget", open(os.path.join(G, "PROGRESS.md")).read()[-400:])
    if m:
        live_log = os.path.join(G, f"rust_loop_{m.group(2)}_d{m.group(3)}.log")
    beats = load_beats()
    lines = [
        f"# LIVE STATUS — verdict_watcher auto-update {time.strftime('%F %T')}",
        "",
        "## loop500 stage verdicts (machine-verified)",
        *[f"- {d}: {res}" for d, res in dones],
        "",
        f"## beats: {len(beats)} "
        + ("(BEAT_VERIFIED.txt written — see verdict)" if os.path.exists(os.path.join(G, "BEAT_VERIFIED.txt")) else ""),
        "",
        "## current stage tail",
        "```",
        *(tail_log(live_log) if live_log else []),
        "```",
        "",
    ]
    with open(STATUS, "w") as f:
        f.write("\n".join(lines))
    subprocess.run(["git", "add", "--", "grind/STATUS.md"], cwd=REPO, check=False)
    subprocess.run(["git", "commit", "-m", "verdict_watcher: stage verdict snapshot"], cwd=REPO, check=False)
    subprocess.run(["git", "push"], cwd=REPO, check=False)
    print(f"[watcher] status updated with {len(new)} new verdict(s)", flush=True)
    return set(dones)


def main():
    seen = set(done_lines())
    while True:
        handle_beats()
        seen = update_status(seen)
        time.sleep(30)


if __name__ == "__main__":
    main()
