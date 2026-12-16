#!/bin/bash
# msfq-eng-25112010 loop runner: each run = 1 crore iterations, fresh seed each time
cd /tmp/grind
s=43
end=$((SECONDS + 3600))
while [ $SECONDS -lt $end ]; do
  python3 msfq-eng-25112010.py 200 $s
  s=$((s + 1))
done
echo "msfq-eng-25112010 runner done, last seed $s"
