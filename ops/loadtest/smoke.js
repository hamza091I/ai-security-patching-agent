// Load test: many users opening the app and checking their session at once.
//   docker run --rm -i --network host -e BASE=http://127.0.0.1 grafana/k6 run - < ops/loadtest/smoke.js
import http from 'k6/http'
import { check, sleep } from 'k6'
import { Counter } from 'k6/metrics'

const rateLimited = new Counter('rate_limited_429')
const serverErrors = new Counter('server_errors_5xx')

export const options = {
  stages: [
    { duration: '20s', target: 50 },   // ramp up
    { duration: '40s', target: 150 },  // hold at 150 users
    { duration: '10s', target: 0 },    // ramp down
  ],
  thresholds: {
    http_req_failed: ['rate<0.01'],       // under 1% errors
    server_errors_5xx: ['count==0'],      // never crash under load
    http_req_duration: ['p(95)<500'],     // 95% of requests under 500 ms
  },
}

const BASE = __ENV.BASE || 'http://127.0.0.1'

export default function () {
  const page = http.get(`${BASE}/login`)
  check(page, { 'page loads': (r) => r.status === 200 })
  // All virtual users share one IP, so the per-IP rate limit kicks in: 429 is the expected, healthy answer.
  const session = http.get(`${BASE}/api/v1/auth/session/`, { responseCallback: http.expectedStatuses(200, 429) })
  if (session.status === 429) rateLimited.add(1)
  for (const r of [page, session]) if (r.status >= 500) serverErrors.add(1)
  check(session, { 'session answers or rate-limits': (r) => r.status === 200 || r.status === 429 })
  const health = http.get(`${BASE}/ready/`)
  check(health, { 'ready': (r) => r.status === 200 })
  sleep(1)
}
