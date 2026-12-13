/**
 * BloomCore — gentle k6 smoke test (Tier 1 storefronts, and the floor for Tier 2).
 *
 * Copy to tests/load/smoke.js in the product repository. Read-only GETs; it
 * never writes, posts or submits a form, so it is safe against a live host.
 *
 * Concurrency is deliberately small (5–10 VUs, 15s). A static CDN (GitHub
 * Pages / Cloudflare Pages) bills and throttles per request: this is a smoke
 * probe for availability and latency, not a load test.
 *
 *   k6 run tests/load/smoke.js
 *   k6 run tests/load/smoke.js --vus 8 --duration 20s
 *   BASE_URL=https://example.com/store/ k6 run tests/load/smoke.js
 *
 * Thresholds: p(95) < 500ms, error rate < 1%.
 */
import { check, sleep } from 'k6'
import http from 'k6/http'
import { Rate } from 'k6/metrics'

export const errorRate = new Rate('errors')

// No trailing slash: every PATH below starts with "/".
const BASE_URL = (__ENV.BASE_URL || 'http://127.0.0.1:5173').replace(/\/+$/, '')

// Public, cacheable HTML entry points. Keep this list short and side-effect free.
const PATHS = (__ENV.PATHS || '/').split(',').map((p) => p.trim()).filter(Boolean)

export const options = {
  vus: Number(__ENV.VUS || 5),
  duration: __ENV.DURATION || '15s',
  thresholds: {
    http_req_failed: ['rate<0.01'], // <1% failed requests
    http_req_duration: ['p(95)<500'], // 95th percentile under 500 ms
    errors: ['rate<0.01'],
  },
  // Fail fast if the deployment is not up, rather than "measuring" 404s.
  setupTimeout: '20s',
  // A CDN does not need a 10-minute ramp; keep the whole run bounded.
  noConnectionReuse: false,
  summaryTrendStats: ['avg', 'min', 'med', 'p(90)', 'p(95)', 'max'],
}

export function setup() {
  // One connectivity check before load, so a dead host reports clearly.
  const res = http.get(BASE_URL + '/', { tags: { phase: 'setup' } })
  if (res.status !== 200) {
    throw new Error(`Host not ready: ${BASE_URL} returned ${res.status}`)
  }
}

export default function () {
  for (const path of PATHS) {
    const res = http.get(BASE_URL + path, {
      tags: { path },
      headers: { Accept: 'text/html' },
    })

    const ok = check(res, {
      'status is 200': (r) => r.status === 200,
      'body is HTML': (r) => (r.headers['Content-Type'] || '').includes('text/html'),
      'served in < 1000ms': (r) => r.timings.duration < 1000,
      'has a title': (r) => r.status === 200 && /<title[^>]*>\s*\S/i.test(r.body || ''),
    })
    errorRate.add(!ok)

    sleep(Math.random() * 1 + 0.5)
  }
}

/**
 * Tier 2 only — adds rate-limit and threshold coverage:
 *
 *   - a burst that must receive 429 (never 500) and reset after the window;
 *   - authenticated journeys with their own thresholds.
 *
 * Record threshold and rate-limit results to Prometheus when the endpoint
 * exists (this is the same store Grafana reads):
 *
 *   k6 run tests/load/smoke.js -o experimental-prometheus-rw
 *
 * Guard: never write to a production endpoint from a casual local run. Use a
 * dedicated k6 environment and keep the remote-write URL in a secret.
 */
