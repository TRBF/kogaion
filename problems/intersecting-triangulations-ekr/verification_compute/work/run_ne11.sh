#!/bin/bash
cd "$(dirname "$0")/.."
timeout 3000 /data/code/conjecturesgobrr/.venv/bin/python make_cnf.py 11 1430 work/ne_11_1430.cnf noear > logs/make_ne11.log 2>&1
cd work
s=$(date +%s); timeout 40000 /data/code/conjecturesgobrr/tools/cadical/build/cadical ne_11_1430.cnf ne_11_1430.drat > ne_11_1430.out 2>&1; echo "exit $? $(( $(date +%s)-s ))s" >> ne_11_1430.out
