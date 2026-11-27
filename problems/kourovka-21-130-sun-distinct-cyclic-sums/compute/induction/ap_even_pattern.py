import itertools
for n in [4,6,8,10]:
    out=[]
    for p in itertools.permutations(range(1,n)):
        o=(0,)+p
        if o[1]>o[-1]: continue
        s=[o[i]+o[(i+1)%n] for i in range(n)]
        ev=sorted(x for x in s if x%2==0)
        if ev==[n-2,n] and len(set(s))==n: out.append(o)
    print(n,len(out),out[:12])
