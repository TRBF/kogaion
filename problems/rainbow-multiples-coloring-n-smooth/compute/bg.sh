#!/bin/bash
# bg.sh OUTFILE TIMEOUT cmd... : run detached with timeout, append exit code and wall time
out=$1; to=$2; shift 2
setsid nohup bash -c 's=$(date +%s); timeout '"$to"' "$@" > '"$out"' 2>&1; echo "exit=$? wall=$(( $(date +%s)-s ))s" >> '"$out" _ "$@" >/dev/null 2>&1 < /dev/null &
