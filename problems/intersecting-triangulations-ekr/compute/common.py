import tri
def setup(N):
    D, T = tri.triangulations(N); n = len(T)
    pos = {m: k for k, m in enumerate(T)}
    perms = tri.dihedral_perms(N)
    vperms = [[pos[tri.apply(p, m)] for m in T] for p in perms]  # group acting on vertex indices
    orb = [-1]*n; reps = []
    for v in range(n):
        if orb[v] < 0:
            o = len(reps); reps.append(v)
            for g in vperms: orb[g[v]] = o
    # Kneser adjacency as python-int bitsets
    nb = [0]*n
    for i in range(n):
        Ti = T[i]; b = 0
        for j in range(n):
            if Ti & T[j] == 0: b |= 1 << j
        nb[i] = b
    return D, T, vperms, orb, reps, nb
