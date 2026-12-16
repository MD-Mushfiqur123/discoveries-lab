#!/bin/bash
cd /tmp/grind
while pgrep -f chain3_run.py > /dev/null; do sleep 20; done
echo "[watcher] chain3 finished at $(date +%H:%M:%S)"
nohup python3 chain4_run.py > chain4.log 2>&1 &
echo "[watcher] chain4 launched"
