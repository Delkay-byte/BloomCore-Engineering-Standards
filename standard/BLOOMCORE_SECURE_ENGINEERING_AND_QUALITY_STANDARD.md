# BloomCore Secure Engineering & Real-World Quality Standard

**Document ID:** BC-SEC-STD-001  
**Version:** 1.0 (initial baseline)  
**Owner:** BloomCore Technologies  
**Applies to:** Every BloomCore-owned or commissioned application, API, website, desktop/mobile app, integration, internal tool and production service  
**Status:** Baseline policy; project-specific controls must be recorded in each product's security profile  
**Review cadence:** At least every six months, and after a significant incident, platform change or material change to an adopted standard

---

## 1. Purpose and security position

BloomCore must build software that is secure by design, tested against realistic use and abuse, observable in production, recoverable after failure, and maintainable by authorised people.

This standard is the minimum engineering baseline for new products and substantial changes to existing products. It is not a claim that an application is “unhackable”, fully compliant, penetration-tested, or safe merely because a checklist or CI pipeline passes. Security is a continuous risk-management process. Controls must be verified against the real implementation and deployment.

**Non-negotiable principles**

1. Security controls are enforced on trusted server-side systems; the browser is not trusted.
2. Access is denied by default and granted only to the minimum role, tenant, resource and action required.
3. Business-critical calculations, financial state transitions and eligibility decisions are validated by the backend.
4. Production data and secrets are never used casually in development or testing.
5. A test must demonstrate a meaningful behaviour or risk control; test count alone is not quality.
6. High-risk changes require evidence, review and explicit release approval.
7. Operational safeguards—monitoring, backups, incident response and recovery—are part of the product, not optional afterthoughts.
8. Prefer security controls that fit the existing architecture and budget. Do not buy or add tools without a documented need.

## 2. Standards and reference baseline

Use the stable, published versions for mandatory gates. Preview or development versions may be studied but must not silently replace a stable baseline.

| Reference | BloomCore use |
|---|---|
| OWASP Application Security Verification Standard (ASVS) **5.0.0** | Main application-security verification checklist. Default target: L2 for SaaS applications that store personal, business, financial or operational data; use L1 only for genuinely low-risk public sites with documented rationale. Consider L3 for unusually high-impact systems. |
| OWASP Top 10 **2025** | Awareness checklist for common web application risk categories; not a complete test plan. |
| OWASP API Security Top 10 **2023** | API-specific threat coverage, especially object-level and function-level authorisation, authentication, resource consumption and sensitive business flows. |
| OWASP Web Security Testing Guide (WSTG) stable release | Repeatable manual and automated web security test scenarios. Do not treat a work-in-progress draft as the production baseline. |
| NIST Secure Software Development Framework (SSDF), SP 800-218 v1.1 | Secure SDLC, developer practices, release integrity and vulnerability remediation. |
| NIST Cybersecurity Framework (CSF) 2.0 | Governance and operating model across Govern, Identify, Protect, Detect, Respond and Recover. |
| IETF RFC 9309 | Correct use and limitations of robots.txt. It is a crawler preference protocol, not access control. |

The standards above are frameworks, not certificates. Each product must select a target based on its data, exposure and business impact and record any exceptions.

## 3. Required project security profile

Before substantial implementation or launch, create `docs/security/SECURITY_PROFILE.md`. It must describe the actual system, not an idealised architecture.

Record:

- Product owner, technical owner, deployment owner and emergency contact route.
- Product purpose, user types, roles and privileged operators.
- Frontend, backend, API, database, queue/cache, file storage, identity provider and external integrations.
- Hosting provider, DNS/CDN/WAF path, domain names, deployment environments and origin exposure.
- Data classification: public, internal, confidential, personal, financial, authentication/secret, regulated or otherwise sensitive.
- Business-critical operations and their invariants.
- Trust boundaries and data flows, including third-party data exchanges.
- Authentication methods, session/token model, tenant/branch boundaries and privilege transitions.
- Backups, recovery objectives, retention and deletion processes.
- Threat model, target ASVS level, required tests and accepted residual risks.

Never place passwords, API keys, private keys, live tokens, production connection strings, recovery codes or real customer records in this document.

## 4. Secure architecture and threat modelling

### 4.1 Required design exercise

For each new product and each material architectural change, draw at least:

1. A system context diagram showing people, applications and external providers.
2. A container/component diagram showing browser/mobile client, backend services, database, queue, storage and trust boundaries.
3. A key business-data flow diagram showing sensitive data entering, moving, being stored, leaving and being deleted.
4. A role/permission matrix for sensitive actions.

Identify threats using a structured method such as STRIDE or equivalent. Consider spoofing, tampering, repudiation, information disclosure, denial of service and privilege escalation, plus business abuse such as double submission, fake evidence, limit bypass and insider misuse.

### 4.2 Threat-model questions

- What happens if a user changes an ID, tenant ID, branch ID, role claim or amount in a request?
- What happens if a valid request is replayed, duplicated, delayed or sent concurrently?
- What happens if a webhook is forged, repeated or arrives out of order?
- What happens if a worker loses connectivity after submitting a sensitive action?
- What data can a browser, API consumer, third party or search crawler see without authentication?
- What can an authenticated low-privilege user infer or invoke?
- Can a malicious file, URL, export, search query or imported dataset reach a privileged server-side process?
- What dependencies, build steps, CI credentials and deployment identities can alter the released application?
- What happens when the database, email/SMS provider, payment provider, cache or hosting region is unavailable?

### 4.3 Example architecture boundary

```mermaid
flowchart LR
  U[User / Browser / Mobile] --> EDGE[DNS / CDN / DDoS / WAF]
  EDGE --> WEB[Frontend / API Gateway]
  WEB --> AUTH[Authentication + Session]
  WEB --> API[Backend Application]
  API --> AUTHZ[Server-side Authorisation]
  AUTHZ --> DB[(Database)]
  API --> Q[Queue / Background Jobs]
  Q --> EXT[Approved External Providers]
  API --> STORE[Private File/Object Storage]
  API --> OBS[Logs / Metrics / Alerts]
  CI[Source + CI Pipeline] --> DEPLOY[Controlled Deployment]
  DEPLOY --> WEB
  DEPLOY --> API
  classDef trust fill:#eef2ff,stroke:#64748b,color:#111827;
  class EDGE,AUTHZ,DB,STORE,OBS trust;
```

This is a conceptual reference only. The product-specific diagram must match the actual deployment.

## 5. Identity, authentication and authorisation

Every product must:

- Enforce authentication on the server for protected routes and API operations.
- Enforce authorisation on every sensitive operation, not just by hiding buttons in the UI.
- Apply least privilege, deny-by-default and separation of duties.
- Verify both the requested action and ownership/scope of the target resource (tenant, business, branch, account, record, file or transaction).
- Prevent IDOR/BOLA by deriving identity and tenant scope from trusted authenticated context, then checking each target resource.
- Protect privileged/admin accounts with MFA where supported; use stronger controls for owner/platform administration.
- Use secure password hashing and safe account recovery; never reveal whether a sensitive account exists when that enables enumeration.
- Rate-limit login, OTP, password reset, invitation, registration and recovery flows.
- Use short-lived access credentials where appropriate, rotate refresh/session credentials safely and invalidate sessions on logout, password reset and privilege changes.
- Prevent session fixation; use secure cookie/session settings where cookies are used.
- Require step-up verification for unusually sensitive actions where appropriate.
- Log security-relevant events without logging credentials or unnecessary personal data.

### 5.1 Multi-tenant rules

For each tenant-scoped entity, tests must prove that User A cannot read, modify, export, delete, enumerate or indirectly infer User B's records by changing identifiers or request parameters. Test the API directly, not only the UI. Test cross-tenant access for every role and every resource family.

### 5.2 Cookie and session rules

Where authentication uses cookies, inspect actual `Set-Cookie` responses and verify appropriate `Secure`, `HttpOnly`, `SameSite`, `Path`, `Domain`, expiry and rotation behaviour. Prefer host-only cookies and a `__Host-` prefix where compatible with the architecture. `SameSite` is defence in depth, not a replacement for CSRF protection. Do not weaken cookie settings to solve a cross-origin issue without documenting the threat and compensating controls.

## 6. Application, API and data protection

### 6.1 Server-side trust

- Treat all client input, headers, query parameters, uploaded files, webhooks and integration responses as untrusted.
- Validate input on the server using explicit schemas, allow-lists and sensible size/range limits.
- Recalculate prices, fees, balances, commissions, entitlements, limits and state transitions on the server.
- Use database constraints and transactions for invariants that must survive concurrent requests.
- Use idempotency keys or equivalent replay-safe controls for payment, transaction, webhook and other non-repeatable operations.
- Use parameterised database access; avoid string-built SQL and unsafe dynamic evaluation.
- Encode output for its context and use safe rendering practices to prevent XSS.
- Protect state-changing cookie-authenticated requests against CSRF.
- Prevent SSRF with URL allow-lists, safe DNS/IP validation, redirect controls and outbound network restrictions where possible.
- Restrict file uploads by size, type, content, storage location and processing method; do not execute uploaded content.
- Apply request body, header, pagination, query-cost and timeout limits.
- Avoid returning unnecessary internal fields, stack traces, provider secrets or raw database objects.

### 6.2 Data protection

- Collect and retain only data needed for a declared business purpose.
- Classify sensitive fields and restrict their access.
- Encrypt traffic with TLS and use appropriate encryption at rest for databases, backups and file stores.
- Keep secrets in the hosting/provider secret manager or controlled environment, never source code or frontend variables.
- Redact secrets, access tokens, passwords, session IDs and sensitive personal data from logs.
- Define retention, deletion, export and correction workflows and verify their authorisation.
- Restrict database network exposure and use separate least-privilege service identities.
- Test backup restoration; the existence of a backup is not proof of recoverability.

### 6.3 Business logic and financial integrity

Every core business rule must have a named invariant and a test. Examples include one-time state transitions, balance reconciliation, fee/commission calculation, transaction status rules, approval thresholds, eligibility rules and evidence requirements. The agent must discover existing rules from source code, migrations, tests and approved product documentation; it must not invent or silently change them.

## 7. DDoS, WAF, bot, crawler and automated-abuse controls

A product must document which layer provides each control. Do not use the vague label “DDoS protected” without evidence.

| Layer | Required design consideration |
|---|---|
| Network/volumetric DDoS | Confirm hosting/CDN provider protection, scope, limits and origin path. Record provider evidence and the date checked. |
| Application-layer abuse | Add edge WAF rules and endpoint-aware rate limits where supported. Protect login, search, OTP, exports, expensive reports, uploads and write operations. |
| Automated bots | Use bot detection/challenges selectively; avoid challenging trusted integrations, mobile clients, accessibility tools or legitimate users without a tested exception path. |
| API resource exhaustion | Bound request sizes, page sizes, query complexity, execution time, concurrency and per-tenant resource use. |
| Origin protection | Where supported, prevent direct-origin bypass so traffic must pass through the intended CDN/WAF. Confirm this against actual DNS and provider configuration. |
| Resilience | Use caching for safe public content, queues for expensive work, backpressure, circuit breakers and graceful degradation. |
| Monitoring | Alert on traffic spikes, repeated failures, unusual geographic/device patterns, high-cost operations and resource saturation. |

### 7.1 Crawler policy

- Use `robots.txt` and page-level crawler directives only to express preferences to compliant crawlers for public content.
- Do not list sensitive endpoint names or hidden admin paths in `robots.txt`; that can make them easier to discover.
- Never rely on robots directives to protect private pages, APIs, files or business logic. Authentication and authorisation are mandatory.
- Preserve desired search-engine indexing of approved public marketing pages.
- For AI-training or content-scraping bot policies, document the chosen policy, identify the user agents/provider controls supported by the actual edge platform, and monitor rather than assuming every bot identifies itself honestly.
- For private or sensitive content, the only reliable baseline is not to expose it publicly in the first place.

### 7.2 DDoS test boundary

Do not run volumetric DDoS simulations or destructive stress tests against production. Load, spike and stress testing must run in an authorised isolated environment or under a written provider-approved test plan with explicit rate, duration, stop conditions and owner approval.

## 8. Browser exposure, source code and intellectual property

- Assume all browser-delivered JavaScript, HTML, CSS, source maps, network requests, API responses and local storage are inspectable.
- Do not put secrets, private keys, privileged credentials, sensitive algorithms that require confidentiality, or authoritative business decisions in browser code.
- Disable production source maps or restrict access where appropriate; do not treat obfuscation/minification as a security boundary.
- Avoid verbose stack traces, debug endpoints, test credentials, staging controls and internal API explorers in production.
- Review public metadata, error responses, build artifacts, downloadable files and cache headers.
- Keep private product architecture, business rules, operational procedures and partner integration details in access-controlled documentation. Do not put credentials or customer data in architecture documents.
- Use private repositories, least-privilege collaborator access, MFA, protected branches, required reviews and secret scanning/push protection where available.
- Rotate any credential suspected of exposure; removing a secret from the latest commit does not remove it from Git history.
- Confirm IP ownership and confidentiality arrangements for commissioned code, designs and integrations through appropriate agreements.

## 9. Secure software supply chain and delivery

Each repository must adopt proportionate controls:

- Lockfiles and reproducible dependency installation.
- Dependency/SCA scanning for known vulnerable packages and licences where relevant.
- Static application security analysis (SAST) and secret scanning.
- Container, infrastructure-as-code and configuration scanning where those technologies exist.
- Protected CI credentials with least privilege; prefer short-lived identity/OIDC over long-lived cloud keys where supported.
- Build from reviewed source; restrict production deploy permissions.
- Generate an SBOM for products where the stack and release process support it; retain release provenance for important production systems.
- Review dependency changes, especially new runtime, authentication, payment, cryptography and file-processing dependencies.
- Pin or constrain CI actions and build tools; avoid blindly running untrusted pull-request code with privileged secrets.
- Use separate development, staging and production environments and credentials.

## 10. BloomCore testing standard: from unit tests to realistic human journeys

A product is not considered adequately tested merely because Vitest/Jest/Pytest or another unit-test command passes. Use a layered test portfolio selected for the product's architecture.

### 10.1 Required test layers

| Layer | What it proves | Typical tools (choose by stack) |
|---|---|---|
| Static checks | Formatting, types, lint, unsafe patterns and code-quality rules | ESLint, TypeScript, Ruff, compiler checks |
| Unit tests | Pure functions, calculations, validators, permission helpers and state rules | Vitest, Jest, Pytest, xUnit, etc. |
| Component tests | UI components, loading/error/empty states, input validation and accessibility semantics | Testing Library, framework-native tools |
| Integration tests | Real service/database boundaries, transactions, queues, storage and provider adapters | Testcontainers, ephemeral DBs, provider sandboxes |
| API/contract tests | Request validation, status codes, schema compatibility, auth and error contracts | API clients, schema tests, Pact where useful |
| End-to-end browser tests | Real user journeys through browser UI and backend | Playwright (preferred default for web), Cypress where already established |
| Scenario/business tests | Multi-step business cases involving multiple roles, branches, concurrency and exceptions | Playwright + API setup, scenario fixtures, Gherkin if genuinely useful |
| Security tests | SAST, SCA, secrets, DAST, access-control abuse, input attacks and configuration | CodeQL/Semgrep, dependency scanners, secret scanners, OWASP ZAP |
| Accessibility tests | Keyboard, focus, labels, contrast and assistive-technology compatibility | axe-core plus manual keyboard/screen-reader review |
| Performance/capacity tests | Load, spike, stress, soak and resource saturation | Grafana k6 or equivalent |
| Resilience/recovery tests | Timeouts, provider failures, network loss, retries, queue recovery and backup restore | Controlled fault injection and restore drills |
| Visual/cross-browser tests | Layout regressions and browser-specific behaviour | Playwright screenshots and supported browser matrix |
| Human acceptance/exploratory tests | Whether real people can complete tasks clearly and safely | Structured UAT and exploratory charters |

Do not add every framework to every product. Select a small compatible toolchain and document the reasons. Existing test frameworks should be extended rather than replaced without evidence.

### 10.2 Mandatory business-scenario catalogue

For each critical journey, create a scenario with: persona, preconditions, test data, actions, expected state transitions, expected audit events, expected notifications/integrations, failure/retry behaviour and cleanup.

At minimum, test relevant versions of these scenarios:

1. First-time user completes onboarding with valid and invalid inputs.
2. User refreshes, opens a second tab, navigates back or submits the same action twice.
3. User loses connectivity before, during and immediately after a write operation, then reconnects.
4. Two users attempt conflicting updates at the same time.
5. A request arrives late, twice, out of order or after the session expires.
6. A user changes an object ID, tenant ID, branch ID, role or amount in the network request.
7. A low-privilege user attempts every privileged workflow through direct API calls.
8. A record is created, edited, approved, reversed, exported and deleted according to actual product rules.
9. An external provider times out, returns malformed data, rejects a request or sends a duplicate webhook.
10. A user has no data, very large data, invalid data, a long name, Unicode characters or unusually long input.
11. A user on a small screen, keyboard only or assistive technology attempts the primary journey.
12. A user rapidly repeats an expensive endpoint or authentication flow.
13. An administrator disables/removes a user while that user has an active session.
14. A background job is interrupted and restarted; it must not duplicate irreversible effects.
15. A deployment/migration fails or a rollback is needed.

Adapt the catalogue to the product. Do not create fictional workflows that do not exist.

### 10.3 Human-like test personas

Build test accounts that represent every actual role and permission boundary: anonymous visitor, new user, normal user, restricted worker, supervisor, tenant/business administrator, support operator and platform owner as applicable. Use synthetic records with distinct tenant identities. The test suite must prove both what each persona can do and what each persona cannot do.

### 10.4 Concurrency and load testing

For every system with shared data, money, inventory, bookings, balances, counters, quota or one-time actions, test concurrent requests and race conditions. Confirm database constraints and transaction isolation protect invariants.

Define workload assumptions before testing:

- Expected active users and concurrent sessions.
- Peak requests per second and critical endpoint mix.
- Tenant/branch distribution and realistic data volume.
- Upload/export/report workload.
- Target latency for key journeys (p50/p95/p99 as appropriate).
- Acceptable error rate, saturation limit and recovery behaviour.

Run distinct profiles:

- Baseline: ordinary expected traffic.
- Load: expected peak traffic for a representative duration.
- Spike: abrupt traffic increase and recovery.
- Stress: push beyond expected capacity in an isolated environment to find the failure boundary.
- Soak: sustained traffic long enough to reveal leaks, queue growth and connection exhaustion.
- Concurrency: simultaneous writes to the same and different records.

Record test script commit, environment, dataset size, run duration, virtual users/request rate, throughput, p50/p95/p99, errors, CPU/memory/database pool/queue metrics, bottleneck and pass/fail decision. A green run without a documented workload is not a meaningful capacity claim.

### 10.5 Resilience and weak-network testing

Where users may experience unreliable connectivity, test slow networks, interrupted requests, reconnects, retry storms, duplicate submissions, offline queues and stale sessions. Use idempotency and clear UI state. Do not make the UI report success before the server confirms an irreversible action. Preserve user-entered data where safe and make failures recoverable.

### 10.6 Test data and environment safety

- Use synthetic or anonymised data; never seed production data into test environments without an approved data-handling process.
- Use provider sandboxes or mocks for payment/SMS/email and destructive external actions.
- Never run destructive migrations, mass exports, stress tests or fuzzing against production without written scope and approval.
- Isolate tests so parallel runs do not corrupt shared data.
- Clean up created data and test identities.

## 11. CI/CD quality and security gates

Each repository must have a documented pipeline appropriate to its stack. The default merge gate should include:

1. Install from lockfile.
2. Format/lint/type checks.
3. Unit and component tests.
4. Integration/API tests against isolated dependencies.
5. Build/package check.
6. SAST and dependency vulnerability scan.
7. Secret scanning (and push protection at repository level where available).
8. Migration/schema checks.
9. Critical E2E and role/tenant regression tests.
10. Accessibility smoke checks for primary journeys.
11. DAST against a safe staging environment on an appropriate schedule or release gate.

Fail the pipeline for confirmed critical/high-severity issues, exposed secrets, critical test regressions, failed migration checks or broken permission invariants. Medium/low findings require documented triage, owner and due date. Do not automatically fail on every unverified scanner false positive; triage with evidence and suppress narrowly with expiry/reason.

### 11.1 Release acceptance gate

A release is not ready unless:

- All mandatory checks pass, or every exception has a written risk acceptance by the authorised owner.
- No known unresolved critical vulnerability remains.
- High-severity findings are fixed or explicitly risk-accepted with compensating controls and expiry.
- Data migration, rollback and backup/recovery implications are reviewed.
- Monitoring, logs and alerts cover the release's critical path.
- Security configuration is verified in the target environment.
- E2E smoke tests pass against the release candidate.
- Release notes and support/incident notes are prepared.
- Deployment is explicitly authorised.

## 12. Monitoring, incident response and recovery

Every production app must define:

- Structured application/security logs with correlation IDs and redaction.
- Metrics for request rate, latency, errors, queue depth, database connections, resource use and provider health.
- Alerts for repeated authentication failures, privilege changes, cross-tenant denials, unusual exports, rate-limit spikes, webhook failures and critical service degradation.
- A process to preserve evidence and review security alerts.
- Incident roles and contact route, including hosting/provider escalation.
- Containment actions: disable compromised credentials, revoke sessions, restrict affected endpoints, block malicious traffic and preserve logs.
- Recovery actions: restore service, verify data integrity, reconcile transactions/jobs and communicate with affected users where required.
- A post-incident review tracking root cause, impact, corrective actions and regression tests.

Perform backup restoration drills at a documented cadence. Define recovery time objective (RTO) and recovery point objective (RPO) with the product owner; do not invent them after an incident.

### 12.1 Tiered security and observability stack

Apply the stack that matches the product's runtime — not the one that looks
most impressive. The tier is defined in
`standards/SECURITY_AND_OBSERVABILITY_TIERS.md` and is a property of the
runtime, not of the release.

- **Tier 1 — static and frontend storefronts** (GitHub Pages, Cloudflare
  Pages; no backend runtime): a checksum-pinned official **gitleaks** binary in
  CI (the licensed `gitleaks/gitleaks-action` is not used), **optional**
  browser **Sentry** (`VITE_SENTRY_DSN`/`NEXT_PUBLIC_SENTRY_DSN`,
  `sendDefaultPii: false`, `https://*.ingest.sentry.io` allowed in CSP
  `connect-src`), and a **gentle k6** smoke test (5–10 VUs, 15 s,
  p(95) < 500 ms, error rate < 1 %). **Prometheus/Grafana server exporters are
  explicitly ruled out** on static hosts: there is no backend runtime to expose
  `/metrics`, so an exporter would add cost without observability.
  Full spec: `standards/TIER_1_STATIC_AND_FRONTEND_STOREFRONTS.md`.
- **Tier 2 — full-stack apps, APIs and multi-tenant platforms** (TillProof,
  MaaCash, Kiwturn, SchemeKnit): gitleaks **plus** Semgrep **plus** a
  dependency audit in CI; Sentry across frontend **and** backend with PII
  scrubbing and release tags; k6 threshold and rate-limit tests that record to
  Prometheus (`-o experimental-prometheus-rw`); and Prometheus + Grafana from
  `monitoring/prometheus.yml`. `/metrics` must be reachable only from the
  private network or behind authentication — **never publicly exposed
  unauthenticated**.
  Full spec: `standards/TIER_2_FULL_STACK_APIS_AND_MULTI_TENANT.md`.

Choosing the tier, its templates and the evidence each product must record are
listed in `standards/SECURITY_AND_OBSERVABILITY_TIERS.md`. Adopting a template
is not evidence: record versions, thresholds, owners and verification dates in
the product's security profile.


## 13. Documentation and confidentiality requirements

Each product must maintain, in an access-controlled location:

- `SECURITY_PROFILE.md` – actual deployment, data and risk profile.
- `THREAT_MODEL.md` – threats, trust boundaries, mitigations and residual risks.
- `ARCHITECTURE.md` – system, container and data-flow diagrams.
- `BUSINESS_RULES.md` – authoritative invariants and critical calculations.
- `ROLE_PERMISSION_MATRIX.md` – role × action × resource scope.
- `INTEGRATIONS_AND_OPERATIONS.md` – provider contracts, webhooks, retries, reconciliation, scheduled jobs and operational runbooks.
- `TEST_STRATEGY.md` – test layers, scenarios, tooling, data strategy and CI gates.
- `SECURITY_FINDINGS.md` or a tracked issue register – dated findings, severity, evidence, owner, status and verification.
- `INCIDENT_RESPONSE.md` and `BACKUP_RECOVERY.md` – response and restoration procedures.

Keep confidential material private and least-privilege. Do not put secrets, unmasked customer data, real credentials, production tokens or recovery codes in documentation. Store secrets in a secrets manager. Documentation must distinguish verified facts, assumptions and unresolved questions.

## 14. Finding severity and remediation workflow

Use a consistent risk rating based on exploitability, impact, exposure, affected data, privilege required and realistic business harm. CVSS can support technical severity but must not replace product-context judgement.

| Priority | Typical response |
|---|---|
| Critical | Stop release or contain immediately; notify owner; fix and verify before deployment unless a documented emergency exception is authorised. |
| High | Fix before production release where feasible; otherwise require explicit risk acceptance, compensating controls and a short expiry. |
| Medium | Prioritised backlog with owner and due date; verify in regression tests. |
| Low / Informational | Document, assess cumulative risk and address when proportionate. |

Every finding must include: ID, severity, affected component/route, evidence, realistic abuse scenario, impact, recommended remediation, owner action required, regression test and retest result. Never claim a vulnerability is fixed solely because code was changed; verify the exploit path is closed.

## 15. Exceptions and continuous improvement

An exception must state the requirement, reason, affected system, risk, compensating control, approving owner, expiry date and reassessment trigger. “The framework did not support it” or “the scanner passed” is not sufficient justification.

Review this standard at least twice a year. Re-check official standards, provider features and tool maturity before changing the baseline. Pin adopted versions in product profiles and record when they were last reviewed.

## 16. Definition of done for every material feature

A feature is done only when:

- Its business rules and allowed roles are understood.
- Server-side validation and authorisation are implemented.
- Success, empty, loading, validation, error, retry and offline states are considered.
- Unit/component tests cover the deterministic logic.
- Integration/API tests cover persistence and boundaries.
- E2E/scenario tests cover the user journey and important negative paths.
- Security tests cover relevant abuse cases.
- Concurrency/idempotency are addressed where relevant.
- Observability and audit events exist for sensitive actions.
- Documentation is updated.
- CI passes and an authorised reviewer approves release.

---

## Appendix A — Recommended test planning matrix

For each critical feature, record the following dimensions:

| Dimension | Questions |
|---|---|
| Identity | Anonymous? Logged in? Expired session? MFA? Removed user? |
| Role | Which roles may perform the action? Which roles must be denied? |
| Tenant/resource | Same tenant? Different tenant? Different branch? Manipulated identifier? |
| Input | Missing, malformed, boundary, oversized, Unicode, malicious payload? |
| State | New, pending, approved, rejected, reversed, deleted, stale? |
| Timing | Duplicate, concurrent, delayed, out-of-order, retried? |
| Network | Offline, slow, timeout, reconnect, partial response? |
| Integration | Provider success, failure, timeout, duplicate webhook, invalid signature? |
| Scale | Normal volume, high volume, large data, burst and sustained load? |
| Observability | Correct audit event? No secret leakage? Alert when appropriate? |
| Recovery | Can operation be retried, reconciled, rolled back or restored safely? |

## Appendix B — Minimum starter CI gate

Adapt names and commands to the actual language/framework; do not paste commands blindly.

```text
1. dependency install from lockfile
2. formatter + linter + type checker
3. unit tests with coverage on critical logic
4. integration tests with isolated database/services
5. API authorization and tenant-isolation tests
6. production build
7. SAST + dependency/SCA scan + secret scan
8. migration validation
9. critical Playwright end-to-end journeys
10. accessibility smoke test on primary flows
11. staging DAST / OWASP ZAP baseline
12. deploy only after explicit release approval
```

## Appendix C — Authoritative references

- OWASP ASVS 5.0.0 (stable): https://asvs.owasp.org/
- OWASP Top 10:2025: https://owasp.org/Top10/2025/
- OWASP API Security Project / API Security Top 10: https://owasp.org/www-project-api-security/
- OWASP Web Security Testing Guide: https://owasp.org/www-project-web-security-testing-guide/
- NIST SP 800-218 SSDF v1.1: https://csrc.nist.gov/pubs/sp/800/218/final
- NIST Cybersecurity Framework 2.0: https://www.nist.gov/cyberframework
- OWASP Session Management Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- OWASP ZAP Automation Framework: https://www.zaproxy.org/docs/automate/automation-framework/
- Playwright Test: https://playwright.dev/docs/intro
- Grafana k6 scenarios: https://grafana.com/docs/k6/latest/using-k6/scenarios/
- Grafana k6 thresholds: https://grafana.com/docs/k6/latest/using-k6/thresholds/
- IETF RFC 9309 (Robots Exclusion Protocol): https://www.rfc-editor.org/rfc/rfc9309.html
- Ghana Data Protection Commission compliance guidance: https://dpc.gov.gh/compliance/
- Ghana DPC online self-assessment: https://dpc.gov.gh/self-assessment-compliance-tool/
