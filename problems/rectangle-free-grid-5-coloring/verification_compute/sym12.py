G=[l for l in open('../compute/solutions/grid_12x36.txt').read().split('\n') if l]
row0='310242343100144121103433130241420220'
assert G[0]==row0
sig={0:1,1:2,2:3,3:0,4:4}
def colshift(j): b,t=divmod(j,12); return 12*b+(t+1)%12
# invariance: colour(i+1, g(j)) == sigma(colour(i,j)) for all i,j (indices mod 12)
inv=all(int(G[(i+1)%12][colshift(j)])==sig[int(G[i][j])] for i in range(12) for j in range(36))
# regenerate forward from row0 by iterating g
H=[list(map(int,row0))]
for i in range(11):
    nr=[None]*36
    for j in range(36): nr[colshift(j)]=sig[H[-1][j]]
    H.append(nr)
regen=all(''.join(map(str,H[i]))==G[i] for i in range(12))
print('invariant under g:',inv,' regenerated from row0:',regen)
from collections import Counter
print('row colour counts',[sorted(Counter(r).values(),reverse=True) for r in G][:3])
print('col colour counts',set(tuple(sorted(Counter(G[i][j] for i in range(12)).values(),reverse=True)) for j in range(36)))
