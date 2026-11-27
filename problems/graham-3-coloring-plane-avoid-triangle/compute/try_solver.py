import sys, time
from pysat.formula import CNF
from pysat.solvers import Solver
f = CNF(from_file=sys.argv[1]); t = time.time()
s = Solver(name=sys.argv[2], bootstrap_with=f.clauses)
r = s.solve(); print(sys.argv[2], 'SAT' if r else 'UNSAT', round(time.time() - t, 1), flush=True)
