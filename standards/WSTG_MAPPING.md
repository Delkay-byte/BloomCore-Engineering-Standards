# WSTG v4.2 — BloomCore testing mapping

**Reference:** OWASP Web Security Testing Guide v4.2 (stable).
https://wstg.owasp.org/
**Status:** Original BloomCore mapping. Test IDs and counts are from the official
v4.2 checklist. Test *content* here is BloomCore's own adaptation, not copied text.

## Test corpus size (v4.2)

| Category | Tests |
|---|---|
| INFO — Information Gathering | 9 |
| CONF — Configuration and Deployment | 14 |
| IDNT — Identity Management | 5 |
| ATHN — Authentication | 13 |
| ATHZ — Authorization | 5 |
| SESS — Session Management | 11 |
| INPV — Input Validation | 27 |
| ERRH — Error Handling | 1 |
| CRYP — Weak Cryptography | 4 |
| BUSL — Business Logic | 11 |
| CLNT — Client-side | 20 |
| APIT — API Testing | 10 |
| WASM — WebAssembly | 6 |
| **Total** | **136** |

These counts are recorded so that a coverage statement can be checked against the
real corpus rather than an impression.

## Applicability by application type

| Application type | Always | Conditional |
|---|---|---|
| API-only | INFO, CONF, ATHN, ATHZ, SESS, INPV, ERRH, APIT | CRYP, BUSL |
| SaaS web | INFO, CONF, IDNT, ATHN, ATHZ, SESS, INPV, ERRH, BUSL, CLNT, APIT | CRYP, WASM |
| Marketing site | INFO, CONF, CLNT, ERRH | the rest |
| Mobile backend | CONF, ATHN, ATHZ, SESS, APIT | the rest |

## Category procedures

### INFO — Information Gathering

BloomCore tests: exposed metadata, server/framework banners, robots and
metafiles, source maps and build artefacts, public error pages, DNS and origin
exposure.

Method: passive observation and ZAP passive scan. No active enumeration against
production. Do not use broad internet-scanning tools against hosts you do not own.

Evidence: response headers, discovered files, a note of what was searched.

### CONF — Configuration and Deployment

BloomCore tests: TLS/HTTPS configuration, security headers, CORS, HTTP methods,
stack traces and debug endpoints, default credentials (flag only, never attempt
beyond a login page), backup and archive files, origin bypass.

Method: ZAP passive, `configs/zap/policy-baseline.conf`, Trivy `config`,
provider configuration review.

### IDNT — Identity Management

BloomCore tests: registration workflow, account provisioning and deprovisioning,
role assignment at registration, user enumeration through registration.

Method: `bloomcore-authentication-testing`.

### ATHN — Authentication

BloomCore tests: the full lifecycle in `standards/AUTHENTICATION_TESTING.md` —
credential policy, lockout, reset, MFA, remember-me, password change.

Method: manual, with the authentication skill.

### ATHZ — Authorization

BloomCore tests: directory traversal on authorisation, bypass via direct request,
privilege escalation (horizontal and vertical), IDOR/BOLA, insecure direct object
reference across tenants.

Method: `bloomcore-api-security-testing`, `bloomcore-tenant-isolation-testing`.
This is the highest-priority category.

### SESS — Session Management

BloomCore tests: token entropy and predictability, cookie attributes, fixation,
CSRF, logout invalidation, timeout, concurrent sessions, session puzzling.

Method: manual plus header inspection.

### INPV — Input Validation

27 tests. Not all apply to every app. BloomCore tests the high-impact subset by
default:

- SQL injection (lab, parameterised-check in code review)
- NoSQL injection
- OS command injection
- Template injection
- SSRF
- File upload
- Path traversal
- XXE
- Reflected and stored XSS
- HTTP parameter pollution
- Mass assignment

Method: Semgrep for code-level indicators, manual trace, then active testing in
the local lab only. Never active injection testing against production.

### ERRH — Error Handling

BloomCore tests: error response content, stack traces, internal paths, database
errors, consistent handling.

Method: manual fault injection (malformed requests), log review.

### CRYP — Weak Cryptography

BloomCore tests: TLS configuration, password hashing, data-at-rest encryption,
random number generation, key management.

Method: configuration review and code review. Not exploitable via a scanner.

### BUSL — Business Logic

BloomCore tests: the invariants in `standards/FINANCIAL_INTEGRITY_TESTING.md` —
approval flows, state transitions, duplicate processing, replay, concurrency,
limit bypass.

Method: `bloomcore-financial-integrity-testing`.

### CLNT — Client-side

BloomCore tests: XSS (DOM and reflected), CSRF, clickjacking, open redirect,
CORS, local storage of sensitive data, client-side validation bypass, source map
exposure.

Method: ZAP passive, manual, code review. Client-side findings are only
significant when they have a server-side consequence; record the consequence.

### APIT — API Testing

BloomCore tests: API reconnaissance, authentication, authorisation, input
validation, rate limiting, GraphQL specifics, error handling.

Method: `bloomcore-api-security-testing`. Use the OpenAPI definition where it
exists and record its staleness.

### WASM — WebAssembly

Applies only if the application ships WebAssembly modules. If not:
`Not applicable`, reason recorded.

## Recording a test

| Field | Required content |
|---|---|
| Test ID | e.g. `WSTG-ATHZ-04` |
| Objective | One line |
| Method performed | Exact action, tool, request |
| Environment | local / staging / production |
| Evidence | Artefact path |
| Status | Pass / Fail / Not applicable / Not tested / Unable to verify |
| Finding | ID when Fail |

A row without method and environment is not a test result.

## Honesty rules

- Do not claim "WSTG complete". Claim which categories were tested and which
  were not.
- Do not mark `Pass` for a category you sampled. Mark `Not tested` for the parts
  you did not do, or narrow the claim to the tests you performed.
- WSTG does not model multi-tenancy or financial record integrity; do not
  attribute those findings to it.
