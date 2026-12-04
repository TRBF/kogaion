import json
lab={}
for l in open('compute/results/snarks_28.jsonl'):
    r=json.loads(l); lab[r['g6']]=r
mine=[]
for f in ('cover_28.jsonl','cover_28a.jsonl','cover_28b.jsonl'):
    for l in open('verification/V1/'+f):
        mine.append(json.loads(l))
idx=sorted(r['idx'] for r in mine)
print('graphs',len(mine),'indices',idx==list(range(33)))
ok=[r for r in mine if r['complete_witnessed'] and r['bad_nonempty']==0]
print('Bad={empty} witnessed',len(ok))
for r in mine:
    if not (r['complete_witnessed'] and r['bad_nonempty']==0): print('FAIL',r['idx'],r.get('bad_all')[:10])
labbic=set(g for g,r in lab.items() if r.get('bicritical'))
hog=set(l.strip() for l in open('compute/data_hog/4_vertex_critical_snarks.28.g6') if l.strip())
mineset=set(r['g6'] for r in mine)
print('lab bicritical',len(labbic),'== my set',labbic==mineset,'== HoG list',hog==mineset)
agree=0
for r in mine:
    L=lab[r['g6']]
    labbad=len(L['Bad']) if 'Bad' in L else None
    a=L.get('Z22',{}).get('almost_connected'), L.get('Z4',{}).get('almost_connected')
    agree+= (labbad==1 and a==(True,True) and L['Z22']['n_nonadmissible']==1 and L['Z4']['n_nonadmissible']==1)
print('lab Bad=={empty} and almost_connected both groups:',agree,'/',len(mine))
