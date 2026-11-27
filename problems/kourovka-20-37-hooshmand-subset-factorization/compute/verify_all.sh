#!/bin/bash
# Independent GAP verification of every results*.json / found*.json file -> verify_logs/<file>.out
cd "$(dirname "$0")"; mkdir -p verify_logs
for f in "$@"; do
  (echo "INFILE:=\"$f\";"; cat verify.g) > /tmp/ver_$$.g
  timeout 1800 ../../../tools/gap.sh /tmp/ver_$$.g < /dev/null > verify_logs/$f.out 2>&1
  echo "$f: $(grep -c 'verified=true' verify_logs/$f.out) verified, $(grep -c 'verified=false' verify_logs/$f.out) FAILED, $(grep -o 'ALL FOUND FACTORIZATIONS VERIFIED: .*' verify_logs/$f.out)"
done
