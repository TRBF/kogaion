import itertools
from ap_k_odd3 import okall
n=10; out=[]
for p in itertools.permutations(range(1,n)):
    o=(0,)+p
    if o[1]>o[-1]: continue
    if okall(o): out.append(o)
print(len(out))
for o in out:
    s=[o[i]+o[(i+1)%n] for i in range(n)]
    print(o, s)
