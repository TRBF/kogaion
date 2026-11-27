#!/usr/bin/env bash
# Usage: run.sh N NGROUPS CHUNK MODE [PROCS] [LO_START] [HI_END]
# Runs scan.g on SmallGroup(N, LO..HI) in chunks, in parallel; skips chunks already done.
cd "$(dirname "$0")"
N=$1; NG=$2; CH=$3; MODE=$4; P=${5:-6}; S=${6:-1}; E=${7:-$NG}
mkdir -p out
for ((lo=S; lo<=E; lo+=CH)); do
  hi=$((lo+CH-1)); ((hi>E)) && hi=$E
  f=out/${N}_${MODE}_${lo}_${hi}
  [[ -f $f.done ]] || echo "$lo $hi"
done | xargs -P "$P" -n 2 sh -c 'timeout 20000 ../../../tools/gap.sh -o 700m -c "N:='"$N"';LO:=$0;HI:=$1;MODE:=\"'"$MODE"'\";OUT:=\"out/'"$N"'_'"$MODE"'_$0_$1\";" ${SCRIPT:-scan.g} < /dev/null > out/log_'"$N"'_$0.txt 2>&1'
