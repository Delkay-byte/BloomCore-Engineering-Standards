# Tier 2 — Security & Observability Standard for Full-Stack Apps, APIs & Multi-Tenant Platforms

**Document ID:** BC-SEC-STD-OBS-001-T2
**Version:** 1.0
**Owner:** BloomCore Technologies
**Applies to:** Full-stack web apps, backend APIs, multi-tenant platforms and any service with a backend runtime. Reference products: TillProof, MaaCash, Kiwturn, SchemeKnit.
**Status:** Standard. Tier 1 (BC-SEC-STD-OBS-001-T1) is the static/frontend baseline; Tier 2 inherits every Tier 1 control and adds the ones that need a backend.

Tier 2 products have a backend runtime, so observability is not optional:
they hold credentials, accept authenticated traffic, and can be attacked
through their data plane. Tier 2 requires the full set of controls below.


## 1. CI security gates: Gitleaks + Semgrep + Dependency Audit

Required on every commit/PR, in the same `security.yml` as Tier 1:

- **Gitleaks** — the pinned official binary (see Tier 1 §1). Never the licensed action.
- **Semgrep** — latest release installed in CI, run with `--error` over
  BloomCore rules, so a real finding fails the job.
- **Dependency audit** — `npm audit --audit-level=high` (fail on high/critical), and
  `pip-audit` / `npm audit` equivalents for the other package managers.

Fail the pipeline on any Critical; High requires an owner-signed acceptance with
an expiry (see `standard/` §15).


## 2. Sentry across frontend and backend, with PII scrubbing and release tags

- Frontend: `@sentry/react` / `@sentry/nextjs` with `sendDefaultPii: false`.
- Backend: `@sentry/node` (or the framework integration) with
  `sendDefaultPii: false`, a request/error handler, and release tags.
- Sentry.configure options must include `sendDefaultPii: false` (never
  send user PII) and a **release tag** so deployments are identifiable.
  Release tag form: `app@<semver>+<git-sha>` set from the CI build.
- CSP: `connect-src` must allow `https://*.ingest.sentry.io` on both sides.

PII policy: scrub user identifiers, tokens, emails and phone numbers before
sending; only operational context goes to Sentry.


## 3. k6: threshold, rate-limit and resilience tests that write to Prometheus

- Thresholds: `p(95) < 500ms` for primary journeys and an error-rate gate
  (<1% for the public paths, <0.5% for authenticated ones, set per product).
- Rate-limit tests: a client-driven burst that must receive 429s (not 500s),
  and a subsequent test that the limit resets after the window.
- Resilience: simulate slow and failing dependencies, verify the app degrades
  and recovers.
- When a Prometheus endpoint exists, record results with
  `-o experimental-prometheus-rw` so thresholds and rate-limit data land in
  Prometheus (the same store from which Grafana reads).

Result recording example:

```bash
k6 run tests/load/smoke.js -o experimental-prometheus-rw
```

This is not a substitute for the threshold/rate-limit tests; it is how their
results become observable history.


## 4. Prometheus + Grafana: `/metrics` must be private-network or auth-protected

Template: `monitoring/prometheus.yml` and the dashboard/alert checklist.

Hard rule: **`/metrics` endpoints must never be exposed publicly
unauthenticated.** Either:

- bind the metrics endpoint to the private network (only the Prometheus
  scraper's host can reach it), or
- require authentication (a bearer/header token or mutual TLS, with the
  token supplied by secret store, not committed).

Prometheus configuration must therefore point at a private-network or
authenticated target. Alerting rules cover: error rate, p95 latency, queue
depth, provider health and a `scrape` availability alert.


Tier 2 inherits all Tier 1 requirements (§1 secret scanning, §2 Sentry, §3
gentle k6, §5 CSP) and adds the CI gates, cross-side Sentry, Prometheus-scraped
k6 and the Prometheus/Grafana checklist in this document.
