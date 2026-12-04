import json, glob, collections
for f in sorted(glob.glob('c1c2/*.jsonl')):
    g = sets = c1g = c2g = werr = 0
    agree = True
    for l in open(f):
        r = json.loads(l); g += 1; sets += r['tested_sets']
        c1g += bool(r['C1_fail']); c2g += bool(r['C2_fail']); werr += r['C2_witness_check_errors']
    print(f, 'graphs', g, 'sets tested', sets, 'graphs failing C1', c1g, 'graphs failing C2', c2g, 'witness errors', werr)
