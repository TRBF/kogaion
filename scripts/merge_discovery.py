#!/usr/bin/env python3
"""Merge discovery/*.json scout outputs into the ledger as CANDIDATE records (ORCHESTRATOR §2).

Per scout record:
- `kill_reason` non-null -> not a candidate: appended to discovery/rejected.jsonl (audit log), never upserted.
- slug starting FLAG- or T_estimate == 0 -> SKIPPED (scout flagged as apparently solved).
- T is capped at 0.1 unless `target_size` is a string containing a digit (scout.md: no count, no T above 0.1).
  The lit-checker re-derives the count; a wrong count is a scout error and is worse than null.

In a registered lab (.kogaion/lab.toml) each new CANDIDATE with a specific source_key is also queued for the shared
candidate pool: key, title, statement and source citation only (issue #15).

Usage: merge_discovery.py [ROOT]   (ROOT = directory containing ORCHESTRATOR.md; defaults to this checkout)
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kogaion_sync  # noqa: E402
import ledger  # noqa: E402

T_UNCOUNTED = 0.1   # ceiling for a T_estimate with no digit-bearing target_size


def main(root=ledger.ROOT):
    ledger.ROOT = root
    ledger.LEDGER = os.path.join(root, 'ledger.jsonl')
    ledger.STATUS = os.path.join(root, 'STATUS.md')
    existing = ledger.load()
    n_new = n_skip = n_killed = 0
    fresh = []
    rejected = os.path.join(root, 'discovery', 'rejected.jsonl')
    for f in sorted(glob.glob(os.path.join(root, 'discovery', '*.json'))):
        try:
            data = json.load(open(f))
        except Exception as e:
            print('BAD', f, e); continue
        src = os.path.basename(f)[:-5]
        for r in data:
            slug = re.sub(r'[^a-z0-9-]', '-', r['slug'].lower()).strip('-')
            if slug in existing: continue
            N = r.get('N_estimate'); T = r.get('T_estimate')
            try: N = int(N)
            except Exception: N = 2
            try: T = float(T)
            except Exception: T = T_UNCOUNTED
            kill = r.get('kill_reason')
            ts = r.get('target_size')
            has_count = isinstance(ts, str) and re.search(r'\d', ts) is not None
            if not has_count:
                T = min(T, T_UNCOUNTED)
            if kill:
                with open(rejected, 'a') as fh:
                    fh.write(json.dumps(dict(slug=slug, discovery_file=src, kill_reason=kill, scout_record=r),
                                        ensure_ascii=False) + '\n')
                n_killed += 1
                continue
            flagged = r['slug'].startswith('FLAG-') or T == 0
            status = 'SKIPPED' if flagged else 'CANDIDATE'
            title = (r.get('title') or r['slug']).replace('|', '/')[:90]
            rec = dict(slug=slug, status=status, N=N, T=T, title=title,
                       source_short=(r.get('source_type') or '')[:60].replace('|', '/'),
                       discovery_file=src, scout_record=r,
                       note=('scout flagged as apparently solved: ' + str(r.get('last_known_status', ''))[:200])
                            if flagged else 'discovered by scout')
            ledger.upsert(rec); existing[slug] = rec
            if flagged: n_skip += 1
            else: n_new += 1; fresh.append(rec)
    print(f'merged: {n_new} new candidates, {n_skip} skipped-as-solved, {n_killed} killed by scout (discovery/rejected.jsonl)')
    try:
        kogaion_sync.set_root(root)
        shared = kogaion_sync.share_candidates(fresh)
        if shared: print(f'shared ledger: {len(shared)} candidate(s) with a source key go to the pool on the next sync')
    except Exception as e:  # never break the local merge
        print(f'shared ledger (ignored): {e}', file=sys.stderr)
    ledger.status()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ledger.ROOT))
