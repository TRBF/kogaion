import itertools
# --- product construction for harmonious orderings of odd abelian groups ---
def cyc_order(m): return [(i,) for i in range(m)]
def product(H, K):
    # H ordering of tuples (group mods_H), K ordering; rows j: (h_0..h_{p-1}, k_j)
    return [h+k for k in K for h in H]
def check_harm(order, mods):
    N=len(order); s={tuple((a+b)%m for a,b,m in zip(order[i],order[(i+1)%N],mods)) for i in range(N)}
    return len(s)==N and len(set(order))==N
for mods in [(3,3),(3,9),(5,15),(3,3,3),(3,5,7),(9,9),(3,3,3,3)]:
    o=cyc_order(mods[0])
    for m in mods[1:]: o=product(o,cyc_order(m))
    print("harmonious product", mods, check_harm(o,mods))
# --- zigzag in Z_p with dilation/translation ---
def zigzag(sorted_reps):
    a=sorted_reps; return a[0::2]+a[1::2][::-1]
def good(order,p):
    n=len(order); return len({(order[i]+order[(i+1)%n])%p for i in range(n)})==n
def zz_works(A,p):
    for lam in range(1,p):
        for t in range(p):
            reps=sorted((lam*a+t)%p for a in A)
            if good(zigzag(reps),p): return True
    return False
for p in [11,13,17,19]:
    fails=0; tot=0
    for n in range(3,p-1):
        for A in itertools.combinations(range(1,p),n-1):
            A=(0,)+A; tot+=1
            if not zz_works(A,p): fails+=1; ex=A
    print(f"Z_{p}: subsets containing 0, n=3..p-2: {tot}, zigzag-after-affine-map fails: {fails}", ("e.g. "+str(ex)) if fails else "")
