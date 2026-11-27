#!/bin/bash
# Build kernel-checked certificate modules CertK{d} in groups of 4 (ascending d), logging times.
export PATH=$HOME/.elan/bin:$PATH
cd /data/code/conjecturesgobrr/lean/OpenProblems
LOG=/data/code/conjecturesgobrr/problems/behague-hypercube-connected-1-factorization-r-d/lean/build_kernel.log
start=${1:-7}; stop=${2:-32}
d=$start
while [ $d -le $stop ]; do
  targets=""; ds=""
  for k in 0 1 2 3; do
    e=$((d+k)); [ $e -le $stop ] && targets="$targets OpenProblems.HypercubeFactorization.CertK$e" && ds="$ds $e"
  done
  t0=$(date +%s)
  lake build $targets > /tmp/bk_$d.log 2>&1
  rc=$?
  t1=$(date +%s)
  echo "d=$ds rc=$rc wall=$((t1-t0))s $(grep -o 'Built OpenProblems.HypercubeFactorization.CertK[0-9]* ([0-9.a-z]*)' /tmp/bk_$d.log | tr '\n' ' ')" >> $LOG
  grep -i "error" /tmp/bk_$d.log | head -5 >> $LOG
  [ $rc -ne 0 ] && break
  d=$((d+4))
done
echo DONE >> $LOG
