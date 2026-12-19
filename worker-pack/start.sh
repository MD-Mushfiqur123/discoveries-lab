#!/data/data/com.termux/files/usr/bin/bash
# a3-hunt worker pack — runs on Linux PCs and Android (Termux)
# Usage: ./start.sh [N] [D] [W] [TARGET] [WORKERS]
# Default: A3(9,4,8) target 59, 2 workers
set -e
cd "$(dirname "$0")"
N=${1:-9}; D=${2:-4}; W=${3:-8}; TARGET=${4:-59}; WORKERS=${5:-2}
mkdir -p hunt
python3 ../grind/a3/a3gen_graph.py $N $D $W hunt.adj 2>/dev/null || python3 a3gen_graph.py $N $D $W hunt.adj
[ -f a9tabu ] || { SRC=../grind/a3/a9tabu.c; [ -f a9tabu.c ] || cp $SRC .; gcc -O2 a9tabu.c -o a9tabu -lm; }
i=0
while true; do
  i=$((i+1))
  SEED=$(( (RANDOM * 32768 + RANDOM) * 2 + i ))
  TAG="w${WORKERS}r${i}$(date +%s)"
  ./a9tabu hunt.adj 3600 $TAG hunt/seed.json $TARGET $SEED 2>&1 | tee hunt/log-$TAG.txt
  if grep -q FEASIBLE hunt/log-$TAG.txt 2>/dev/null; then
    python3 ../grind/a3/a3_verify.py tabu_$TAG.json $N $D $W > hunt/verify-$TAG.txt 2>/dev/null || python3 a3_verify.py tabu_$TAG.json $N $D $W > hunt/verify-$TAG.txt
    cat hunt/verify-$TAG.txt
    grep -q VALID hunt/verify-$TAG.txt && echo "*** WITNESS FOUND: tabu_$TAG.json (copy hunt/ folder to the repo) ***"
  fi
  rm -f hunt/log-$TAG.txt
done
