"""Cube-and-conquer for 'KG_s(n,k) has no c-colouring' (c = n-sk+s-1) with DRAT verification of every leaf.
Base CNF = encode.py (clique fixing + precedence [+ lemma options]); written ONCE by the main process.
Decision tree over d split vertices: children of a node = all c colours of the next split vertex (complete,
because every vertex has an at-least-one-colour clause). Nodes whose unit assumptions already yield a
unit-propagation conflict are closed (recorded, re-checked independently by cube_check.py); other nodes are
expanded to depth d. Each leaf: base + unit clauses -> CaDiCaL (binary DRAT) -> drat-trim; proof deleted after.
usage: cube.py s k n d workers timeout_per_leaf [opts...]"""
import sys, os, subprocess, time, json, multiprocessing as mp
R = "/data/code/conjecturesgobrr/tools"
G = {}

def run_leaf(idx):
    wd, base, units, T = G["wd"], G["base"], G["leafunits"][idx], G["T"]
    leafcnf = os.path.join(wd, f"leaf{idx}.cnf"); proof = os.path.join(wd, f"leaf{idx}.drat")
    with open(base) as fb: head = fb.readline(); body = fb.read()
    nv, nc = map(int, head.split()[2:4])
    with open(leafcnf, "w") as f:
        f.write(f"p cnf {nv} {nc + len(units)}\n"); f.write(body)
        for u in units: f.write(f"{u} 0\n")
    t0 = time.time()
    r = subprocess.run(["timeout", str(T), f"{R}/cadical/build/cadical", "-q", leafcnf, proof], capture_output=True, text=True)
    res = {"leaf": idx, "units": units, "rc": r.returncode, "solve_s": round(time.time() - t0, 2)}
    if r.returncode == 20:
        t1 = time.time()
        q = subprocess.run(["timeout", str(3 * T), f"{R}/drat-trim/drat-trim", leafcnf, proof, "-t", str(3 * T)], capture_output=True, text=True)
        res["drat"] = "VERIFIED" if "s VERIFIED" in q.stdout else "FAIL"
        res["drat_s"] = round(time.time() - t1, 2)
    elif r.returncode == 10:
        res["model"] = r.stdout[-500000:]
    for p in (leafcnf, proof):
        if os.path.exists(p): os.remove(p)
    return res

def main():
    from encode import encode
    from kg import build
    from pysat.solvers import Cadical195
    s, k, n, d, W, T = map(int, sys.argv[1:7]); opts = sys.argv[7:]
    c = n - s * k + s - 1
    hallR = max([int(o[4:]) for o in opts if o.startswith("hall")] or [0])
    nostar = "nostar" in opts
    nv, cls, info, V = encode(s, k, n, c, sb=True, nostar=nostar, hallR=hallR, check=False)
    tag = f"cube_s{s}_k{k}_n{n}_c{c}_d{d}" + ("_" + "_".join(opts) if opts else "")
    wd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs", tag); os.makedirs(wd, exist_ok=True)
    base = os.path.join(wd, "base.cnf")
    with open(base, "w") as f:
        f.write(f"p cnf {nv} {len(cls)}\n")
        for cl in cls: f.write(" ".join(map(str, cl)) + " 0\n")
    clq = set(tuple(x) for x in info["clique"]); N = info["N"]
    _, masks, E, adj = build(n, k, s, check=False)
    cand = sorted((v for v in range(N) if tuple(sorted(V[v])) not in clq), key=lambda v: -len(adj[v]))
    split = cand[:d]
    var = lambda v, j: v * c + j + 1
    S = Cadical195(bootstrap_with=cls)
    leaves, up_closed = [], []
    def expand(prefix):
        units = [var(v, j) for v, j in zip(split, prefix)]
        ok, _ = S.propagate(assumptions=units)
        if not ok: up_closed.append(prefix); return
        if len(prefix) == d: leaves.append(prefix); return
        for j in range(c): expand(prefix + (j,))
    expand(()); S.delete()
    leafunits = [[var(v, j) for v, j in zip(split, p)] for p in leaves]
    json.dump({"s": s, "k": k, "n": n, "c": c, "opts": opts, "split": split, "split_sets": [sorted(V[v]) for v in split],
               "up_closed": up_closed, "leaves": leaves}, open(os.path.join(wd, "tree.json"), "w"))
    print(f"{tag}: vertices={N} vars={nv} clauses={len(cls)} split={[sorted(V[v]) for v in split]} leaves={len(leaves)} UP-closed={len(up_closed)}", flush=True)
    G.update(wd=wd, base=base, leafunits=leafunits, T=T)
    ctx = mp.get_context("fork")
    t0 = time.time(); out = []
    with ctx.Pool(W) as p, open(os.path.join(wd, "leaves.jsonl"), "w") as lf:
        for res in p.imap_unordered(run_leaf, range(len(leafunits))):
            out.append(res); lf.write(json.dumps({a: b for a, b in res.items() if a != 'model'}) + "\n"); lf.flush()
            if res["rc"] == 10:
                open(os.path.join(wd, f"SAT_leaf{res['leaf']}.txt"), "w").write(res["model"]); print("SAT LEAF FOUND", res["leaf"], flush=True)
    ok = all(r["rc"] == 20 and r.get("drat") == "VERIFIED" for r in out)
    print(f"{tag}: all {len(out)} leaves UNSAT+DRAT-verified = {ok}; max leaf solve {max(r['solve_s'] for r in out)}s; "
          f"sum solve {sum(r['solve_s'] for r in out):.0f}s; sum drat {sum(r.get('drat_s', 0) for r in out):.0f}s; wall {time.time()-t0:.0f}s; "
          f"rc counts {dict((x, sum(1 for r in out if r['rc']==x)) for x in set(r['rc'] for r in out))}", flush=True)

if __name__ == "__main__":
    main()
