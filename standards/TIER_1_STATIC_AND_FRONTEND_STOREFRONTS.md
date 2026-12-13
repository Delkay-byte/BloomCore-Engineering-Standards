# Tier 1 — Security & Observability Standard for Static & Frontend Storefronts

**Document ID:** BC-SEC-STD-OBS-001-T1
**Version:** 1.0
**Owner:** BloomCore Technologies
**Applies to:** Static sites hosted on GitHub Pages or Cloudflare Pages (no backend runtime), frontend-only applications, and static marketing/docs sites with a content delivery network.
**Status:** Standard. Tier 2 (BC-SEC-STD-OBS-001-T2) applies to full-stack applications, APIs and multi-tenant platforms.

This is the minimum engineering baseline for a BloomCore product whose entire
runtime is a static frontend. "Static" means there is no backend process to
serve `/metrics`, to execute code, or to hold credentials. Controls that would
require a backend runtime are explicitly out of scope on Tier 1 hosts; see
"Explicit non-goals (Tier 1)".

**BloomCore principle:** a static site is cheap to host, expensive to protect,
and hard to observe. Tier 1 therefore chooses the cheapest controls that make
the common attack surface visible and the page load itself reliable, and it
explicitly refuses server-side observability (see §5).


## 1. Secret scanning: Gitleaks, pinned official binary

BloomCore standardizes on the **official Gitleaks CLI binary**, version-pinned,
and **not** on the `gitleaks/gitleaks-action` JavaScript action.

Rationale: `gitleaks/gitleaks-action` now refuses to run for organisations
without a paid `GITLEAKS_LICENSE` (it validates the licence through the GitHub
API, which also rate-limits on shared runners). A self-downloaded,
version-pinned binary has no such account dependency and cannot be repointed
by a tag push.

Required workflow properties (`.github/workflows/security.yml`):

1. `actions/checkout` at full history (`fetch-depth: 0`) because gitleaks
   detects secrets across all commits.
2. Download the pinned release binary (version and SHA-256 pinned; when the
   `GITLEAKS_SHA256` repository variable is set, the step fails closed on
   mismatch — the printed digest must be reviewed before the checksum is
   updated in repo settings → Variables).
3. Run `gitleaks git . --config .gitleaks.toml --redact --verbose --exit-code 1`
   to detect in history and worktree, with BloomCore's `.gitleaks.toml`.
4. Upload the SARIF to code scanning **best-effort** (`continue-on-error: true`).
   On a repository whose code scanning is not enabled the upload API answers
   "Resource not accessible by integration"; a red upload must never mask a
   clean scan. Real findings fail the job via `--exit-code 1`.

Do not use `gitleaks-action` (or the Docker image) as the canonical gate.


## 2. Browser monitoring: Sentry (Optional)

Sentry is **optional** on Tier 1. It is added only if the product owner
decides frontend error monitoring is worth its cost (bundle size, third-party
request, privacy terms).

Required for that decision:

- Use the template packages: `@sentry/react` for Vite/static builds and
  `@sentry/nextjs` for Next.js builds.
- Configure the DSN through the environment variable (`VITE_SENTRY_DSN` for
  Vite, `NEXT_PUBLIC_SENTRY_DSN` for Next.js) so no DSN is committed.
- Set `sendDefaultPii: false` in the Sentry.init options.
- Document that the Sentry ingest endpoint `https://*.ingest.sentry.io` must be
  allowed in the CSP `connect-src` directive (see Tier 1 CSP in §6).

Because the static host has no runtime, the Sentry browser SDK is loaded
from the bundle only; no agent or proxy is involved.


## 3. Load testing: k6 (Gentle)

A gentle, reusable smoke script: `tests/load/smoke.js`.

- Concurrency: `5–10` VUs, duration `15s`.
- Thresholds: `p(95) < 500ms` and error rate `< 1%`.
- Runs only against known-good hosts; it is non-destructive (read-only GET
  requests to the deployed static pages).
- Concurrency is capped: on a purely static host the load is a small,
  gentle probe, not a load test.

Example invocation:

```bash
k6 run tests/load/smoke.js --vus 5 --duration 15s
```

If `k6` is not installed, an equivalent manual check (curl each page, note
status codes and response times) may substitute for the local execution,
but the committed template must stay runnable on a CI runner.


## 4. Explicit non-goals (Tier 1)

- **Prometheus/Grafana server exporters: explicitly ruled out.** A static
  host has no backend runtime to export `/metrics`. There is no backend to
  scrape and no metric source; installing exporters would not add observability.
- DAST, Kubernetes, container scanning, and IaC scanning are Tier 2
  requirements (or out of scope on Tier 1 by design).


## 5. Transport / content security policy (required on every Tier 1 site)

Because the site is fully static and loaded from the CDN, the CSP meta in
`index.html` must:

- allow the site's own origins (self, and the site domain) for `default-src 'self'`;
- allow `connect-src 'self' https://*.ingest.sentry.io` only when Sentry is
  enabled (see §2);
- disallow `frame-ancestors` in the meta (browsers ignore it there; the
  frame-buster script is the clickjacking control on hosts without headers);
- include the documented frame-busting script and, for GitHub Pages, any
  `Security-` headers the host ignores.

BloomCore Tier 1 rule: no inline `<script>` and no inline event handlers; the
frame-buster must be an external file under `/security/`.
