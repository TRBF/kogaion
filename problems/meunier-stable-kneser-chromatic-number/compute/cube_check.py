"""Independent check of a cube-and-conquer run directory (written separately from cube.py; no pysat):
 (1) parses base.cnf, checks every vertex variable block has its at-least-one clause (so splitting a vertex over
     all c colours is exhaustive);
 (2) walks the decision tree from the root: each node must be either UP-closed (re-verified here with a
     from-scratch unit propagation implementation), or a leaf recorded in leaves.jsonl with rc=20 and
     drat=VERIFIED and matching unit literals, or have all c children present;
 (3) reports the number of nodes of each type. usage: cube_check.py rundir"""
import sys, json, os
wd = sys.argv[1]
T = json.load(open(os.path.join(wd, "tree.json")))
c, split = T["c"], T["split"]
clauses = []
with open(os.path.join(wd, "base.cnf")) as f:
    hdr = f.readline().split(); nv = int(hdr[2])
    for line in f:
        lits = list(map(int, line.split()))
        assert lits[-1] == 0; clauses.append(lits[:-1])
assert len(clauses) == int(hdr[3])
cset = set(tuple(sorted(cl)) for cl in clauses)
var = lambda v, j: v * c + j + 1
for v in split:
    assert tuple(sorted(var(v, j) for j in range(c))) in cset, f"no ALO clause for split vertex {v}"
# watch-free simple UP (fine for these sizes)
occ = {}
for i, cl in enumerate(clauses):
    for l in cl: occ.setdefault(-l, []).append(i)   # clauses that may become unit/false when l is set true
def up_conflict(units):
    val = {}
    queue = []
    for u in units:
        if val.get(abs(u)) is not None and val[abs(u)] != (u > 0): return True
        val[abs(u)] = u > 0; queue.append(u)
    # also unit clauses of the base
    for cl in clauses:
        if len(cl) == 1:
            u = cl[0]
            if val.get(abs(u)) is not None and val[abs(u)] != (u > 0): return True
            if abs(u) not in val: val[abs(u)] = u > 0; queue.append(u)
    while queue:
        l = queue.pop()
        for i in occ.get(l, []):
            unassigned = None; sat = False; cnt = 0
            for x in clauses[i]:
                vx = val.get(abs(x))
                if vx is None: cnt += 1; unassigned = x
                elif vx == (x > 0): sat = True; break
            if sat: continue
            if cnt == 0: return True
            if cnt == 1:
                val[abs(unassigned)] = unassigned > 0; queue.append(unassigned)
    return False
leafrec = {}
for line in open(os.path.join(wd, "leaves.jsonl")):
    r = json.loads(line); leafrec[tuple(sorted(r["units"]))] = r
leaves = set(tuple(p) for p in T["leaves"]); upc = set(tuple(p) for p in T["up_closed"])
stats = {"up": 0, "leaf": 0, "internal": 0}
def walk(prefix):
    units = [var(v, j) for v, j in zip(split, prefix)]
    if prefix in upc:
        assert up_conflict(units), f"UP-closed node {prefix} not refuted by my UP"; stats["up"] += 1; return
    if prefix in leaves:
        r = leafrec.get(tuple(sorted(units)))
        assert r is not None and r["rc"] == 20 and r.get("drat") == "VERIFIED", f"leaf {prefix} not verified"
        stats["leaf"] += 1; return
    assert len(prefix) < len(split), f"node {prefix} at max depth but neither leaf nor closed"
    stats["internal"] += 1
    for j in range(c): walk(prefix + (j,))
walk(())
print(f"{wd}: tree complete and all leaves verified. {stats}")
