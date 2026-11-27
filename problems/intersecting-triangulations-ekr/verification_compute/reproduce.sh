#!/bin/bash
# Verifier's reproduction script. Needs: venv python (numpy, highspy), cadical, drat-trim.
set -e
cd "$(dirname "$0")"
PY=/data/code/conjecturesgobrr/.venv/bin/python
C=/data/code/conjecturesgobrr/tools/cadical/build/cadical
DT=/data/code/conjecturesgobrr/tools/drat-trim/drat-trim
$PY enum_tri.py 7 8 9 10 11            # own enumerator, asserts Catalan counts
$PY test_counter.py                     # exhaustive test of own Sinz counter
for spec in "7 15 x vc" "8 43 x vc" "9 133 x vc" "10 430 x vc" "11 1431 x vc" \
            "7 14 noear ne" "8 42 noear ne" "9 132 noear ne" "10 429 noear ne" "11 1430 noear ne"; do
  set -- $spec; f=work/$4_$1_$2
  $PY make_cnf.py $1 $2 $f.cnf $3
  $C --binary=false $f.cnf $f.drat | grep '^s'          # expect s UNSATISFIABLE
  $DT $f.cnf $f.drat -t 100000 | tr -d '\r' | grep '^s'  # expect s VERIFIED
done
