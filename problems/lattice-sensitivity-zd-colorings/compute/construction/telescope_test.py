"""Test the telescoping identity: multilinear coefficient c_T of g(y)=C(sum_i y_i k_i e_i)
equals prod_{i in T} sgn(k_i) * sum over unit cells z in the box of d_T C(z) (unit mixed differences).
Random colourings, random signed k_i (k_i != 0)."""
import itertools, numpy as np
rng = np.random.default_rng(1)
L = 5  # coordinates in [-L, L]
for trial in range(300):
    d = int(rng.integers(1, 5))
    A = rng.integers(0, 2, size=(2 * L + 1,) * d)
    C = lambda x: int(A[tuple(np.array(x) + L)])
    k = [int(rng.choice([-1, 1]) * rng.integers(1, L + 1)) for _ in range(d)]
    for T in itertools.chain.from_iterable(itertools.combinations(range(d), m) for m in range(1, d + 1)):
        coef = 0
        for U in itertools.chain.from_iterable(itertools.combinations(T, m) for m in range(len(T) + 1)):
            x = [0] * d
            for i in U: x[i] = k[i]
            coef += (-1) ** (len(T) - len(U)) * C(x)
        # unit cells
        ranges = [range(0, k[i]) if k[i] > 0 else range(k[i], 0) for i in T]
        sgn = int(np.prod([np.sign(k[i]) for i in T]))
        tot = 0
        for z in itertools.product(*ranges):
            base = [0] * d
            for i, zi in zip(T, z): base[i] = zi
            for eps in itertools.product((0, 1), repeat=len(T)):
                x = list(base)
                for i, e in zip(T, eps): x[i] += e
                tot += (-1) ** (len(T) - sum(eps)) * C(x)
        assert coef == sgn * tot, (d, k, T, coef, tot)
print('telescoping identity verified on 300 random instances')
