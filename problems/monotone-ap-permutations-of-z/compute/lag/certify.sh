#!/bin/bash
# usage: certify.sh n num den mode  -> CNF + DRUP proof (cadical195) checked by tools/drup_check, plus kissat404 re-solve
cd /data/code/conjecturesgobrr/problems/monotone-ap-permutations-of-z/compute
n=$1; num=$2; den=$3; mode=$4; b=lag/cnf/lag_${num}_${den}_${mode}_n${n}
/data/code/conjecturesgobrr/.venv/bin/python lag/lag_stream.py $n $num $den $mode cadical195 $b.cnf $b.drup | grep -v ORDER
echo "drup_check: $(tools/drup_check $b.cnf $b.drup 2>/dev/null)"
/data/code/conjecturesgobrr/.venv/bin/python -c "
from pysat.formula import CNF; from pysat.solvers import Solver
f=CNF(from_file='$b.cnf'); s=Solver(name='kissat404',bootstrap_with=f.clauses); print('kissat404:', 'SAT' if s.solve() else 'UNSAT')
s=Solver(name='glucose4',bootstrap_with=f.clauses); print('glucose4:', 'SAT' if s.solve() else 'UNSAT')"
gzip -f $b.drup; ls -la $b.cnf $b.drup.gz | awk '{print $5, $9}'
