#!/bin/bash
# Maintainer reproduction of PR #2 on the VM. Sections print START with timestamps.
cd ~/pr2-review/kogaion || exit 1
sec(){ echo; echo "##### $1  $(date -u +%FT%TZ)"; }
sec "setup"
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/pip install -q python-sat sympy numpy 2>&1 | tail -1
mkdir -p tools; ln -sfn ~/pr2-review/tools/cadical tools/cadical; ln -sfn ~/pr2-review/tools/drat-trim tools/drat-trim
PY=$PWD/.venv/bin/python
C=$PWD/problems/binary-determinant-spectrum/compute
cd $C
cc -O3 -o gram src/gram.c -lm && cc -O3 -o decomp src/decomp.c && echo built
mkdir -p out logs out/dec739 out/sat739
sec "1-gram T=739"
SECONDS=0
for a in 0 1 2 3 4 5 6; do p=$(./pat.sh 12 $a); ./gram 12 739 $p 0 1 0 out/t12_739_$p.txt & done; wait
echo "gram wall ${SECONDS}s"; wc -l out/t12_739_*.txt
echo "sha256 glob-order:"; cat out/t12_739_*.txt | sha256sum
echo "sha256 a=0..6 order:"; for a in 0 1 2 3 4 5 6; do cat out/t12_739_$(./pat.sh 12 $a).txt; done | sha256sum
echo "sha256 grep -v '#' glob:"; cat out/t12_739_*.txt | grep -v '^#' | sha256sum
sec "1b-analyze"
$PY analyze.py 12 739 out/t12_739 out/t12_739_*.txt 2>&1 | tail -40
echo "nonconj:"; wc -l out/t12_739.nonconj.txt; sha256sum out/t12_739.nonconj.txt
awk '{print $1}' out/t12_739.nonconj.txt | sort -n | uniq -c | tr '\n' ';'; echo
sec "2-frame decomposition"
SECONDS=0
( cd out/dec739 && rm -f chunk_* && awk '{print > sprintf("chunk_%02d", (NR-1)%15)}' ../t12_739.nonconj.txt )
for c in out/dec739/chunk_??; do ./decomp 12 $c $c.dec & done; wait
echo "frame wall ${SECONDS}s"; cat out/dec739/chunk_??.dec | awk '{print $3}' | sort | uniq -c
sec "2b-SAT decomposition (pysat)"
SECONDS=0
( cd out/sat739 && rm -f chunk_* && awk '{print > sprintf("chunk_%d", (NR-1)%15)}' ../t12_739.nonconj.txt )
for i in $(seq 0 14); do $PY sat_decomp.py 12 out/sat739/chunk_$i out/sat739/chunk_$i.sat & done; wait
echo "sat wall ${SECONDS}s"; cat out/sat739/chunk_*.sat | awk '{print $3}' | sort | uniq -c
sec "6-witnesses"
$PY check_witnesses.py witnesses_fill.json witnesses_ge739.json 2>&1 | tail -5
sec "7-controls small orders"
for a in 0 1 2 3 4 5; do p=$(./pat.sh 10 $a); ./gram 10 103 $p 0 1 0 out/c10_103_$p.txt & done; wait
echo "n=10 T=103 values:"; cat out/c10_103_*.txt | grep -v '^#' | awk '{print $1}' | sort -n | uniq -c | tr '\n' ';'; echo
cat out/c10_103_*.txt | grep -v '^#' | awk '$1==132' > out/c10_132.txt; ./decomp 10 out/c10_132.txt out/c10_132.dec; echo "n=10 v=132:"; awk '{print $3}' out/c10_132.dec | sort | uniq -c
cat out/c10_103_*.txt | grep -v '^#' | awk '$1!=132' > out/c10_rest.txt; ./decomp 10 out/c10_rest.txt out/c10_rest.dec; echo "n=10 others:"; awk '{print $3}' out/c10_rest.dec | sort | uniq -c
for a in 0 1 2 3 4; do p=$(./pat.sh 8 $a); ./gram 8 19 $p 0 1 0 out/c8_19_$p.txt & done; wait
echo "n=8 T=19 values:"; cat out/c8_19_*.txt | grep -v '^#' | awk '{print $1}' | sort -n | uniq -c | tr '\n' ';'; echo
sec "3-V2 enumerator"
cd $C/../verification_compute/V2 && SECONDS=0 && sh run12.sh 739 7200 2>&1 | tail -30; echo "V2 wall ${SECONDS}s"; ls -la out/p_T739_a*.nc | awk '{print $5, $9}'
sec "5-myenum (maintainer enumerator)"
cd ~/pr2-review && cc -O3 -o myenum myenum.c -lm && SECONDS=0 && for a in 0 1 2 3 4 5 6; do ./myenum 12 739 $a my_739_a$a.txt > my_739_a$a.log 2>&1 & done; wait; echo "myenum wall ${SECONDS}s"; wc -l my_739_a*.txt; tail -2 my_739_a0.log
sec "5b-invariant comparison"
cat > ~/pr2-review/inv.py <<'PYEOF'
import sys, glob
n=12
def classes(G):
    E=[j for j in range(n) if G[0][j]%4==0]; a=min(len(E), n-len(E)); return a
def tr(G,k):
    import numpy as np
    M=np.array(G,dtype=object); P=M.copy()
    for _ in range(k-1): P=P.dot(M)
    return int(sum(P[i][i] for i in range(n)))
def inv_from_G(v,G): return (v, classes(G)) + tuple(tr(G,k) for k in range(2,9))
def load(files):
    S=set()
    for fn in files:
        for line in open(fn):
            if line.startswith('#') or not line.strip(): continue
            if '|' in line:
                p=list(map(int,line.split('|')[0].split())); S.add(tuple(p[:9])); continue
            p=list(map(int,line.split())); v=p[0]
            G=[[n if i==j else 0 for j in range(n)] for i in range(n)]; t=1
            for j in range(1,n):
                for i in range(j): G[i][j]=G[j][i]=p[t]; t+=1
            S.add(inv_from_G(v,G))
    return S
A=load(glob.glob(sys.argv[1])); B=load(glob.glob(sys.argv[2]))
va={x[0] for x in A}; vb={x[0] for x in B}
print(sys.argv[1], "classes", len(A), "values", len(va), "|", sys.argv[2], "classes", len(B), "values", len(vb))
print("A-B classes", len(A-B), "B-A classes", len(B-A), "values A-B", sorted(va-vb), "values B-A", sorted(vb-va))
for x in sorted(B-A)[:10]: print("  only in B:", x)
PYEOF
cd ~/pr2-review && $PY inv.py "$C/out/t12_739_*.txt" "$C/../verification_compute/V2/out/p_T739_a*.nc"
$PY inv.py "$C/out/t12_739_*.txt" "$HOME/pr2-review/my_739_a*.txt"
sec "4-DRAT 49 reps + controls"
cd $C/../verification_compute/V3 && SECONDS=0 && $PY runsat.py reps.jsonl my_reps.log.jsonl 15 2>&1 | tail -3; echo "drat reps wall ${SECONDS}s"
$PY -c "import json; L=[json.loads(l) for l in open('my_reps.log.jsonl')]; print('reps', len(L), 'rc20', sum(r['solver_rc']==20 for r in L), 'VERIFIED', sum(r.get('drat')=='VERIFIED' for r in L), 'other', [ (r['cid'], r['solver_rc'], r.get('drat')) for r in L if r.get('drat')!='VERIFIED'][:5])"
$PY partA.py ../.. 2>&1 | tail -4
timeout 900 $PY controls.py 2>&1 | tail -8
sec "4b-DRAT all 7455"
$PY - <<'PYEOF'
import json
n=12; out=open('all.jsonl','w'); k=0
for line in open('../../compute/out/t12_739.nonconj.txt'):
    p=list(map(int,line.split())); v=p[0]
    G=[[n if i==j else 0 for j in range(n)] for i in range(n)]; t=1
    for j in range(1,n):
        for i in range(j): G[i][j]=G[j][i]=p[t]; t+=1
    out.write(json.dumps({"cid":k,"v":v,"G":G,"members":[k]})+"\n"); k+=1
print("wrote", k)
PYEOF
SECONDS=0; timeout 3000 $PY runsat.py all.jsonl my_all.log.jsonl 15 > my_all.out 2>&1; echo "drat all wall ${SECONDS}s (rc $?)"
$PY -c "import json; L=[json.loads(l) for l in open('my_all.log.jsonl')]; print('done', len(L), 'rc20', sum(r['solver_rc']==20 for r in L), 'VERIFIED', sum(r.get('drat')=='VERIFIED' for r in L), 'non-verified', [(r['cid'], r['solver_rc'], r.get('drat')) for r in L if r.get('drat')!='VERIFIED'][:5])"
sec "ALL DONE"
