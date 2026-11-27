# For each existing r=3 witness, count components of every 2-union M_a ∪ M_b
import ast,itertools,sys,collections
W='../litcheck_r3_witnesses/'
for d in range(5,11):
    col=dict(ast.literal_eval(open(W+f'q{d}.txt').read()))
    N=1<<d
    adj={u:{} for u in range(N)}
    for (a,b),c in col.items(): adj[a][c]=b; adj[b][c]=a
    hist=collections.Counter(); mx=0; dirmix=[]
    for a,b in itertools.combinations(range(d),2):
        seen=[False]*N; nc=0
        for s in range(N):
            if seen[s]: continue
            nc+=1; x=s
            # walk the cycle
            st=[s]; seen[s]=True
            while st:
                x=st.pop()
                for c in (a,b):
                    y=adj[x][c]
                    if not seen[y]: seen[y]=True; st.append(y)
        hist[nc]+=1
    # how many directions does each colour class use?
    dirs=[len({(a^b).bit_length()-1 for (a,b),c in col.items() if c==cc}) for cc in range(d)]
    print(f"d={d}: #components of 2-unions -> histogram {dict(sorted(hist.items()))}; directions used per colour {dirs}")
