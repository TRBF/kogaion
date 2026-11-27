#!/usr/bin/env python3
"""Summarise phase-1 (out/b*.txt) and phase-2 (out/p2*.txt) results into markdown tables."""
import re, glob, sys
from fractions import Fraction
rows = []
for f in sorted(glob.glob('out/b[0-9].txt')):
    g = None
    for line in open(f):
        if line.startswith('GROUP'):
            m = re.match(r'GROUP (\S+) order=(\d+) ncl=(\d+) nmaxes=(\d+)', line)
            g = dict(name=m[1], order=int(m[2]), ncl=int(m[3]), nmax=int(m[4]), maxes=[])
            rows.append(g)
        elif line.startswith('  MAX'):
            m = re.match(r'  MAX (.*?) index=(\d+) delta=(\S+) .*BAD=\[(.*?)\] VERDICT=(\w+) hardest=(\S+) ratio=(\S+) pair1CD=(\S+)', line)
            if not m:
                g['maxes'].append(dict(name=line.split()[1], err=line.strip())); continue
            g['maxes'].append(dict(name=m[1], index=int(m[2]), delta=Fraction(m[3]), bad=m[4].strip(),
                                   verdict=m[5], hardest=m[6], ratio=float(m[7]), pair=m[8]))
mode = sys.argv[1] if len(sys.argv) > 1 else 'groups'
if mode == 'groups':
    print('| G | |G| | #max classes | all G = Delta^2 | min delta (H) | max delta | min N(g)/(|Delta|^2/|G|) | G={1}uCD for single classes C,D |')
    print('|---|---|---|---|---|---|---|---|')
    for g in rows:
        ms = g['maxes']
        if any('err' in x for x in ms):
            print(f"| {g['name']} | {g['order']} | {g['nmax']} | ERROR | | | | |"); continue
        allv = all(x['verdict'] == 'true' for x in ms)
        mn = min(ms, key=lambda x: x['delta']); mx = max(ms, key=lambda x: x['delta'])
        mr = min(ms, key=lambda x: x['ratio'])
        pairs = [x['pair'] for x in ms]
        ps = 'yes (all H)' if all(p not in ('fail', 'skipped', 'n/a') for p in pairs) else \
             ('skipped (ncl>60)' if all(p == 'skipped' for p in pairs) else
              'FAILS for: ' + ', '.join(x['name'] for x in ms if x['pair'] == 'fail'))
        print(f"| {g['name']} | {g['order']} | {len(ms)} | {'YES' if allv else 'NO'} | {float(mn['delta']):.4f} ({mn['name']}) | {float(mx['delta']):.4f} | {mr['ratio']:.3f} ({mr['name']}, class {mr['hardest']}) | {ps} |")
elif mode == 'maxes':
    for g in rows:
        print(f"\n### {g['name']}\n\n| H | index | delta | G=Delta^2 | hardest class (ratio) | {{1}}uCD pair |\n|---|---|---|---|---|---|")
        for x in g['maxes']:
            print(f"| {x['name']} | {x['index']} | {x['delta']} (~{float(x['delta']):.4f}) | {x['verdict']} | {x['hardest']} ({x['ratio']:.3f}) | {x['pair']} |")

def parse_classical(files):
    groups = []
    g = None
    for f in files:
        for line in open(f):
            if line.startswith('GROUP'):
                m = re.match(r'GROUP (\S+) via ClassicalMaximals\((\S+)\) permdeg=(\d+) nmaxes=(\d+)', line)
                prev = [x for x in groups if x['name'] == m[1]]
                if prev:   # second run on same group (e.g. minus-type C1 fix): merge
                    g = prev[0]; g['nmax'] += int(m[4]); g['cm'] += ' + extra(' + f.split('/')[-1] + ')'; g['done'] = False
                else:
                    g = dict(name=m[1], cm=m[2], nmax=int(m[4]), subs=[], done=False); groups.append(g)
            elif line.startswith('ENDGROUP'):
                g['done'] = True
            elif line.startswith('  MAXSUB'):
                m = re.match(r'  MAXSUB \S+ (M\d+) \|H\|=(\d+) index=(\d+) surviving_pi_candidates=(\d+)', line)
                g['subs'].append(dict(m=m[1] + ('' if 'extra' not in g['cm'] else 'x'), order=int(m[2]), index=int(m[3]), ncand=int(m[4]), cands=[]))
            elif line.startswith('  REP') and 'VERDICT' in line and g is not None and g['subs']:
                m = re.search(r'delta=(\S+) .*BAD=\[(.*?)\] VERDICT=(\w+) hardest=(\S+) ratio=(\S+) pair1CD=(\S+)', line)
                g['subs'][-1]['cands'].append(dict(cons=('CONSERVATIVE' in line), delta=Fraction(m[1]), verdict=m[3], hardest=m[4], ratio=float(m[5]), pair=m[6]))
    return groups

if mode == 'classical':
    gs = parse_classical(sorted(glob.glob('out/c[0-9]*.txt')) + glob.glob('out/cx*.txt'))
    print('| G | ClassicalMaximals | #max classes done/total | all G = Delta^2 | min delta | min N(g)/(|Delta|^2/|G|) | {1}uCD single pair | ambiguous pi (all candidates checked) |')
    print('|---|---|---|---|---|---|---|---|')
    for g in gs:
        cs = [c for s in g['subs'] for c in s['cands']]
        if not cs: continue
        allv = all(c['verdict'] == 'true' for c in cs) and all(s['ncand'] >= 1 and len(s['cands']) == s['ncand'] for s in g['subs'])
        mind = min(cs, key=lambda c: c['delta']); minr = min(cs, key=lambda c: c['ratio'])
        pairs = [c['pair'] for c in cs]
        ps = 'yes (all H)' if all(p not in ('fail', 'skipped', 'n/a') for p in pairs) else ('skipped' if all(p=='skipped' for p in pairs) else 'fails for some H / skipped')
        amb = sum(1 for s in g['subs'] if s['ncand'] > 1)
        print(f"| {g['name']} | {g['cm']} | {len(g['subs'])}/{g['nmax']}{'' if g['done'] else ' (INCOMPLETE)'} | {'YES' if allv else 'NO/??'} | {float(mind['delta']):.4f}{' (lower bound, conservative test)' if mind['cons'] else ''} | {minr['ratio']:.3f} | {ps} | {amb} |")
elif mode == 'classical_maxes':
    gs = parse_classical(sorted(glob.glob('out/c[0-9]*.txt')) + glob.glob('out/cx*.txt'))
    for g in gs:
        print(f"\n### {g['name']} (ClassicalMaximals {g['cm']})\n\n| M | |H| | index | delta | G=Delta^2 | hardest (ratio) | {{1}}uCD pair |\n|---|---|---|---|---|---|---|")
        for s in g['subs']:
            for c in s['cands']:
                print(f"| {s['m']} | {s['order']} | {s['index']} | {c['delta']} (~{float(c['delta']):.4f}){' CONSERVATIVE lower bound' if c['cons'] else ''} | {c['verdict']} | {c['hardest']} ({c['ratio']:.3f}) | {c['pair']} |")
