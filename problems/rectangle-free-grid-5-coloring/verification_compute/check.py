import sys, itertools
def load(p):
    raw=open(p).read()
    lines=[l for l in raw.split('\n') if l!='']
    return lines, raw
for name,(R,C) in [('11x36',(11,36)),('11x37',(11,37)),('11x38',(11,38)),('12x36',(12,36))]:
    lines,raw=load(f'../compute/solutions/grid_{name}.txt')
    assert all(set(l)<=set('01234') for l in lines), 'bad chars'
    assert len(lines)==R and all(len(l)==C for l in lines), (len(lines),[len(l) for l in lines])
    # method A: brute force over all 4-tuples
    bad=0
    for r1,r2 in itertools.combinations(range(R),2):
        for c1,c2 in itertools.combinations(range(C),2):
            if lines[r1][c1]==lines[r1][c2]==lines[r2][c1]==lines[r2][c2]: bad+=1
    # method B: per colour, row-pair coverage counts via bitmasks
    badB=0; slots=0
    for k in '01234':
        masks=[sum(1<<j for j in range(C) if lines[i][j]==k) for i in range(R)]
        for a,b in itertools.combinations(range(R),2):
            x=bin(masks[a]&masks[b]).count('1'); badB+= x>1; slots+=x
    # method C: transpose: column pairs
    badC=0
    for k in '01234':
        cm=[sum(1<<i for i in range(R) if lines[i][j]==k) for j in range(C)]
        for a,b in itertools.combinations(range(C),2):
            badC+= bin(cm[a]&cm[b]).count('1')>1
    cols=sorted(set(raw)-{'\n'})
    print(name, 'dims ok', 'colours used', cols, 'rects', bad, badB, badC, 'rowpair-colour slots used', slots,'/',5*R*(R-1)//2)
