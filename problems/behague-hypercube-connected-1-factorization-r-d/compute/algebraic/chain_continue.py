import sys
from doubling import double, write, check, find_S
n=int(sys.argv[1]); top=int(sys.argv[2])
L=open(f'dbl_q{n}.txt').read().split('\n'); col=[list(map(int,l.split())) for l in L[1:] if l.strip()]
while n<top:
    S=find_S(col,n,1,200000)
    if S is None: print('no S at',n); break
    print('n',n,'|S|',len(S),flush=True)
    col=double(col,n,S); n+=1
    write(col,n,f'dbl_q{n}.txt')
    with open(f'dbl_S{n-1}.txt','w') as f: f.write('\n'.join(f'{x} {i}' for x,i in S))
    print('  Q_%d bad triples:'%n, check(col,n), flush=True)
