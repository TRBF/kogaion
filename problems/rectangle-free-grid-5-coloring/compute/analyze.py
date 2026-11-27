import sys, collections
from math import comb
rows=[l.strip() for l in open(sys.argv[1]) if l.strip()]; n=len(rows); m=len(rows[0])
cols=[''.join(r[j] for r in rows) for j in range(m)]
types=collections.Counter(tuple(sorted(collections.Counter(c).values(),reverse=True)) for c in cols)
tot=sum(sum(comb(v,2) for v in collections.Counter(c).values()) for c in cols)
print(n,m,'column types',dict(types),'pair cost',tot,'of',5*comb(n,2))
rt=collections.Counter(tuple(sorted(collections.Counter(r).values(),reverse=True)) for r in rows)
print('row types',dict(rt))
