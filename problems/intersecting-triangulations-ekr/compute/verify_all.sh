#!/bin/bash
# Re-check all certificates. Needs: python venv, drat-trim binary (set DRATTRIM), xz.
set -e
PY=${PY:-/data/code/conjecturesgobrr/.venv/bin/python}
DRATTRIM=${DRATTRIM:-/data/tmp/tri/bin/drat-trim}
cd "$(dirname "$0")"
$PY checker.py certs/cert_N6.json certs/cert_N7.json certs/cert_N8.json certs/cert_N9.json certs/cert_N10.json certs/cert_N11.json
TMP=$(mktemp -d)
for spec in 6:6 7:15 8:43; do
  N=${spec%%:*}; K=${spec##*:}
  $PY write_cnf_independent.py certs/cert_N$N.json $K $TMP/N$N.cnf > /dev/null
  cmp $TMP/N$N.cnf certs/sat_N${N}_K$K.cnf && echo "N=$N: stored CNF == freshly regenerated CNF"
  $PY checker.py certs/cert_N$N.json --cnf certs/sat_N${N}_K$K.cnf | tail -1
  xz -dc certs/sat_N$N.drat.xz > $TMP/N$N.drat
  $DRATTRIM certs/sat_N${N}_K$K.cnf $TMP/N$N.drat -t 3000 | tr -d "\r" | grep -E "^s VERIFIED" && echo "N=$N: DRAT proof that no intersecting family of size $K exists: VERIFIED"
done
rm -rf $TMP
