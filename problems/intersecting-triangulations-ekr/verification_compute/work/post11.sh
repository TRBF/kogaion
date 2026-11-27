#!/bin/bash
# waits for the N=11 CaDiCaL runs, then checks their DRAT proofs with drat-trim (results in *.dratcheck.log)
cd "$(dirname "$0")"
DT=/data/code/conjecturesgobrr/tools/drat-trim/drat-trim
for f in vc_11_1431 ne_11_1430; do
  until grep -q "^exit" $f.out; do sleep 60; done
  if grep -q "^s UNSATISFIABLE" $f.out; then
    s=$(date +%s); timeout 100000 $DT $f.cnf $f.drat -t 100000 > $f.dratcheck.log 2>&1; echo "exit $? $(( $(date +%s)-s ))s" >> $f.dratcheck.log
  fi
done
