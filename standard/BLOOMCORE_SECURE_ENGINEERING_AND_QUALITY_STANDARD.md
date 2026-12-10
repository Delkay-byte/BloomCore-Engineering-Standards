# BloomCore Secure Engineering & Real-World Quality Standard

**Document ID:** BC-SEC-STD-001  
**Version:** 1.1 (additive: scalability/concurrency/resilience principle and frontend UI/UX standard)  
**Owner:** BloomCore Technologies  
**Applies to:** Every BloomCore-owned or commissioned application, API, website, desktop/mobile app, integration, internal tool and production service  
**Status:** Baseline policy; project-specific controls must be recorded in each product's security profile  
**Review cadence:** At least every six months, and after a significant incident, platform change or material change to an adopted standard

**Version history**

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-11-25 | Initial baseline. |
| 1.1 | 2026-12-10 | Additive. Adds the non-negotiable scalability, concurrency, abuse-resistance and resilience principle (§16) with normative requirements and a mandatory architecture review record; references the new mandatory frontend UI/UX standard (§17, `standards/FRONTEND_UI_UX_STANDARD.md`); extends the definition of done (§18). No v1.0 requirement removed, weakened or reinterpreted. |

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
9. Aim to build an application that can scale horizontally, preserve data correctness under concurrency, resist automated abuse, recover from failures and remain responsive when external services are unavailable. (§16 makes this normative.)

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

## 16. Scalability, concurrency, abuse resistance and resilience

### 16.0 The principle

> Aim to build an application that can scale horizontally, preserve data correctness under concurrency, resist automated abuse, recover from failures and remain responsive when external services are unavailable.

This is a non-negotiable BloomCore product principle. It applies to every current
and future BloomCore-owned or commissioned product, including small products,
internal tools, single-tenant deployments and prototypes that are expected to
reach real users.

It is an **engineering acceptance criterion**, not an aspiration. The purpose is
not to force heavy infrastructure onto a two-person salon tool; it is to prevent
architectural decisions that make growth, concurrency, abuse or provider failure
someone else's emergency later. A product must be reviewed against this section
before it accepts real business data, and again whenever its architecture changes.

**Proportionality is part of the requirement.** Architecture must match the
product's actual scale, risk and budget. Applying all five concerns deliberately,
with recorded reasoning and known limitations, is compliance. Applying none of
them because the product is "small" is not.

Review this section as five linked properties:

| Property | The question it forces |
|---|---|
| Horizontal scalability | Can capacity be added without redesigning the system? |
| Concurrency correctness | Can two simultaneous requests corrupt a business rule? |
| Automated-abuse resistance | Can a script exhaust, enumerate or defraud the system? |
| Failure recovery | What happens when a dependency stops answering? |
| Degraded-mode responsiveness | Does a slow provider freeze the user's journey? |

### 16.1 Horizontal scalability

- Design so additional application capacity can be introduced **without a
  complete architectural redesign**. The realistic target is "add an instance,
  not a rewrite".
- Evaluate whether application instances can be **stateless**, and where shared
  state genuinely belongs (database, managed cache, object storage, queue).
- **Avoid unnecessary dependence on process-local memory or local filesystem
  state** for anything that must survive a restart, a deploy, a crash or a second
  instance: sessions, uploads, generated files, rate-limit counters, job queues,
  scheduled locks and cached business facts. A single-instance process-local cache
  is acceptable only when losing it is provably harmless.
- Long-running or expensive work belongs in a **background worker**, not in a
  request that a user is waiting on.
- Evaluate, and record the decision for: load balancing, CDN and static-asset
  caching, application-level caching, database connection pooling and per-instance
  pool ceilings, queues for asynchronous work, and multiple application instances.
  "Not now, because X, revisit when Y" is a valid recorded decision.
- **Identify bottlenecks before production launch** and name them: unindexed
  queries, N+1 access patterns, unbounded list endpoints, synchronous calls to
  slow providers in a request path, single-writer assumptions, missing pagination,
  large in-memory exports, per-request full-table scans, chatty per-item API calls.
- Serve the same workload from N instances without correctness or identity
  problems: no instance-affine sessions, no in-memory dedupe that duplicates work
  across instances, no cron that runs N times because N instances exist.
- Record the current deployment shape honestly in the product's security profile.
  A single server is a legitimate starting point; an unrecorded single server that
  the team believes is clustered is not.

**Do not mandate microservices, Redis, Kubernetes, queues or multiple servers for
every project.** Those are options with a real operational cost. The requirement
is that the *decision* is deliberate, written down and reversible, and that the
application does not hard-code an assumption that will block growth.

### 16.2 Data correctness under concurrency

- Critical business rules must remain correct when **multiple users act at the
  same time**, when a client retries, and when two workers process overlapping
  work.
- Use the right mechanism for each invariant, and know which one you used:
  database transactions with an appropriate isolation level, unique constraints
  and foreign keys, conditional/atomic updates (`UPDATE ... WHERE status = ...`
  and check the affected-row count), optimistic concurrency versions, pessimistic
  row locks, advisory/serialised locks for cross-row rules, and idempotency keys
  for non-repeatable operations.
- Prevent the classic integrity failures by name, on the server:
  double booking of the same slot or staff member, duplicate payments, duplicate
  credits or loyalty awards, double refunds, double-issued receipts or invoices,
  duplicated onboarding, duplicate webhook effects, and double-decremented
  inventory, capacity or message allowances.
- **Check-then-act patterns are not safe by default.** Reading "is this slot
  free?" and then inserting is a race unless a constraint or transaction closes
  the window. Prefer "insert, and let the constraint refuse" where possible.
- Money, entitlement and quota arithmetic must be **atomic and monotonic where the
  business rule says so**, and must be reconciled by an auditable path.
- **Caching must never become the authoritative source** of financial or
  business-critical truth. Treat caches as disposable copies; on any doubt, read
  the source of truth.
- **Test race conditions**, not merely sequential flows: fire simultaneous
  requests at critical endpoints in an isolated environment and assert the
  invariant held and that exactly one effect occurred. A single-threaded happy
  path does not prove concurrency safety.
- Where a rule cannot be made atomic (for example a cross-provider settlement),
  define the reconciliation job, its cadence, its alert and its manual fallback.

### 16.3 Automated abuse resistance

- **Threat-model the automated adversary explicitly**: credential stuffing,
  brute-force and OTP guessing, account-creation and referral abuse, enumeration
  and scraping, API and resource exhaustion, expensive-operation abuse (exports,
  report generation, PDF/image work, geocoding, SMS/email sending, paid third-party
  calls, AI inference), coupon/voucher and promo abuse, and business-logic abuse
  such as holding all inventory, mass-cancelling, or gaming refunds and deposits.
- Apply **layered protections** at the appropriate edge, application and data
  layers, and state which layer provides what. No single layer is sufficient.
- Use **endpoint-aware rate limiting and request limits**: per IP, per account,
  per tenant and per operation where meaningful; stricter budgets for
  authentication, OTP, recovery, signup, search, export, upload and any endpoint
  that costs money or CPU.
- Add **bot detection or challenges** where proportionate, with a tested path for
  legitimate clients (mobile apps, integrations, accessibility tools, shared
  networks) so protection does not lock out real users.
- **Protect expensive operations and external-provider spend**: per-tenant
  quotas, hard ceilings, queueing, debouncing, caching of expensive results,
  synthetic-input validation before a paid call, and alerts when spend or volume
  deviates.
- **Never assume a WAF alone protects an application.** A WAF is one layer; the
  application must still validate, authorise, bound and rate-limit its own work.
- **Design controls that do not unfairly block legitimate users** who share mobile
  carrier NAT addresses, devices, browsers or public Wi-Fi. Prefer account- and
  tenant-scoped signals over IP-only blocking, and provide an appeal/unblock path.
- Bound the damage an abusive tenant can do to other tenants: per-tenant
  concurrency and quota limits, not only global ones.
- Record detected abuse signals in logs and metrics without logging credentials or
  unnecessary personal data.

### 16.4 Failure recovery and resilience

- Apply, where appropriate and with recorded reasoning: **timeouts on every
  outbound call**, retries with **bounded exponential backoff and jitter**, an
  overall request budget, **idempotency** so a retry cannot duplicate an effect,
  **backpressure** so an overloaded component sheds load instead of collapsing,
  **circuit breakers** so a failing dependency is not hammered, bulkheads so one
  slow dependency cannot consume every worker, and **graceful degradation** so the
  product keeps its core job.
- **Define, per dependency, what the application does when it fails.** At minimum:
  primary database, cache, queue/broker, hosting provider or region, payment
  provider, SMS provider, email provider, object storage, and identity provider.
  Write the behaviour down: which features stop, which continue, what the user
  sees, what is queued, what is lost, and who is alerted.
- **Do not lose authoritative bookings, payments or business records because an
  external notification service is unavailable.** Persist the authoritative fact
  first, in a local transaction, then deliver the notification through an
  outbox/queue with retries. A failed SMS or email is a delivery problem, not a
  reason to roll back a paid booking.
- Distinguish and document: **authoritative state** (must never be lost),
  **derived state** (rebuildable), **notification state** (retried, may be
  delayed) and **ephemeral state** (safe to drop).
- Provide **backup, restoration, disaster-recovery and incident-response
  procedures** with named owners, RTO/RPO agreed with the product owner, and
  retention that matches legal and business obligations.
- **Test recovery rather than merely asserting that backups exist.** Perform and
  record a restore drill; verify restored data integrity and that the application
  can actually start against the restored data.
- Define what happens to in-flight work on deploy, crash or restart: queued jobs
  must resume or fail visibly, and must not duplicate irreversible effects.
- Webhooks and callbacks must be verified, replay-safe, out-of-order tolerant and
  idempotent; a duplicate or late webhook must not double-credit or double-refund.

### 16.5 Responsiveness under degraded conditions

- **Slow external services must not unnecessarily block customer-facing
  workflows.** Keep the user's critical path local and fast; push notification,
  enrichment, reporting, media processing and third-party sync to background work.
- Move suitable non-essential work into **reliable background jobs** with
  visibility: queue depth, retries, dead-letter handling and an operator view.
- Keep **critical user journeys responsive**: booking, paying, checking a
  balance, confirming a status. If a provider is slow, the user still gets an
  answer.
- **Show meaningful loading, progress, error and recovery states.** Loading
  states must reflect the content being fetched (skeletons for structured
  content, not only indefinite spinners), progress for long operations, and an
  error state that states what happened and what the user can do next.
- **Prevent duplicate submissions and unsafe retries**: disable or guard the
  submit, use idempotency keys, distinguish "unknown outcome" from "failed", and
  never tell the user an irreversible action failed when its outcome is merely
  unconfirmed. Verify before inviting a retry of a payment.
- **Monitor** queues, workers, database connections and pool saturation, request
  latency percentiles, error and timeout rates, provider error/latency, rate-limit
  rejections and resource saturation. Alert on the ones that precede user harm.

### 16.6 Evidence and capacity testing

- Require **realistic performance and concurrency tests proportionate to the
  product**. Small products need smaller, cheaper evidence — not none.
- Use **measured evidence, not invented capacity claims**. "Should handle
  thousands" is not evidence; a dated run with a documented workload is.
- Report **p50, p95 and p99 latency**, throughput, error rate, timeouts, and
  relevant resource utilisation (CPU, memory, database connections/pool
  saturation, queue depth, provider latency) where applicable.
- **Identify the tested environment, dataset size, traffic mixture and
  limitations**: single machine, local database, mocked providers, synthetic data,
  short duration, no cold-start, no network latency.
- **Do not claim that a local test proves production capacity.** State the
  extrapolation gap and what remains unverified.
- **Define and document residual risks**: untested failure modes, unverified
  provider limits, single points of failure, missing autoscaling, unknown
  database behaviour at volume, and the conditions under which the product would
  need to change architecture.
- Keep the test script, its commit, the environment and the raw results with the
  product; a capacity claim without retainable evidence is not repeatable.

### 16.7 Architecture honesty

- Agents and engineers must **not assume a product uses infrastructure that has
  not actually been implemented**. Do not describe a queue, cache, replica,
  cluster, CDN or WAF that is not in the repository, the infrastructure code and
  the deployed environment.
- **Distinguish, in every report and design document: proposed architecture,
  implemented code and deployed infrastructure.** These are three different
  claims with three different evidence standards.
- Label each claim with its evidence: verified in code, verified in configuration,
  verified in the live environment, approved product rule, assumption, unknown or
  blocked. When a control exists only as a proposal, say so.

### 16.8 Minimum review record

Each product records in `docs/security/SECURITY_PROFILE.md`, or an equivalent
restricted document, a short table that answers:

| Dimension | Record |
|---|---|
| Deployment shape | Instances, stateless or not, what holds shared state |
| Primary bottleneck | Known bottleneck and mitigation status |
| Critical invariants | Rule, mechanism enforcing it, concurrency test reference |
| Abuse controls | Layer, endpoint group, limit, monitoring |
| Dependency failure matrix | Dependency, failure behaviour, user impact, alert |
| Recovery | RTO/RPO, restore drill date and result |
| Capacity evidence | Test date, environment, workload, results, limitations |

A product that cannot fill this table has not finished its architecture review.
An exception is recorded under §15 with owner, reason, expiry and reassessment
trigger.

## 17. Frontend UI/UX quality

Visual quality and user experience are engineering acceptance criteria, not
decorative extras. BloomCore builds products that businesses and ordinary
customers must be able to use confidently on a phone, in a hurry, on a poor
connection.

The full normative requirements — design-system discipline, anti-generic-layout
rules, usability, mobile-first quality, accessibility, motion, mandatory
multi-viewport QA and the acceptance gate — are in:

`standards/FRONTEND_UI_UX_STANDARD.md`

That document is part of this standard. It is mandatory for every product with a
user interface. Frontend work must load the `creative-frontend-craft` skill
(`skills/creative-frontend-craft/`) and must use the `ui-ux-pro-max` skill where
that skill is installed and relevant.

Two rules from it bear repeating at this level because they are routinely skipped:

1. **A successful build is not frontend acceptance.** Every substantial frontend
   phase ends with desktop, tablet and mobile browser QA, functional interaction
   testing, accessibility checks, visual inspection for clipping/overlap/broken
   layout, and correction of the defects found.
2. **Every visible control must work.** No placeholder buttons, dead links,
   decorative-only widgets or controls that look interactive and do nothing.

## 18. Definition of done for every material feature

A feature is done only when:

- Its business rules and allowed roles are understood.
- Server-side validation and authorisation are implemented.
- Success, empty, loading, validation, error, retry and offline states are considered.
- Unit/component tests cover the deterministic logic.
- Integration/API tests cover persistence and boundaries.
- E2E/scenario tests cover the user journey and important negative paths.
- Security tests cover relevant abuse cases.
- Concurrency/idempotency are addressed where relevant, including a race test on the critical invariant.
- The §16.8 architecture review record is updated when the feature changes deployment shape, dependencies, invariants or abuse exposure.
- External-dependency failure behaviour is defined for any newly introduced dependency.
- Observability and audit events exist for sensitive actions, including queue/worker visibility for new background work.
- User-facing work passes the frontend QA gate in `standards/FRONTEND_UI_UX_STANDARD.md`, with multi-viewport screenshots or a recorded interactive pass.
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
