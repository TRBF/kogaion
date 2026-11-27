"""Faster enumerator for LINEAR 3-regular 3-partite 3-graphs (= 3 pairwise edge-disjoint triangle factors on 3m
vertices), up to isomorphism. Same scheme as enum3plex.py --linear (row-by-row, canonical dedupe of partials up to
row/col/sym perms with pynauty, final dedupe up to full hypergraph iso), plus forced-column pruning and
multiprocessing. Certificates are stored as 16-byte blake2b digests.
usage: python enum_lin_fast.py m nproc > out.g6"""
import sys, itertools, hashlib
from multiprocessing import Pool
from pynauty import Graph, certificate

M = None
def cert(rows, m, full=False):
    k = len(rows); E = [(r,c,s) for r,row in enumerate(rows) for (c,s) in row]
    N = k + 2*m + len(E)
    adj = {k+2*m+i: [r, k+c, k+m+s] for i,(r,c,s) in enumerate(E)}
    if full: col = [set(range(k+2*m)), set(range(k+2*m,N))]
    else: col = [set(range(k)), set(range(k,k+m)), set(range(k+m,k+2*m)), set(range(k+2*m,N))]
    return hashlib.blake2b(certificate(Graph(N, adjacency_dict=adj, vertex_coloring=col)), digest_size=16).digest()

def extensions(rows):
    m = M; k = len(rows); rem = m-k-1
    cd=[0]*m; sd=[0]*m; used=set()
    for row in rows:
        for c,s in row: cd[c]+=1; sd[s]+=1; used.add((c,s))
    fc=[c for c in range(m) if 3-cd[c]>rem]; fs=[s for s in range(m) if 3-sd[s]>rem]
    if len(fc)>3 or len(fs)>3: return {}
    ec=[c for c in range(m) if cd[c]<3 and c not in fc]; es=[s for s in range(m) if sd[s]<3 and s not in fs]
    out={}
    for cs0 in itertools.combinations(ec,3-len(fc)):
        cs=fc+list(cs0)
        for ss0 in itertools.combinations(es,3-len(fs)):
            ss=fs+list(ss0)
            for p in itertools.permutations(ss):
                row=tuple(sorted(zip(cs,p)))
                if any(x in used for x in row): continue
                r2=rows+[row]
                h=cert(r2,m, full=(k==m-1))
                if h not in out: out[h]=r2
    return out

def init(m):
    global M; M=m

def main():
    m=int(sys.argv[1]); npr=int(sys.argv[2]); init(m)
    level={b'':[]}
    with Pool(npr, initializer=init, initargs=(m,)) as pool:
        for k in range(m):
            new={}
            for d in pool.imap_unordered(extensions, list(level.values()), chunksize=64):
                for h,r in d.items():
                    if h not in new: new[h]=r
            level=new
            print(f'level {k+1}: {len(level)} classes', file=sys.stderr, flush=True)
    print(f'm={m}: {len(level)} linear hypergraphs up to iso', file=sys.stderr)
    for rows in level.values():
        E=[(r,c,s) for r,row in enumerate(rows) for (c,s) in row]
        n=len(E); adj=[0]*n
        for i,j in itertools.combinations(range(n),2):
            if any(E[i][t]==E[j][t] for t in range(3)): adj[i]|=1<<j; adj[j]|=1<<i
        # graph6
        bits=[(adj[j]>>i)&1 for j in range(1,n) for i in range(j)]
        bits+= [0]*((-len(bits))%6)
        s=chr(n+63)+''.join(chr(63+int(''.join(map(str,bits[i:i+6])),2)) for i in range(0,len(bits),6))
        sys.stdout.write(s+'\n')
if __name__=="__main__":
    main()
