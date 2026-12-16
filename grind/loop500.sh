#!/bin/bash
cd /tmp/grind
K=/tmp/grind/d2kernel/target/release/d2kernel
CODE=/tmp/grind/cand_rle_482.json
echo "[loop500] started $(date '+%F %T')" >> PROGRESS.md
while true; do
  for stage in "5 2 14400" "4 3 14400" "6 2 14400" "6 1 7200"; do
    set -- $stage; M=$1; D=$2; B=$3
    BEAT_BEFORE=$(cat rust_beats.json 2>/dev/null)
    echo "[loop500] stage m=$M max-deg=$D budget=${B}s start $(date '+%T')" >> PROGRESS.md
    $K chain --code $CODE --m $M --max-deg $D --budget $B --dpr 2.0 --threads 4 --max-combos 5000000000 > rust_loop_m${M}_d${D}.log 2>&1
    RESULT=$(tail -n 1 rust_loop_m${M}_d${D}.log)
    echo "[loop500] stage m=$M max-deg=$D DONE: $RESULT $(date '+%T')" >> PROGRESS.md
    BEAT_NOW=$(cat rust_beats.json 2>/dev/null)
    if [ "$BEAT_NOW" != "$BEAT_BEFORE" ] && [ -n "$BEAT_NOW" ] && [ "$BEAT_NOW" != "[]" ]; then
      echo "[loop500] *** BEAT ALERT: $BEAT_NOW" >> PROGRESS.md
      touch BEAT_ALERT
      exit 0
    fi
  done
done
