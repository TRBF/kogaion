import itertools
def okall(o):
    n=len(o); s=[o[i]+o[(i+1)%n] for i in range(n)]
    if len(set(s))<n: return False
    O=[x for x in s if x%2]; E=[x for x in s if x%2==0]
    return all(abs(a-b)<=n-1 for a in O for b in E)
for n in [6,10,14]:
    ev=list(range(0,n,2)); od=list(range(1,n,2)); out=[]
    for p in itertools.permutations(od):
        if okall(ev+list(p)): out.append(p)
    print(n,len(out),out[:12])
