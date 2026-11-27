import networkx as nx, json, subprocess, time
from check_independent import build  # noqa (runs nothing with no argv)
from solve_all import encode
from xp_common import xp_edges, canon
from pysat.solvers import Solver
P=nx.petersen_graph()
for S in ({1},{2}):
    G=build(1,S); print('k=1 S=',S,'iso Petersen:',nx.is_isomorphic(G,P))
# k=1 UNSAT: DRAT proof with kissat + drat-trim (no symmetry-breaking unit clauses issue: they are part of the CNF)
cl,var,top=encode(1,xp_edges(1,[1]))
nv=max(abs(l) for c in cl for l in c)
with open('k1.cnf','w') as f:
    f.write(f'p cnf {nv} {len(cl)}\n'); [f.write(' '.join(map(str,c))+' 0\n') for c in cl]
r=subprocess.run(['/data/code/conjecturesgobrr/tools/kissat/build/kissat','-q','k1.cnf','k1.drat','--no-binary'],capture_output=True,text=True); print('kissat exit',r.returncode)
r=subprocess.run(['/data/code/conjecturesgobrr/tools/drat-trim/drat-trim','k1.cnf','k1.drat'],capture_output=True,text=True); print([l for l in r.stdout.splitlines() if 'VERIFIED' in l or 'ERROR' in l])
# k=4 open cases directly, without orbit reduction, two solvers
for S in ([1,2,3,4],[1,2,6,7]):
    print('canon',S,canon(S,4))
    cl,var,top=encode(4,xp_edges(4,S))
    for nm in ('cadical195','glucose4'):
        t=time.time()
        with Solver(name=nm,bootstrap_with=cl) as s:
            r=s.solve(); m=s.get_model()
        D=9; E=xp_edges(4,S); ms=set(x for x in m if x>0)
        col=[next(c for c in range(D) if var(i,c) in ms) for i in range(len(E))]
        rec=dict(k=4,S=S,sat=r,time=time.time()-t,edges=[list(e) for e in E],colour=col,solver=nm)
        open('k4_open_cases.jsonl','a').write(json.dumps(rec)+'\n')
        print(S,nm,r,round(time.time()-t,3))
