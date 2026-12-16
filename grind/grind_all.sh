#!/bin/bash
# Overnight grind: attack every Craftly witness for SECONDS-per-file given as arg.
# Usage:  ./grind_all.sh <seconds_per_file> [witness_dir]
# Results: any improvement is written to ./beats/<name> fully self-verified.
set -u
BUDGET="${1:-300}"
DIR="${2:-witnesses}"
mkdir -p beats
echo "=== coverings ==="
for f in "$DIR"/C-*.json; do python3 "$(dirname "$0")/cover_engine.py" "$f" "$BUDGET" $RANDOM; done
echo "=== ternary constant-weight codes ==="
for f in "$DIR"/A3-*; do python3 "$(dirname "$0")/code_engine.py" "$f" "$BUDGET" $RANDOM; done
echo "=== insertion-deletion codes ==="
for f in "$DIR"/D-*.json; do python3 "$(dirname "$0")/d_engine.py" "$f" "$BUDGET" $RANDOM; done
echo "=== done; beats saved in ./beats/ ==="
