# Ledger page: the shared board, live, on the website

Date: 2026-12-02. Owner decision: the website gets a `/ledger/` page showing the shared ledger that runs on Azure
(api.kogaion-lab.com), using the best method available; the author of this spec chose the method below.

## What it is

- `GET /board` on the API: public (no key), read-only, the board in exactly the shape `scripts/shared_snapshot.py`
  writes to `site/data/shared.json` (`fetched_at`, `problems`, `submissions`; structured fields only, submitter prose
  only after acceptance, as today). Served from a 60 s in-process cache, `Cache-Control: public, max-age=60`,
  `Access-Control-Allow-Origin: *`. Nothing else on the API changes.
- `/ledger/` on the site: a server-rendered page whose content is the build-time snapshot (so the page is complete
  without JavaScript and for crawlers), plus a client component that fetches `/board` on load and replaces the
  snapshot with the live board. A badge says which one the reader is looking at and when it was fetched.
- Counts per status (clickable, they filter), status chips and a text search, the problems table (status, title
  linking to `/p/<slug>/` when this lab has the problem, source, N, T, live claims, accepted from), and the
  submissions table with the three gates. Nav link "ledger"; the home page's "Full ledger" link points here.

## Why this method

The site is a static export on GitHub Pages and the ledger lives in Postgres on Azure. GitHub never delivers the
15-minute snapshot schedule for this repo, so a snapshot-only page would be stale most of the time. Fetching the
board in the browser makes the page live whenever the API is up, and the snapshot keeps it useful when it is not.
A public endpoint is safe here: the data is already published on the site, the cache bounds the database load.

## Not in scope

The 177-problem local ledger (`ledger.jsonl`, STATUS.md) stays where it is; the page links to it. No events feed
(the API has no public read for events). No per-status URLs.

## Testing

`tests/api/test_board.py`: no key needed, headers, cache TTL, byte-equality with `shared_snapshot.build` on the same
data. Site: `npm run build` must produce `out/ledger/index.html`; the Pages workflow asserts it.
