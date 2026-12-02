"""Independent verifier for KC counterexamples (no colouring-extension lemma, no networkx).
Z2^2 = {0,1,2,3} with XOR. Enumerates ALL f: E -> {1,2,3} with boundary b = c(1_x+1_y), every c in {1,2,3},
by plain backtracking with vertex-closing checks, and computes for each d not in {0,c}
the component of x in {e : f(e) != d}. Also decides admissibility of 3-supports {x,y,z} (values 1,2,3).
Usage: verify_kc_cex.py cex.json   (list of {"graph6":..., "x":..,"y":..,"z":[..]})"""
import sys, json

def parse_g6(s):
    s = s.strip().encode() if isinstance(s, str) else s.strip()
    n = s[0] - 63; bits = []
    for ch in s[1:]:
        v = ch - 63
        bits += [(v >> (5 - k)) & 1 for k in range(6)]
    E = []; k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]: E.append((i, j))
            k += 1
    return n, E

def realizations(n, E, b):
    inc = [[] for _ in range(n)]
    for i, (u, v) in enumerate(E):
        inc[u].append(i); inc[v].append(i)
    last = {}
    for p, (u, v) in enumerate(E):
        last[u] = p; last[v] = p
    closing = [[] for _ in E]
    for v, p in last.items(): closing[p].append(v)
    f = [0] * len(E)
    def rec(p):
        if p == len(E):
            yield list(f); return
        for c in (1, 2, 3):
            f[p] = c
            ok = True
            for v in closing[p]:
                s = 0
                for j in inc[v]: s ^= f[j]
                if s != b[v]: ok = False; break
            if ok: yield from rec(p + 1)
        f[p] = 0
    yield from rec(0)

def comp(n, E, f, x, d):
    nb = [[] for _ in range(n)]
    for i, (u, v) in enumerate(E):
        if f[i] != d: nb[u].append(v); nb[v].append(u)
    s = {x}; st = [x]
    while st:
        a = st.pop()
        for u in nb[a]:
            if u not in s: s.add(u); st.append(u)
    return s

def main():
    data = json.load(open(sys.argv[1]))
    for rec_ in data:
        n, E = parse_g6(rec_['graph6']); x, y = rec_['x'], rec_['y']
        cover = set(); nreal = 0
        for c in (1, 2, 3):
            b = [0] * n; b[x] = c; b[y] = c
            for f in realizations(n, E, b):
                nreal += 1
                for d in (1, 2, 3):
                    if d != c: cover |= comp(n, E, f, x, d)
        miss = sorted(set(range(n)) - cover)
        out = {'graph6': rec_['graph6'], 'x': x, 'y': y, 'realizations_all_c': nreal, 'missing': miss,
               'claimed_missing': rec_['z'], 'agree': miss == sorted(rec_['z'])}
        # 3-support admissibility for each missing z (Lemma 4: value independent; test one assignment)
        adm = {}
        for z in miss:
            if z in (x, y): continue
            b = [0] * n; b[x] = 1; b[y] = 2; b[z] = 3
            adm[z] = next(realizations(n, E, b), None) is not None
        out['3support_admissible'] = adm
        print(json.dumps(out), flush=True)

if __name__ == "__main__": main()
