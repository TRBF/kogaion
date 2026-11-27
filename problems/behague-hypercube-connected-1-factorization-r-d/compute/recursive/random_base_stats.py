# For random base colourings (directional colouring scrambled by many random Kempe swaps),
# count triples failing the Covering-Lemma criterion, and how many of those have a missing label
# (some direction i absent from Gamma_S), versus the heuristic prediction d*exp(-1.5N/d) per triple.
import random,itertools,math,sys
def rank(vs):
    piv={};r=0
    for v in vs:
        while v:
            b=v.bit_length()-1
            if b in piv: v^=piv[b]
            else: piv[b]=v;r+=1;break
    return r
def run(m,d,seed,swaps):
    R=random.Random(seed);N=1<<m
    while True:
        A=R.sample([v for v in range(1,N) if bin(v).count('1')%2],d)
        if rank(A)==m:break
    C=[list(range(d)) for _ in range(N)]; P=[list(range(d)) for _ in range(N)]
    for _ in range(swaps):
        y=R.randrange(N);a,b=R.sample(range(d),2);path=[];x=y;c=a
        while True:
            i=P[x][c];z=x^A[i];path.append((x,z,i));x=z;c=b if c==a else a
            if x==y and c==a:break
        for (x,z,i) in path:
            nw=b if C[x][i]==a else a;C[x][i]=nw;C[z][i]=nw
        for (x,z,i) in path: P[x][C[x][i]]=i;P[z][C[z][i]]=i
    bad=0;miss=0;disc=0
    for S in itertools.combinations(range(d),3):
        pot={0:0};st=[0];labels=set()
        while st:
            y=st.pop()
            for c in S:
                i=P[y][c];z=y^A[i];labels.add(i)
                if z not in pot: pot[z]=pot[y]^(1<<i);st.append(z)
        if len(pot)<N: disc+=1;bad+=1;continue
        if len(labels)<d: miss+=1
        vecs=[pot[y]^pot[y^A[P[y][c]]]^(1<<P[y][c]) for y in range(N) for c in S]
        if rank(vecs)<d-m: bad+=1
    T=d*(d-1)*(d-2)//6
    print(f"m={m} N={N} d={d}: bad {bad}/{T} (disconnected base {disc}, missing-label {miss}); heuristic missing-label count ~ {T*d*math.exp(-1.5*N/d):.1f}",flush=True)
for (m,d) in [(6,12),(6,16),(7,16),(7,24),(7,32),(8,32),(8,48)]:
    run(m,d,1,30*(1<<m)*d)
