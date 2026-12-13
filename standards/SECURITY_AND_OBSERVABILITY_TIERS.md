# Security & observability tiers

**Document ID:** BC-SEC-STD-OBS-001
**Version:** 1.0
**Owner:** BloomCore Technologies

One stack per tier. A static storefront must not be asked to run a backend
monitoring stack; a multi-tenant platform must not be excused from one.

| | **Tier 1** — Static & frontend storefronts | **Tier 2** — Full-stack apps, APIs, multi-tenant platforms |
|---|---|---|
| **Typical hosts** | GitHub Pages, Cloudflare Pages | VPS/PaaS with a runtime, containers, managed DB |
| **Examples** | Marketing sites, catalog storefronts, landing pages | TillProof, MaaCash, Kiwturn, SchemeKnit |
| **Secret scan (gitleaks)** | ✅ pinned official binary | ✅ same, plus Semgrep and dependency audit in CI |
| **Sentry** | ⚪ optional browser SDK (`sendDefaultPii: false`) | ✅ frontend **and** backend, PII scrubbing, release tags |
| **k6** | ✅ gentle smoke, 5–10 VUs / 15s, p(95)<500ms, <1% errors | ✅ same + thresholds, rate limits, and `-o experimental-prometheus-rw` |
| **Prometheus + Grafana** | ❌ **ruled out** — no backend runtime to export `/metrics` | ✅ `monitoring/prometheus.yml`, dashboards, alerts; `/metrics` private or auth-protected |
| **Spec** | `standards/TIER_1_STATIC_AND_FRONTEND_STOREFRONTS.md` | `standards/TIER_2_FULL_STACK_APIS_AND_MULTI_TENANT.md` |

## How to choose

1. Does the product run any code that can serve `/metrics` to a scraper?
   If **no**, it is Tier 1. If **yes**, it is Tier 2.
2. Does it hold credentials, accept authenticated traffic or store customer
   data across tenants? Then it is Tier 2 regardless of how small it looks.
3. A product that is Tier 1 today and gains a backend becomes Tier 2 at that
   moment — the tier is a property of the runtime, not of the release.
4. Record the chosen tier in the product's `PROJECT_PROFILE.yaml` and security
   profile, with the adopted versions of the standard and toolkit.

## What is shared by both tiers

- Secret scanning with the **checksum-pinned official gitleaks binary**.
  `gitleaks/gitleaks-action` requires a paid organisation licence, so BloomCore
  does not use it.
- Short, cached HTML paths only in smoke tests; never write to production.
- No committed DSN, token or credential; environment variables or secret store.

## Templates

| Template | Tier | Path |
|---|---|---|
| CI security gates | 1 (secret-scan) / 2 (all jobs) | `.github/workflows/security.template.yml` |
| k6 smoke test | 1 (and floor for 2) | `configs/k6/smoke.js` |
| Sentry browser | 1 optional / 2 required | `configs/sentry/sentry.browser.template.ts` |
| Sentry backend | 2 | `configs/sentry/sentry.server.template.ts` |
| Prometheus scrape | 2 | `monitoring/prometheus.yml` |
| Dashboard & alert checklist | 2 | `monitoring/DASHBOARD_AND_ALERT_CHECKLIST.md` |
| gitleaks rules | 1 & 2 | `configs/gitleaks/gitleaks.template.toml` |

## Honesty rule

Adopting a template is not evidence of a control. Each product records, in its
security profile: the tier, the tool versions actually running, the threshold
values, the owner of exceptions, and the last verified date — with the observed
output where the check is manual.
