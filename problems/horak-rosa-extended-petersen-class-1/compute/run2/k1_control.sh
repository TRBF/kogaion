#!/bin/bash
# Control: k=1 (Petersen graph) must be UNSAT. DRAT proof via kissat, checked by drat-trim.
R=$(cd "$(dirname "$0")/../../../.." && pwd)
cd "$(dirname "$0")"
$R/.venv/bin/python -c "
import networkx as nx
from xp import edges
G=nx.Graph(); G.add_edges_from(edges(1,(1,)))
print('XP(10,{1}) isomorphic to Petersen:', nx.is_isomorphic(G, nx.petersen_graph()))"
$R/tools/kissat/build/kissat -q --no-binary certs/k1_UNSAT_1.cnf certs/k1.drat; echo "kissat exit $? (20=UNSAT)"
$R/tools/drat-trim/drat-trim certs/k1_UNSAT_1.cnf certs/k1.drat | grep -E "VERIFIED|ERROR|FAIL"
