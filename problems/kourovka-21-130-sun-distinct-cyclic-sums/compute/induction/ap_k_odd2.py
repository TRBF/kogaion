import itertools
for k in [5,7,9,11]:
    els=list(range(3,k)); target=set(range(5,2*k-2,2)); out=[]
    for p in itertools.permutations(els):
        if p[0]!=k-3: continue
        s=[p[i]+p[i+1] for i in range(len(p)-1)]+[p[-1]]
        if set(s)==target and len(s)==len(target): out.append(p)
    print(k,len(out),out[:10])
