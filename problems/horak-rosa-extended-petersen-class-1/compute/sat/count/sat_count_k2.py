# independent cross-check of k=2 count via SAT enumeration with blocking clauses
import sys; sys.path.insert(0,'.')
from solve_all import encode
from xp_common import xp_edges
from pysat.solvers import Solver
E=xp_edges(2,(1,2)); cl,var,top=encode(2,E); n=0
prim=[var(i,c) for i in range(len(E)) for c in range(5)]
with Solver(name='cadical195',bootstrap_with=cl) as s:
    while s.solve():
        m=s.get_model(); n+=1
        s.add_clause([-x for x in prim if m[x-1]>0])
print('k=2 S=(1,2) colourings with vertex-0 fixed:',n)
