#!/usr/bin/env bash
# second-phase queue (run after 256 full scan): uses scan2.g in filter mode
cd "$(dirname "$0")"
export SCRIPT=scan2.g
while pgrep -f "run.sh 256" >/dev/null; do sleep 20; done
time ./run.sh 2187 9310 300 filter 6
time ./run.sh 78125 34297 1000 filter 6
# order 512: subsets (see report). p-class>=3 ranges + rank 8 + trivial ends
time ./run.sh 512 10494213 1000 filter 6 1 2044
time ./run.sh 512 10494213 2000 filter 6 2046 60903
time ./run.sh 512 10494213 2000 filter 6 10481222 10493061
time ./run.sh 512 10494213 100 filter 6 10494174 10494213
time ./run.sh 512 10494213 3000 filter 6 67613 420514
time ./run.sh 512 10494213 3000 filter 6 6249624 7532392
