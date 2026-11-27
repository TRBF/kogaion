import sys,subprocess
from sympy import factorint
mode=sys.argv[1]
q=2305843009213693951  # 2^61-1 prime; values small enough? print residues symmetric
for n in range(4,int(sys.argv[2])+1):
    m=n-1; cap=n-2
    row=[]
    for k in range(m):
        ts=[cap]*m; ts[k]=0
        v=int(subprocess.check_output(['./coeffmod',mode,str(n),str(q)]+[str(x) for x in ts]))
        if v>q//2: v-=q
        row.append(v)
    print(n,row,flush=True)
