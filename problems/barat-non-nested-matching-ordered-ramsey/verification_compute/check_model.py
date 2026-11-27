import sys
from nncheck import max_nn
n, m, f = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
lits = [int(x) for l in open(f) if l.startswith('v') for x in l.split()[1:]]
val = {abs(x): x > 0 for x in lits if x}
col = {}; k = 1
for i in range(1, m+1):
    for j in range(i+1, m+1): col[(i, j)] = int(val[k]); k += 1
print(f, 'max red NN', max_nn(m, col, 0, n), 'max blue NN', max_nn(m, col, 1, n), '(need both <', n, ')')
