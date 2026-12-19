#!/bin/bash
# checkpoint.sh — reset-proof: push best witnesses to repo every 5 min
cd /workspace/run/l1 || exit 1
REPO=/workspace/github__MD-Mushfiqur123__discoveries-lab
DEST="$REPO/grind/a3/runs"
mkdir -p "$DEST"
while true; do
  sleep 300
  found=0
  for f in best_a8w*.json best_a8k*.json; do
    [ -f "$f" ] || continue
    sz=$(python3 -c "import json,sys;print(len(json.load(open('$f'))))" 2>/dev/null) || continue
    if [ "$sz" -ge 165 ]; then
      cp "$f" "$DEST/${f%.json}_sz$sz.json"
      found=1
    fi
  done
  if [ "$found" = "1" ]; then
    cd "$REPO" || exit 1
    git add -- grind/a3/runs/ 2>/dev/null
    git commit -m "grind/a3: checkpoint — SA best witnesses (auto, 5-min cycle)" 2>/dev/null
    git push origin vibe/a3-support-engine-cc586a 2>/dev/null
    cd /workspace/run/l1 || exit 1
  fi
done
