"""Independent (solver-free) checker that a finite set of precedence facts plus forbidden
monotone 4-APs admits no linear order.  Mini-DPLL on the relation 'x before y' with
transitive closure; prints a human-readable case tree.  usage: handproof.py <core.log>"""
import sys, ast, itertools
txt=open(sys.argv[1]).read()
aps=ast.literal_eval(txt.split('APs:')[1].split('\n')[0].strip())
lags=ast.literal_eval(txt.split('lag facts (y before x):')[1].split('\n')[0].strip())
def close(rel):
    rel=set(rel); changed=True
    while changed:
        changed=False
        for (a,b) in list(rel):
            for (c,d) in list(rel):
                if b==c and (a,d) not in rel: rel.add((a,d)); changed=True
    return rel
def contra(rel): return any((b,a) in rel for (a,b) in rel) or any(a==b for a,b in rel)
chains=[]
for t in aps:
    chains.append([(t[0],t[1]),(t[1],t[2]),(t[2],t[3])])
    chains.append([(t[3],t[2]),(t[2],t[1]),(t[1],t[0])])
def findcycle(base):
    import collections
    adj=collections.defaultdict(list)
    for a,b in base: adj[a].append(b)
    for st in list(adj):
        prev={st:None}; q=collections.deque([st])
        while q:
            u=q.popleft()
            for v in adj[u]:
                if v==st:
                    path=[u]; 
                    while prev[path[-1]] is not None: path.append(prev[path[-1]])
                    path=path[::-1]; return ' < '.join(map(str,path+[st]))
                if v not in prev: prev[v]=u; q.append(v)
    return '?'
def propagate(rel,log):
    rel0=set(rel)
    while True:
        rel=close(rel)
        if contra(rel):
            log.append('cycle: '+findcycle(rel0)); return rel,False
        new=None
        for ch in chains:
            held=[e in rel for e in ch]
            if all(held):
                log.append('monotone 4-AP realised: '+' < '.join([str(ch[0][0])]+[str(e[1]) for e in ch])); return rel,False
            if sum(held)==2:
                e=ch[held.index(False)]
                if (e[1],e[0]) not in rel: new=((e[1],e[0]),ch); break
        if new is None: return rel,True
        log.append(f"forced {new[0][0]}<{new[0][1]} by chain {[f'{a}<{b}' for a,b in new[1]]}")
        rel=rel|{new[0]}; rel0=rel0|{new[0]}
count=[0]
def solve(rel,depth):
    log=[]; rel,ok=propagate(rel,log)
    for l in log: print('  '*depth+l)
    if not ok:
        print('  '*depth+'=> contradiction'); count[0]+=1; return False
    # branch on an undecided pair from a chain with one relation held
    for ch in chains:
        held=[e in rel for e in ch]
        if sum(held)==1 and all(((e[1],e[0]) not in rel) for e in ch):
            e=next(e for e,h in zip(ch,held) if not h)
            for choice in (e,(e[1],e[0])):
                print('  '*depth+f"case {choice[0]}<{choice[1]}:")
                if solve(rel|{choice},depth+1): return True
            return False
    for ch in chains:
        if all(((e[1],e[0]) not in rel) for e in ch) and sum(e in rel for e in ch)==0:
            e=ch[0]
            for choice in (e,(e[1],e[0])):
                print('  '*depth+f"case {choice[0]}<{choice[1]}:")
                if solve(rel|{choice},depth+1): return True
            return False
    print('  '*depth+'NO CONTRADICTION (consistent leaf)'); return True
print('facts:',lags); print('APs:',aps)
r=solve(set(lags),0)
print('RESULT:', 'consistent' if r else f'refuted ({count[0]} leaves)')
