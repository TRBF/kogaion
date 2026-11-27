#!/usr/bin/env python3
"""Generate the kernel-checked certificate modules CertK{d}.lean and the native_decide module."""
import sys
LEANDIR = '/data/code/conjecturesgobrr/lean/OpenProblems/OpenProblems/HypercubeFactorization'
CHUNK = int(sys.argv[1]) if len(sys.argv) > 1 else 400   # target triples per kernel theorem

import re
def base_m(d):
    return int(re.search(r"m := (\d+)", open(f"{LEANDIR}/Data{d}.lean").read()).group(1))

def units(d):
    """Split the triples s1 < s2 < s3 < d into kernel theorems of ~CHUNK triples each
    (smaller for larger bases, to bound the kernel's memory).  A unit is ('R', lo, n): all
    s3 in [lo, lo+n); or ('P', s3, lo, n): s3 fixed, s2 in [lo, lo+n)."""
    CHUNK = {3: 400, 4: 400, 5: 200, 6: 60, 7: 25}.get(base_m(d), 10)
    res, lo, acc = [], 0, 0
    for s3 in range(d):
        t = s3 * (s3 - 1) // 2
        if t > CHUNK:
            if acc > 0:
                res.append(('R', lo, s3 - lo)); acc = 0
            plo, pacc = 0, 0
            for s2 in range(s3):
                pacc += s2
                if pacc >= CHUNK or s2 == s3 - 1:
                    res.append(('P', s3, plo, s2 + 1 - plo)); plo = s2 + 1; pacc = 0
            lo = s3 + 1
        else:
            acc += t
            if acc >= CHUNK or s3 == d - 1:
                res.append(('R', lo, s3 + 1 - lo)); lo = s3 + 1; acc = 0
    return res

def certk(d):
    L = [f"import OpenProblems.HypercubeFactorization.Data{d}",
         "import OpenProblems.HypercubeFactorization.Construction", "",
         f"/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = {d}`. -/", "",
         "namespace HypercubeFactorization", "",
         "set_option maxRecDepth 1000000", "set_option maxHeartbeats 0", "",
         f"theorem global{d} : checkGlobal data{d} = true := by decide +kernel", ""]
    us = units(d)
    for k, u in enumerate(us):
        if u[0] == 'R':
            L.append(f"theorem chunk{d}_{k} : checkRange data{d} {u[1]} {u[2]} = true := by decide +kernel")
        else:
            L.append(f"theorem chunk{d}_{k} : allR (checkPair data{d} {u[1]}) {u[2]} {u[3]} = true := by decide +kernel")
    expr = f"(checkRange_zero data{d})"
    k = 0
    while k < len(us):
        u = us[k]
        if u[0] == 'R':
            expr = f"(checkRange_append {expr} chunk{d}_{k})"; k += 1
        else:
            s3 = u[1]; pe = f"chunk{d}_{k}"; k += 1
            while k < len(us) and us[k][0] == 'P' and us[k][1] == s3:
                pe = f"(allR_append {pe} chunk{d}_{k})"; k += 1
            expr = f"(checkRange_append {expr} (checkRange_one (D := data{d}) (s3 := {s3}) {pe}))"
    L += ["", f"theorem all{d} : checkRange data{d} 0 {d} = true := {expr}", "",
          f"/-- `Q_{d}` has a 1-factorization in which every union of 3 distinct factors is connected"
          f" (kernel-checked). -/",
          f"theorem goodR{d} : GoodR {d} 3 := goodR_of_checkRange global{d} all{d}", "",
          "end HypercubeFactorization", ""]
    open(f"{LEANDIR}/CertK{d}.lean", "w").write("\n".join(L))

def native(ds):
    L = [f"import OpenProblems.HypercubeFactorization.Data{d}" for d in ds]
    L += ["import OpenProblems.HypercubeFactorization.Construction", "",
          "/-! **Uses `native_decide`** (trusts the Lean compiler: axiom `Lean.ofReduceBool`).",
          "The same Boolean checks as the kernel-checked `CertK*` modules, evaluated by compiled code. -/", "",
          "namespace HypercubeFactorization", ""]
    for d in ds:
        L.append(f"theorem native{d} : (checkGlobal data{d} && checkRange data{d} 0 {d}) = true := by native_decide")
        L.append(f"theorem goodR{d}_native : GoodR {d} 3 := by\n  have h := native{d}\n  rw [Bool.and_eq_true] at h\n  exact goodR_of_checkRange h.1 h.2")
    L += ["", "end HypercubeFactorization", ""]
    open(f"{LEANDIR}/NativeCerts.lean", "w").write("\n".join(L))

if __name__ == '__main__':
    for d in range(3, 55):
        certk(d)
    native(list(range(3, 55)))
    for d in (12, 24, 32):
        print(d, len(units(d)), units(d)[:8])
