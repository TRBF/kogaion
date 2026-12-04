#!/bin/sh
cd "$(dirname "$0")"
PY=../../../.venv/bin/python
for f in snarks_10 snarks_18 snarks_20 snarks_22 snarks_26 snarks_28 vcrit_30 vcrit_32; do
  $PY c1c2.py results/$f.jsonl c1c2/bicrit_$f.jsonl bicritical 100000 2
done
for f in snarks_20 snarks_22 snarks_24; do
  $PY c1c2.py results/$f.jsonl c1c2/nonbicrit_$f.jsonl nonbicritical 100000 2
done
$PY c1c2.py results/snarks_26.jsonl c1c2/nonbicrit_snarks_26.jsonl nonbicritical 40 2
$PY c1c2.py results/snarks_28.jsonl c1c2/nonbicrit_snarks_28.jsonl nonbicritical 40 2
