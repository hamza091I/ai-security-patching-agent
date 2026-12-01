# Performance: before and after

Measured on the same machine, same Postgres 16, same data: 1 workspace, 20 projects,
400 scans, 2,000 findings, 10 repositories with 200 webhook events (`ANALYZE` run first,
as autovacuum would in production). Warm requests.

## API

| Endpoint | Queries before → after | Time before → after |
|---|---|---|
| Scan history | **54 → 6** | 22.5 → 6.6 ms |
| Projects | **25 → 6** | 16.5 → 7.2 ms |
| Repositories | **16 → 6** | 10.9 → 5.4 ms |
| Overview (dashboard) | 10 → 4 (cached) | 11.6 → 4.2 ms |
| Report export | 6 → 6 | 33.4 → 9.5 ms (streamed) |
| Findings | 6 → 6 | 6.6 → 10.2 ms |
| Engines (new) | n/a → 4 | 3.1 ms |

"After" numbers include 2 extra queries per request that set and clear the row level
security scope, so the app does more safety work and still runs far fewer queries.
The query count no longer grows with the number of rows (the N+1 bugs are gone).
Findings is slightly slower because it now joins in the file name and skips deleted scans.

## Under load (Docker stack: nginx + 2 app instances)

k6, 150 concurrent users for 70 seconds:

* 222 requests/second, **p95 latency 10.6 ms**, average 3.8 ms
* **0 server errors**
* 5,108 requests correctly refused with 429 by the rate limiter (all virtual users share one IP)

## Web app

| | Before | After |
|---|---|---|
| Screens | 6 | 23 |
| JavaScript | one 281 KB file for everything | split per page; login needs ~105 KB compressed |
| Compression | gzip | Brotli (main library file 262 KB → 72 KB) |
| Asset caching | none | 1 year, immutable (safe for CDN) |
| Fonts | system | self-hosted, only the weights used |
| Login on slow 3G (first visit) | 3.04 s | 3.04 s |
| Login on slow 3G (repeat visit) | 0.04 s* | 0.62 s |

\* The old build was served with no cache rules, so the browser reused a possibly stale
page. The new app always re-checks the HTML (one round trip) so users get new
releases immediately, while every script, style and font comes from cache (2 KB transferred).
Also note the old production setup pointed the page at `/assets/` while Django served
`/static/`, so in production the old UI didn't load at all.

First-visit load stayed the same while the app grew from 6 to 23 screens: the two
entry pages (sign in, sign up) ship with the main bundle so they download in parallel
with React; everything else loads only when opened; monitoring code waits until the
page has finished loading.

## How to re-run

* API: `bench/baseline.py` style script with `CaptureQueriesContext` (see PR description).
* Load: `docker run --rm -i --network host grafana/k6 run - < ops/loadtest/smoke.js`
* Slow network: Playwright with Chrome DevTools network throttling (400 kbit/s, 400 ms RTT).
