"""Third-method cross-check of the 5-colourability filter: read graph6 from stdin, SAT (pysat) test
of 5-colourability, print graphs that are NOT 5-colourable."""
import sys
from pysat.solvers import Solver
from decomp2 import parse_g6
def k_col(n, E, k=5):
    v=lambda x,c: x*k+c+1
    cl=[[v(x,c) for c in range(k)] for x in range(n)]
    cl+=[[-v(a,c),-v(b,c)] for a,b in E for c in range(k)]
    if E: cl.append([v(E[0][0],0)]); cl.append([v(E[0][1],1)])
    with Solver(name='cd15', bootstrap_with=cl) as S: return S.solve()
if __name__=='__main__':
    cnt=bad=0
    for line in sys.stdin:
        if line.startswith('>') or not line.strip(): continue
        cnt+=1; n,E=parse_g6(line)
        if not k_col(n,E): bad+=1; sys.stdout.write(line)
    print('read',cnt,'non-5-col',bad,file=sys.stderr)
