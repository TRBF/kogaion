#!/bin/bash
cd /data/code/conjecturesgobrr/problems/luzar-sotak-2-homogeneous-cubic-four-colours/compute/recolouring
PY=/data/code/conjecturesgobrr/.venv/bin/python
if [ "$1" = types ]; then for n in 6 8 10 12; do $PY typegraph.py $n 2>&1 | grep -v Warn; done > types.log
else (time $PY stuck.py 14 5 8) 2>&1 | grep -v Warn > stuck_n14.log; fi
