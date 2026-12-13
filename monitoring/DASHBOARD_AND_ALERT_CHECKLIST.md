# BloomCore — Observability checklist (Tier 2 only)
#
# Prometheus + Grafana are optional instrumentation, not a security control by
# themselves: without these checks a green Grafana still hides an outage.
# Complete this checklist per product and keep it with the security profile.
#
# Tier 1 (static storefronts) does not deploy Prometheus/Grafana — there is no
# backend runtime to export /metrics. Use Sentry (errors) + k6 thresholds.

## 1. Endpoint exposure (blocking)

- [ ] `/metrics` is **private-network bound** or **auth-protected** — verified by
      requesting it from a public network (`curl -sS -o /dev/null -w '%{http_code}' https://<public-host>/metrics`
      must return 401/403/404/connection-refused, never 200 with body).
- [ ] The check above is automated and fails CI when it regresses.
- [ ] Prometheus, Alertmanager and Grafana UIs are not public; Grafana has
      SSO/auth, no anonymous viewer, and an admin password from a secret store.
- [ ] The remote-write / push endpoint requires auth (k6 results included).
- [ ] No secret, DSN or token is committed to `monitoring/`.

## 2. Dashboards (one panel group each)

- [ ] Request rate, error rate (by status class) and **p95/p99 latency**.
- [ ] Saturation: CPU, memory, event-loop lag, DB connections, queue depth.
- [ ] Business invariants: orders placed vs paid, failed jobs, webhook failures.
- [ ] Dependency/provider health (payment, SMS, WhatsApp, storage).
- [ ] Deploy markers: release tag annotation so a regression maps to a deploy.
- [ ] k6 threshold results (from `-o experimental-prometheus-rw`) as a panel.

## 3. Alerts (routed, owned, tested)

- [ ] Error rate over its threshold for 5 min → page the on-call owner.
- [ ] p95 latency over target for 10 min → warn.
- [ ] Scrape target down (`up == 0`) for 2 min → page.
- [ ] Queue depth or DB connections near capacity → warn.
- [ ] Certificate/secret expiry, provider 5xx spikes → warn.
- [ ] Each alert has an **owner**, a **runbook link** and has been **fired
      deliberately once** to prove routing works.

## 4. Retention and access

- [ ] Metrics retention defined; no unbounded storage growth.
- [ ] Access to dashboards follows least privilege; viewer vs editor separated.
- [ ] Dashboards are backed up in Git (JSON) and reviewed, not clicked-only.

## 5. Evidence

Record the verification date, the person who ran it and the observed output
(the HTTP code for the public /metrics probe) in the product's security profile.
A checklist without evidence is a claim, not a control.
