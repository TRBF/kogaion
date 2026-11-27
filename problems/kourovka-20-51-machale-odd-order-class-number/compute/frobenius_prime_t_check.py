import sys; sys.path.insert(0,'/data/code/conjecturesgobrr/problems/kourovka-20-51-machale-odd-order-class-number/compute'); from factor_util import *
# 20.51: primes p>=5 realized by Frobenius A x| C_m, N=m(p-m)+1 admissible for C_m
fails=[]; mused={}
P=int(sys.argv[1])
sieve=bytearray([1])*(P+1)
for i in range(2,int(P**.5)+1):
    if sieve[i]: sieve[i*i::i]=bytearray(len(sieve[i*i::i]))
for p in range(5,P+1):
    if not sieve[p]: continue
    ok=None
    for m in range(3,p-1,2):
        N=m*(p-m)+1
        if admissible(N,m): ok=m;break
    if ok is None: fails.append(p)
    else: mused[ok]=mused.get(ok,0)+1
print("fails",fails); print("max m used",max(mused), sorted(mused.items())[:10])
