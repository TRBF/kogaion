#!/bin/bash
cd "$(dirname "$0")"
s=$(date +%s); timeout 30000 /data/code/conjecturesgobrr/tools/drat-trim/drat-trim ne_10_429.cnf ne_10_429.drat -t 30000 > ne_10_429.dratcheck.log 2>&1; echo "exit $? $(( $(date +%s)-s ))s" >> ne_10_429.dratcheck.log
