#!/data/data/com.termux/files/usr/bin/bash
# Phone mode: 2 workers, low heat. Keep the case off and the phone plugged in.
DIR="$(dirname "$0")"
termux-wake-lock 2>/dev/null || true
pids=""
for w in 1 2; do
  ( sleep $((w * 3)); cd "$DIR" && nice -n 10 ./start.sh 9 4 8 59 1 ) & pids="$pids $!"
done
echo "phone workers started (pids:$pids) — press Ctrl+C to stop all"
wait $pids
