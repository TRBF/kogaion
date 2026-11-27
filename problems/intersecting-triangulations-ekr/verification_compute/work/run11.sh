#!/bin/bash
cd "$(dirname "$0")"
s=$(date +%s); timeout 40000 /data/code/conjecturesgobrr/tools/cadical/build/cadical vc_11_1431.cnf vc_11_1431.drat > vc_11_1431.out 2>&1; echo "exit $? $(( $(date +%s)-s ))s" >> vc_11_1431.out
