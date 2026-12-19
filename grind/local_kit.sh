#!/bin/bash
# Local 6-core CPU kit — run ALL hunts from the repo.
# Requirements: gcc, python3, ~1 GB free disk. No GPU needed.
# Usage: bash local_kit.sh
set -e
cd "$(dirname "$0")"
mkdir -p run
cd run

echo "== 1. build engines =="
gcc -O3 -march=native -o a3_sa_c ../a3/a3_sa.c -lm
gcc -O3 -march=native -o d2graph ../level1/d2graph.c -lm
gcc -O3 -march=native -o mis2 ../level1/mis2.c -lm

echo "== 2. build conflict graphs (one-time, ~1 min) =="
[ -f d2_12_7.adj ]  || ./d2graph 2 12 6 d2_12_7.adj
[ -f d3_7_5.adj ]   || ./d2graph 3 7 4  d3_7_5.adj
[ -f d3_7_6.adj ]   || ./d2graph 3 7 5  d3_7_6.adj
[ -f d3_9_8b.adj ]  || ./d2graph 3 9 7  d3_9_8b.adj

echo "== 3. seeds (Craftly witnesses, input only) =="
cat > seed_d2_12_7.json <<'J'
["00111011111","01010110001","111111111111","111010101010","000000000000","110000000011","111100001111","001100001100","110011110011","10001001110","1111","0000","000011110000","000000111111","101111111000","11111000000"]
J
cat > seed_d3_7_5.json <<'J'
["110102","102222","2210022","2222222","201122","221210","021111","0000111","1211120","1012200","002201","2022211","1110000","1200021","0200120","1112221","201000","0000000","1102011","1","2201011","0021102","0000222","1111111","2222000","2122012"]
J
cat > seed_d3_7_6.json <<'J'
["0210020","2212111","0000122","0022110","1200021","0211212","2200112","0001111","1111202","2011010","1222102","2220000","1012200","2012022","1100222","2","1102011","0000000","1110000","1111111","2222222","0222201"]
J
cat > seed_d3_9_8.json <<'J'
["0","012001200","111122220","202011222","220210210","111110000","222222222","002211000","112200011","000002222","011100221","102220022","111111111","012212112","222220000","211011012","222221111","000011111","000000000","210000201"]
J

HOURS=${HOURS:-12}
S=$((HOURS * 3600))

echo "== 4. launch all hunts (cores 1-5; core 6 free) =="
setsid nohup ./mis2 d2_12_7.adj  $S d127 seed_d2_12_7.json > m_d127.log 2>&1 < /dev/null &
setsid nohup ./mis2 d3_7_5.adj   $S d375 seed_d3_7_5.json  > m_d375.log 2>&1 < /dev/null &
setsid nohup ./mis2 d3_7_6.adj   $S d376 seed_d3_7_6.json  > m_d376.log 2>&1 < /dev/null &
setsid nohup ./mis2 d3_9_8b.adj  $S d398 seed_d3_9_8.json  > m_d398.log 2>&1 < /dev/null &
setsid nohup ./a3_sa_c $S a1 > hunt_a1.log 2> hunt_a1.err < /dev/null &

echo "== done. check progress: =="
echo "  tail -1 m_d127.log m_d375.log m_d376.log m_d398.log"
echo "  tail -1 hunt_a1.err"
echo "  best files: best_*.json (candidates only!)"
echo ""
echo "BEAT RULE: a best_*.json bigger than the Craftly number is a CANDIDATE."
echo "Send it for the 2-method pairwise audit BEFORE any claim."
echo "Targets: D2-12-7 >= 17 | D3-7-5 >= 27 | D3-7-6 >= 23 | D3-9-8 >= 21 | A3(10,5,6) >= 97"
