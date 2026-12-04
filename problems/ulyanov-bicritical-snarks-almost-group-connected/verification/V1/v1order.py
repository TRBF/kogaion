import random, networkx as nx, sys
sys.path.insert(0, __file__.rsplit('/',1)[0])
from v1dfa import best_order
def widths(G, order):
    pos={v:i for i,v in enumerate(order)}; n=len(order)
    diff=[0]*(n+1)
    for u,v in G.edges():
        a,b=sorted((pos[u],pos[v])); diff[a+1]+=1; diff[b+1]-=1
    w=[];c=0
    for k in range(n+1):
        c+=diff[k]; w.append(c)
    return w
def cost(G,order):
    w=widths(G,order); return (max(w), sum(3**x for x in w))
def anneal(G, iters=20000, seed=0):
    rng=random.Random(seed)
    order=best_order(G,tries=100,seed=seed)[1]
    cur=cost(G,order); best=(cur,order[:])
    n=len(order)
    for it in range(iters):
        i,j=rng.sample(range(n),2)
        o=order[:]
        if rng.random()<0.5: o[i],o[j]=o[j],o[i]
        else:
            x=o.pop(i); o.insert(j,x)
        c=cost(G,o)
        T=max(0.01, 1-it/iters)
        if c<=cur or rng.random()<0.02*T:
            order,cur=o,c
            if c<best[0]: best=(c,o[:])
    return best
if __name__=='__main__':
    for n in (20,22,26):
        L=[l.strip() for l in open(f'../../compute/data_hog/4_vertex_critical_snarks.{n}.g6') if l.strip()]
        for l in L[:4]:
            G=nx.from_graph6_bytes(l.encode())
            print(n, anneal(G)[0], flush=True)
