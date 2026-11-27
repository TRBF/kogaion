import random, time
from nn import *
random.seed(7); t=time.time(); cnt=0
for trial in range(20000):
    m = random.randint(4, 16); n = random.randint(2, 6); p = random.random()
    adj = [set() for _ in range(m+2)]
    for i in range(1,m+1):
        for j in range(i+1,m+1):
            if random.random()<p: adj[i].add(j); adj[j].add(i)
    a = find_nn_matching(m,n,adj); b = find_nn_matching_c(m,n,adj)
    assert (a is None) == (b is None)
    if b: assert len(b)==n and is_nonnested_matching(b) and all(j in adj[i] for i,j in b)
    cnt += 1
print('ok', cnt, time.time()-t)
