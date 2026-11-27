import ast,itertools,sys
for f in sys.argv[1:]:
    col=dict(ast.literal_eval(open(f).read()))
    d=max(col.values())+1; N=1<<d
    assert set(col)=={(min(u,u^(1<<i)),max(u,u^(1<<i))) for u in range(N) for i in range(d)}
    for c in range(d):
        vs=sorted(v for e,cc in col.items() if cc==c for v in e); assert vs==list(range(N))
    adjc={u:{} for u in range(N)}
    for (a,b),c in col.items(): adjc[a][c]=b; adjc[b][c]=a
    bad=0
    for t in itertools.combinations(range(d),3):
        seen={0};st=[0]
        while st:
            x=st.pop()
            for c in t:
                y=adjc[x][c]
                if y not in seen: seen.add(y);st.append(y)
        bad+= len(seen)!=N
    print(f,"d=",d,"1-factorization OK; disconnected triples:",bad)
