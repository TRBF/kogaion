#!/bin/bash
# usage: run_all.sh idx...  : full divisor sweep for groups/g$idx.json, 4 in parallel
cd "$(dirname "$0")"
for i in "$@"; do
  echo "timeout 3000 /data/code/conjecturesgobrr/.venv/bin/python factor.py groups/g$i.json results_g$i.json > logs/g$i.log 2>&1"
done | xargs -P 4 -I{} bash -c "{}"
