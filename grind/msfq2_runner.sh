#!/bin/bash
# msfq2-eng-25112010 loop runner — parallel tempering chain, fresh seed each cycle
cd /tmp/grind
s=301
end=$((SECONDS + 3600))
while [ $SECONDS -lt $end ]; do
  python3 msfq2-eng-25112010.py 200 $s
  s=$((s + 1))
done
echo "msfq2 runner done, last seed $s"
