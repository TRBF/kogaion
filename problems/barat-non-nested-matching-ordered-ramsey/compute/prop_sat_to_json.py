"""Parse nnprop SAT output (BLUE i-j ... line) to colouring JSON: blue edges listed, all other edges red."""
import sys, json
n, m, res, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
for line in open(res):
    if line.startswith('BLUE'):
        blue = sorted([list(map(int, t.split('-'))) for t in line.split()[1:]])
json.dump({'n': n, 'm': m, 'colouring_blue_edges': blue, 'note': 'edges of K_m on 1..m; listed edges blue, all others red'}, open(out, 'w'))
print('wrote', out, len(blue), 'blue edges')
