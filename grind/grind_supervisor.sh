#!/bin/bash
# grind_supervisor.sh — self-healing engine farm supervisor
# Every 120s: restart dead engines with fresh seeds, snapshot status,
# detect BEAT lines. Runs until HOURS budget exhausted.
cd /tmp/grind
HOURS=${1:-6}
END=$((SECONDS + HOURS * 3600))
rle_s=9; lens_s=61; xover_s=21; scratch_s=303
cycle=0
echo "[$(date '+%H:%M:%S')] supervisor up, budget ${HOURS}h" >> supervisor.log
while [ $SECONDS -lt $END ]; do
  cycle=$((cycle + 1))
  alive=0; restarted=""

  alive_check() {
    ps aux | grep python3 | grep -v grep | grep -q "$1" && return 0 || return 1
  }

  if ! alive_check "rle_mis.py"; then
    nohup python3 rle_mis.py 3600 $rle_s > rle_auto_$rle_s.log 2>&1 &
    restarted="$restarted rle($rle_s)"; rle_s=$((rle_s + 1))
  else alive=$((alive + 1)); fi

  if ! alive_check "lens.py" && ! alive_check "lens_long.py"; then
    nohup python3 lens.py 3600 $lens_s > lens_auto_$lens_s.log 2>&1 &
    restarted="$restarted lens($lens_s)"; lens_s=$((lens_s + 1))
  else alive=$((alive + 1)); fi

  if ! alive_check "xover.py"; then
    nohup python3 xover.py 3600 $xover_s > xover_auto_$xover_s.log 2>&1 &
    restarted="$restarted xover($xover_s)"; xover_s=$((xover_s + 1))
  else alive=$((alive + 1)); fi

  if ! alive_check "short_exact.py"; then
    nohup python3 short_exact.py 3600 > short_bnb_auto.log 2>&1 &
    restarted="$restarted bnb"
  else alive=$((alive + 1)); fi

  if ! alive_check "long_trade.py"; then
    s=$((cycle % 7 + 1))
    nohup python3 long_trade.py 3600 $s > long_trade_auto.log 2>&1 &
    restarted="$restarted lt($s)"
  else alive=$((alive + 1)); fi

  if ! alive_check "scratch_sa.py"; then
    nohup python3 scratch_sa.py 3600 $scratch_s > scratch_auto.log 2>&1 &
    restarted="$restarted scratch($scratch_s)"; scratch_s=$((scratch_s + 1))
  else alive=$((alive + 1)); fi

  if ! alive_check "msfq2-eng" && ! alive_check "msfq3-eng"; then
    nohup python3 msfq3-eng-25112010.py 3600 $((900 + cycle)) > msfq_auto.log 2>&1 &
    restarted="$restarted msfq3"
  else alive=$((alive + 1)); fi

  if ! alive_check "pair_attack"; then
    : # pair_attack tiers are one-shot; supervisor logs completion only
  fi

  # beat scan across all logs
  beats=$(grep -h "BEAT" *.log 2>/dev/null | grep -v "beats=0" | tail -n 3)
  best_line=$(grep -h "NEW BEST" *.log 2>/dev/null | tail -n 1)
  echo "[$(date '+%H:%M:%S')] cycle=$cycle alive=$alive restarted:${restarted:- none} ${best_line:+|| $best_line} ${beats:+|| BEAT-SCAN: $beats}" >> supervisor.log
  sleep 120
done
echo "[$(date '+%H:%M:%S')] supervisor done after $cycle cycles" >> supervisor.log
