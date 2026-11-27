import json, random, sys
from nncheck import max_nn, brute_max
random.seed(7)
# cap test
for t in range(1500):
    m = random.randint(2, 9); p = random.random()
    col = {(i, j): int(random.random() < p) for i in range(1, m+1) for j in range(i+1, m+1)}
    for c in (0, 1):
        b = brute_max(m, col, c)
        for cap in range(0, m//2 + 1):
            assert max_nn(m, col, c, cap) == min(cap, b)
print('cap test OK')
base = '../compute/certificates/'
for n in range(2, 9):
    m = 3*n - 2
    d = json.load(open(base + f'colouring_n{n}_m{m}.json'))
    assert d['n'] == n and d['m'] == m
    blue = set(map(tuple, d['colouring_blue_edges']))
    assert all(1 <= i < j <= m for i, j in blue)
    col = {(i, j): int((i, j) in blue) for i in range(1, m+1) for j in range(i+1, m+1)}
    r, b = max_nn(m, col, 0, n), max_nn(m, col, 1, n)
    print(f'cert n={n} m={m}: max red NN={r}, max blue NN={b} ->', 'OK' if max(r, b) < n else 'FAIL')
    # compare with family formula
    A = range(1, n); B = range(n, 2*n)
    red = {(i, j) for i in A for j in A if i < j} | {(i, j) for i in A for j in B} | {(1, m)}
    fam = {(i, j): int((i, j) not in red) for i in range(1, m+1) for j in range(i+1, m+1)}
    print('   cert equals family formula:', fam == col)
for n in range(2, 10):
    m = 3*n - 2
    A = range(1, n); B = range(n, 2*n)
    for extra in (0, 1):
        red = {(i, j) for i in A for j in A if i < j} | {(i, j) for i in A for j in B}
        if extra: red.add((1, m))
        col = {(i, j): int((i, j) not in red) for i in range(1, m+1) for j in range(i+1, m+1)}
        r, b = max_nn(m, col, 0, n), max_nn(m, col, 1, n)
        print(f'family n={n} m={m} (1,m) {"red" if extra else "blue"}: red={r} blue={b}', 'OK' if max(r,b) < n else 'FAIL')
