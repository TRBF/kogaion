import math,random
def isprime(n):
    if n<2: return False
    for p in [2,3,5,7,11,13,17,19,23,29,31,37]:
        if n%p==0: return n==p
    d=n-1;s=0
    while d%2==0: d//=2;s+=1
    for a in [2,3,5,7,11,13,17,19,23,29,31,37]:
        x=pow(a,d,n)
        if x in(1,n-1): continue
        for _ in range(s-1):
            x=x*x%n
            if x==n-1: break
        else: return False
    return True
def rho(n):
    if n%2==0: return 2
    while True:
        c=random.randrange(1,n);f=lambda x:(x*x+c)%n
        x=y=random.randrange(2,n);d=1
        while d==1:
            x=f(x);y=f(f(y));d=math.gcd(abs(x-y),n)
        if d!=n: return d
def factor(n,out=None):
    if out is None: out={}
    if n==1: return out
    if isprime(n): out[n]=out.get(n,0)+1; return out
    for p in range(2,1000):
        if n%p==0:
            while n%p==0: out[p]=out.get(p,0)+1; n//=p
            return factor(n,out)
    d=rho(n); factor(d,out); factor(n//d,out); return out
def admissible(N,m):
    # N odd, all prime-power parts p^a with m | p^a-1
    return all(pow(p,a,m)==1 for p,a in factor(N).items())
