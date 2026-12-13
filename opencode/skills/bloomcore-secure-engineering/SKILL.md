---
name: bloomcore-secure-engineering
description: Apply BloomCore's secure software development, privacy, threat modelling, API/tenant protection, realistic testing, performance, resilience and release gates to software projects.
---

# BloomCore Secure Engineering Skill

Apply the current **BloomCore Secure Engineering & Real-World Quality Standard** to any task involving software architecture, implementation, code review, security, APIs, user data, authentication, integrations, infrastructure, testing or release readiness.

## Mandatory workflow

1. Read the repository `AGENTS.md`, product security profile, architecture, test strategy and applicable business rules.
2. **Pick the observability tier before proposing tooling** (`standards/SECURITY_AND_OBSERVABILITY_TIERS.md`): Tier 1 for static/frontend storefronts (GitHub Pages, Cloudflare Pages) — checksum-pinned gitleaks binary, optional browser Sentry, gentle k6, and **no Prometheus/Grafana**; Tier 2 for full-stack apps, APIs and multi-tenant platforms — gitleaks + Semgrep + dependency audit, Sentry on both sides with PII scrubbing, k6 thresholds/rate limits with Prometheus remote write, and Prometheus/Grafana with `/metrics` private or auth-protected. The tier follows the runtime, not the release.
2. Inspect the actual code/configuration before making claims. Distinguish verified facts from assumptions and unknowns.
3. Identify data sensitivity, roles, trust boundaries, tenant/resource scope, business invariants and abuse cases affected by the task.
4. Enforce security on the backend. Treat browser input and external provider responses as untrusted.
5. Choose the relevant test layers: unit, component, integration/API, end-to-end, role/tenant abuse, accessibility, performance, resilience and recovery. Do not rely only on unit tests.
6. Add or update regression tests for every confirmed bug or security finding.
7. Run the project's real commands and report exact results, environment and limitations.
8. Update security, architecture, business-rule and test documentation when behaviour or risks change.
9. Do not deploy, push, merge, change production settings, run destructive production scans/load tests or rotate production credentials without explicit approval.

## Security review checklist

- Authentication and session lifecycle; secure cookie attributes where cookies are used.
- Backend authorisation for every sensitive action and object; cross-tenant/branch IDOR/BOLA tests.
- Role escalation, direct API access, sensitive response fields and error leakage.
- Server-side validation, injection, XSS, CSRF, SSRF, file upload and request/resource limits as applicable.
- Server-authoritative money, balance, commission, entitlement, quota and state-transition rules.
- Idempotency, duplicate/replayed requests, concurrent writes, webhook signatures and retries.
- Secret handling, dependency/supply-chain risks, source maps/build outputs and debug endpoints.
- Database exposure, least privilege, backups/restores, log redaction and monitoring.
- DDoS provider coverage versus WAF, bot and application-level abuse controls—document each separately.
- Crawler directives are not access control; secure private content with authentication and authorisation.
- Privacy/data minimisation, retention, deletion, cookies/consent where applicable, and third-party data sharing.

## Real-world test prompts

Ask how the system behaves when a person double-clicks, refreshes, opens two tabs, submits stale data, loses connection during a write, retries after a timeout, shares a link, changes an identifier, uses the wrong role, accesses another tenant, submits malformed/large/Unicode input, or triggers the same operation concurrently. For external providers, test success, rejection, timeout, malformed response, duplicate webhook and out-of-order callback. Use synthetic data and controlled environments.

## Performance and resilience

Define realistic users, traffic mix, dataset size, latency/error targets and stop conditions before load testing. Separate baseline, load, spike, stress, soak and concurrency tests. Use staging/isolated environments; no volumetric DDoS or destructive stress testing against production without approved scope. Verify weak-network behaviour, retries, idempotency, backpressure, queue recovery and restore procedures.

## Crawler and bot guidance

Do not claim that robots.txt blocks crawlers or protects sensitive paths. Preserve approved SEO indexing, use edge WAF/bot tools only after compatibility checks, and protect private routes through server-side access control. Avoid blanket challenges that break mobile clients, integrations or users on poor connections.

## Reporting

For each finding include severity, affected component, evidence, realistic scenario, impact, recommended fix, owner action, regression test and verification. Explicitly label `verified`, `likely`, `unverified` or `false positive`. Never copy secret values or personal data into reports.

## Final safeguard

A green test suite is not proof that a product is secure or production-ready. State what was tested, what was not tested, which risks remain, and who must approve the next step.
