"""Test KC on all connected simple class-2 cubic graphs with n vertices (geng). Usage: kc_small.py n"""
import sys, subprocess, itertools, networkx as nx
from kc_lib import *
import os; GENG=os.environ.get('GENG','geng')
n=int(sys.argv[1])
out=subprocess.run([GENG,'-cq','-d3','-D3',str(n)],capture_output=True).stdout.split()
ncl2=0; npairs=0; fails=[]
for g6 in out:
    G=nx.from_graph6_bytes(g6)
    if next(colourings(G,set()),None) is not None: continue
    ncl2+=1
    for x,y in itertools.combinations(range(n),2):
        if next(colourings(G,{x,y}),None) is None: continue
        npairs+=1
        cov,nr=kc_cover(G,x,y)
        if len(cov)<n: fails.append((g6.decode(),x,y,sorted(set(G)-cov)))
print('n',n,'class2',ncl2,'colourable pairs',npairs,'KC failures',len(fails)); print(fails[:10])
