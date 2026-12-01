"""Resumable: solve each class representative with CaDiCaL (DRAT proof) and check with drat-trim.
usage: runsat.py reps.jsonl log.jsonl nproc"""
import json, sys, os, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from enc import encode
HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(HERE, "../../../../tools/cadical/build/cadical")
DT = os.path.join(HERE, "../../../../tools/drat-trim/drat-trim")
reps = [json.loads(l) for l in open(sys.argv[1])]
logf = sys.argv[2]; nproc = int(sys.argv[3])
done = set()
if os.path.exists(logf):
    done = {json.loads(l)["cid"] for l in open(logf)}
def work(r):
    cid = r["cid"]; G = r["G"]; n = 12
    F, x = encode(G)
    cnf = os.path.join(HERE, "w_%d.cnf" % cid); prf = os.path.join(HERE, "w_%d.drat" % cid)
    open(cnf, "w").write(F.dimacs())
    t0 = time.time()
    try:
        p = subprocess.run([CAD, "-q", "-t", "3000", cnf, prf], capture_output=True, text=True, timeout=3200)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        rc = "timeout"
    ts = time.time() - t0
    rec = {"cid": cid, "v": r["v"], "nmembers": len(r["members"]), "nvars": F.nv, "nclauses": len(F.cl),
           "solver_rc": rc, "solve_s": round(ts, 2)}
    if os.path.exists(prf): rec["proof_bytes"] = os.path.getsize(prf)
    if rc == 20:
        t1 = time.time()
        try:
            q = subprocess.run([DT, cnf, prf, "-t", "6000", "-w"], capture_output=True, text=True, timeout=6200)
            out = q.stdout
        except subprocess.TimeoutExpired:
            out = "drat-trim timeout"
        rec["drat_s"] = round(time.time() - t1, 2)
        rec["drat"] = "VERIFIED" if "s VERIFIED" in out else "NOT_VERIFIED"
        rec["drat_tail"] = [l for l in out.splitlines() if l.startswith("c") and ("lemmas" in l or "core" in l)][-3:]
    elif rc == 10:
        rec["SAT_output"] = p.stdout[-20000:]
    for f in (cnf, prf):
        if os.path.exists(f): os.remove(f)
    return rec
todo = [r for r in reps if r["cid"] not in done]
print("todo", len(todo), flush=True)
with ThreadPoolExecutor(nproc) as ex:
    for rec in ex.map(work, todo):
        with open(logf, "a") as f: f.write(json.dumps(rec) + "\n")
        print(rec["cid"], rec["v"], rec["solver_rc"], rec["solve_s"], rec.get("drat"), rec.get("drat_s"), rec.get("proof_bytes"), flush=True)
