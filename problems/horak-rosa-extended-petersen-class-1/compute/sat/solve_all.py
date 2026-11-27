import sys,time,json,os
from multiprocessing import Pool
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
from xp_common import orbits,xp_edges
def encode(k,E,extra=None):
    D=2*k+1; nv=max(max(e) for e in E)+1
    var=lambda i,c: i*D+c+1
    cl=[]; top=len(E)*D
    inc=[[] for _ in range(nv)]
    for i,(u,v) in enumerate(E): inc[u].append(i); inc[v].append(i)
    for i in range(len(E)):
        cl.append([var(i,c) for c in range(D)])
        for c in range(D):
            for d in range(c+1,D): cl.append([-var(i,c),-var(i,d)])
    for v in range(nv):
        for c in range(D):
            L=inc[v]
            for a in range(len(L)):
                for b in range(a+1,len(L)): cl.append([-var(L[a],c),-var(L[b],c)])
    # regular => each vertex sees every colour exactly once: add ALO per vertex/colour (implied, helps)
    for v in range(nv):
        for c in range(D): cl.append([var(i,c) for i in inc[v]])
    # symmetry breaking: vertex 0's edges get colours 0..D-1
    for c,i in enumerate(inc[0]): cl.append([var(i,c)])
    return cl,var,top
def run(args):
    k,S=args
    E=xp_edges(k,S); D=2*k+1
    cl,var,top=encode(k,E)
    t=time.time()
    with Solver(name='cadical195',bootstrap_with=cl) as s:
        r=s.solve(); m=s.get_model() if r else None
    dt=time.time()-t
    col=None
    if r:
        ms=set(x for x in m if x>0)
        col=[next(c for c in range(D) if var(i,c) in ms) for i in range(len(E))]
    return dict(k=k,S=list(S),sat=r,time=dt,edges=[list(e) for e in E],colour=col)
if __name__=='__main__':
    ks=list(map(int,sys.argv[1:]))
    os.makedirs('results',exist_ok=True)
    for k in ks:
        reps=orbits(k); t0=time.time()
        jobs=[(k,S) for S in sorted(reps)]
        with Pool(8) as p, open(f'results/k{k}.jsonl','w') as f:
            out=[]
            for res in p.imap_unordered(run,jobs,chunksize=1):
                res['orbit_size']=reps[tuple(res['S'])]
                f.write(json.dumps(res)+'\n'); out.append(res)
        nsat=sum(r['sat'] for r in out); unsat=[r['S'] for r in out if not r['sat']]
        mx=max(out,key=lambda r:r['time'])
        print(f"k={k} n={4*k+1} subsets={sum(reps.values())} orbits={len(reps)} SAT={nsat} UNSAT={unsat} maxtime={mx['time']:.2f}s at S={mx['S']} total={time.time()-t0:.1f}s",flush=True)
