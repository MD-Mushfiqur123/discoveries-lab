#!/bin/bash
cd /tmp/grind
s=401
end=$((SECONDS + 3600))
while [ $SECONDS -lt $end ]; do
  python3 msfq3-eng-25112010.py 240 $s
  s=$((s + 1))
done
echo "msfq3 runner done, last seed $s"
