import json, glob, collections, sys
rows = {}
for f in sorted(glob.glob('runs/n*_*of*.json')):
    d = json.load(open(f)); n = d['n']
    R = rows.setdefault(n, dict(N=0, secs=0.0, counts=collections.Counter(), unsat=[], maxcf={'bridged': 0, 'bridgeless': 0}))
    R['N'] += d['N']; R['secs'] += d['secs']; R['counts'].update(d['counts']); R['unsat'] += d['unsat']
    for k, v in d['conflict_hist'].items():
        b, cf = eval(k); key = 'bridged' if b else 'bridgeless'
        R['maxcf'][key] = max(R['maxcf'][key], cf)
print("| n | #G | bridgeless: 6 / 7+ | bridged: 6 / 7+ | bipartite: 6/7+ | bridgeless claw-free: 6/7+ | max CDCL conflicts (bridgeless/bridged) | cpu-s |")
print("|---|---|---|---|---|---|---|---|")
for n in sorted(rows):
    R = rows[n]; c = R['counts']
    def tot(pred, res):
        return sum(v for k, v in c.items() if pred(k.split('|')) and k.split('|')[3] == res)
    bl = lambda t: t[0] == 'bridgeless'; br = lambda t: t[0] == 'bridged'
    bp = lambda t: t[1] == 'bip'; cfb = lambda t: t[0] == 'bridgeless' and t[2] == 'clawfree'
    print(f"| {n} | {R['N']} | {tot(bl,'6')} / {tot(bl,'7+')} | {tot(br,'6')} / {tot(br,'7+')} | {tot(bp,'6')} / {tot(bp,'7+')} | {tot(cfb,'6')} / {tot(cfb,'7+')} | {R['maxcf']['bridgeless']} / {R['maxcf']['bridged']} | {R['secs']:.0f} |")
    for u in R['unsat']: print('   UNSAT', u)
