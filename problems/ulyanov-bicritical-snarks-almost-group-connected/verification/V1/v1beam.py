import networkx as nx, sys
def beam_order(G, K=3000):
    nodes=list(G.nodes()); idx={v:i for i,v in enumerate(nodes)}
    nb=[0]*len(nodes)
    for v in nodes:
        for w in G[v]: nb[idx[v]]|=1<<idx[w]
    n=len(nodes)
    # state: mask -> (maxw, sumcost, order, front)
    beam={0:(0,0,(),0)}
    for step in range(n):
        nxt={}
        for mask,(mw,sc,order,fr) in beam.items():
            for i in range(n):
                if mask>>i&1: continue
                back=bin(nb[i]&mask).count('1')
                f2=fr-back+(3-back)
                m2=mask|1<<i
                cand=(max(mw,f2),sc+3**f2,order+(i,),f2)
                if m2 not in nxt or cand[:2]<nxt[m2][:2]: nxt[m2]=cand
        items=sorted(nxt.items(), key=lambda kv:(kv[1][0],kv[1][3],kv[1][1]))[:K]
        beam=dict(items)
    (mask,(mw,sc,order,fr)),=sorted(beam.items(),key=lambda kv:kv[1][:2])[:1]
    return mw, sc, [nodes[i] for i in order]
if __name__=='__main__':
    for n in (20,22,26,28):
        L=[l.strip() for l in open(f'../../compute/data_hog/4_vertex_critical_snarks.{n}.g6') if l.strip()]
        for l in L[:3]:
            G=nx.from_graph6_bytes(l.encode())
            print(n, beam_order(G)[:2], flush=True)
