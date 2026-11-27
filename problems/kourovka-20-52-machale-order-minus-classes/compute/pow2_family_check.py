import sys; sys.path.insert(0,'/data/code/conjecturesgobrr/problems/kourovka-20-52-machale-order-minus-classes/compute'); from factor_util import *
def adm3(N):
    while N%3==0: N//=3
    return admissible(N,3)
fails=[]
for s in range(0,int(sys.argv[1])):
    a = admissible(3*2**(s+1)+1,3)
    b = adm3(2**(s+1)+1)
    if not (a or b): fails.append(s); print(s, factor(3*2**(s+1)+1), factor(2**(s+1)+1), flush=True)
print(fails)
