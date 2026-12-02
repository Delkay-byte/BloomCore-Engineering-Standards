# ASVS 5.0.0 — BloomCore verification mapping

**Reference:** OWASP Application Security Verification Standard 5.0.0, stable,
published 2025-05-30. https://asvs.owasp.org/
**Status:** Original BloomCore mapping. It does **not** reproduce ASVS text. Read
the official standard for the exact requirement wording and numbering.
**Approval rule:** Requirement identifiers below are chapter and section level
(e.g. `V8.2`), which are stable in 5.0. Verify the exact requirement number in the
official document before citing it in a customer-facing report.

This mapping tells a tester *where to look and how*, and records what evidence a
`Pass` requires. It is not a compliance certificate.

## How to use

1. Set the target level in the project profile (L1/L2/L3). Default L2.
2. For each applicable section below, perform the test method.
3. Record status: `Pass`, `Fail`, `Not applicable`, `Not tested`,
   `Unable to verify`. There is no partial pass.
4. A `Fail` links to a finding ID.
5. Untested sections stay `Not tested`. Do not fill them in from memory.

## Chapter map with BloomCore test methods

### V1 — Encoding and Sanitization

| Ref | Objective | App types | Method | Tool | Expected evidence |
|---|---|---|---|---|---|
| V1.1 | Consistent encoding strategy by context | web, api | Code review of output encoding and templating | Semgrep + manual | File refs showing context-appropriate encoding |
| V1.2 | Injection prevention (SQL, OS, LDAP, template) | all with data access | Static rules + manual trace from source to sink | Semgrep, manual | Rule matches triaged; each sink traced |
| V1.3 | Sanitization of untrusted content | web | Review HTML/markdown sanitisation of user content | Manual | Config + test with a payload in the lab |
| V1.5 | Safe deserialization | all | Review every deserialisation call; confirm type allow-lists | Semgrep | Call sites listed, allow-list confirmed |

### V2 — Validation and Business Logic

| Ref | Objective | Method | Tool | Evidence |
|---|---|---|---|---|
| V2.1 | Documented validation rules and business logic | Compare code to documented rules | Manual | Rules doc vs code diff |
| V2.2 | Input validation on the server | Test each endpoint with malformed, boundary, oversized input | Manual, ZAP passive | Requests + responses |
| V2.3 | Business logic controls server-side | Attempt to bypass each rule via direct API | `financial-integrity-tester` | Sequence + observed result |
| V2.4 | Anti-automation | Rate/list abuse on auth and expensive endpoints | Manual | Rate-limit responses |

### V3 — Web Frontend Security

| Ref | Objective | Method | Tool | Evidence |
|---|---|---|---|---|
| V3.3 | Cookie setup | Inspect `Set-Cookie` for `Secure`, `HttpOnly`, `SameSite`, `Path`, `Domain`, prefix | ZAP passive + manual | Header capture |
| V3.4 | Browser security headers | Check CSP, HSTS, `X-Content-Type-Options`, frame-ancestors, `Referrer-Policy` | ZAP passive | Header capture per host |
| V3.5 | Origin separation (CORS) | Test CORS policy with foreign origins | Manual | `Access-Control-*` responses |
| V3.6 | External resource integrity | Check SRI on third-party scripts | Manual | HTML evidence |
| V3.2, V3.7 | Content interpretation, other browser risks | Review XSS surface, clickjacking, DOM sinks | Manual, Semgrep | Findings |

### V4 — API and Web Service

| Ref | Objective | Method | Tool | Evidence |
|---|---|---|---|---|
| V4.1 | Generic web service security | Review auth, method handling, content-type enforcement | Manual, `api-security-tester` | Requests |
| V4.2 | HTTP message structure validation | Send malformed headers/bodies, wrong content-types | Manual | Responses |
| V4.3 | GraphQL | Introspection policy, query depth/cost limits, authorisation per resolver | Manual | Schema + test queries (if GraphQL) |
| V4.4 | WebSocket | Origin check, auth on connect, message authorisation | Manual (if WebSocket) | Connection tests |

### V5 — File Handling

| Ref | Objective | Method | Tool | Evidence |
|---|---|---|---|---|
| V5.2 | Upload and content | Size/type/content validation; storage outside webroot; no execution | Manual (lab) | Upload tests |
| V5.3 | File storage | Key structure, permissions, direct access | Manual + config | Storage config |
| V5.4 | Download | Authorisation on download; no path traversal | `api-security-tester` | Request + denial |

### V6 — Authentication

Full procedure: `standards/AUTHENTICATION_TESTING.md`.

| Ref | Section | BloomCore test |
|---|---|---|
| V6.1 | Authentication documentation | Review documented vs actual |
| V6.2 | Password security | Policy, hashing algorithm, reset flow |
| V6.3 | General authentication security | Enumeration, lockout, credential handling |
| V6.4 | Factor lifecycle and recovery | MFA enrol/verify/recover/remove |
| V6.5 | MFA requirements | Which roles require MFA; enforcement |
| V6.6 | Out-of-band mechanisms | OTP delivery and validation |
| V6.7 | Cryptographic authentication | If in-house: protocol review |
| V6.8 | Identity provider | IdP configuration, claim validation |

### V7 — Session Management

| Ref | Section | BloomCore test |
|---|---|---|
| V7.2 | Fundamental session security | Entropy, fixation resistance |
| V7.3 | Timeout | Idle and absolute |
| V7.4 | Termination | Logout, logout-all, password change, admin disable |
| V7.5 | Session abuse defences | CSRF, concurrent sessions, binding |
| V7.6 | Federated re-authentication | Re-auth with IdP |

### V8 — Authorization

| Ref | Section | BloomCore test |
|---|---|---|
| V8.1 | Authorization documentation | Role/permission matrix exists and matches code |
| V8.2 | General authorization design | Deny by default; server-side; tenant derivation |
| V8.3 | Operation-level authorization | Every sensitive operation tested per role |
| V8.4 | Other considerations | Object ownership, forced browsing, IDOR |

The tenant-isolation matrix in `standards/TENANT_ISOLATION_TESTING.md` is the
practical instrument for V8.2–V8.4 in a multi-tenant product.

### V9 — Self-contained Tokens

| Ref | Objective | Method | Evidence |
|---|---|---|---|
| V9.1 | Token source and integrity | Test signature validation, algorithm confusion, key handling | Modified tokens denied (lab) |
| V9.2 | Token content | No sensitive data in claims; expiry enforced | Decoded token + policy |

### V10 — OAuth and OIDC

Applies only when an external IdP or OAuth flow is used.

| Ref | Section | BloomCore test |
|---|---|---|
| V10.1 | Generic security | State parameter, PKCE, redirect URI allow-list |
| V10.2 | Client | Client secret handling, token storage |
| V10.3 | Resource server | Token validation (iss, aud, exp) |
| V10.4 | Authorization server | Only if BloomCore runs one |
| V10.5–V10.7 | OIDC client/provider/consent | Consent, scopes, claim validation |

### V11 — Cryptography

| Ref | Objective | Method | Evidence |
|---|---|---|---|
| V11.1 | Inventory and documentation | List every cryptographic use | Inventory doc |
| V11.2 | Secure implementation | No custom crypto; library use reviewed | Code refs |
| V11.3 | Algorithms | Approved algorithms only | Config + code |
| V11.4 | Hashing | Password hashing params; integrity hashing | Config |
| V11.5 | Random values | CSPRNG for tokens, sessions, keys | Code refs |
| V11.6 | Public key | Key size, storage, rotation | Config |
| V11.7 | In-use data | Memory handling where relevant | Code review |

### V12 — Secure Communication

| Ref | Objective | Method | Tool | Evidence |
|---|---|---|---|---|
| V12.1 | TLS guidance | Version, ciphers, certificate | Config + live check | Test output |
| V12.2 | HTTPS for external services | Redirect, HSTS, no mixed content | ZAP passive | Headers |
| V12.3 | Service-to-service | mTLS or authenticated internal channels | Config review | Config refs |

### V13 — Configuration

| Ref | Objective | Method | Tool | Evidence |
|---|---|---|---|---|
| V13.1 | Configuration documentation | Documented, environment-separated | Review | Doc + config |
| V13.2 | Backend communication | Internal service auth, no debug endpoints exposed | Review | Config |
| V13.3 | Secret management | Secret manager, no secrets in source/artifacts | Trivy secret + gitleaks | Scan output |
| V13.4 | Information leakage | No debug, stack traces, version banners | ZAP passive + manual | Responses |

### V14 — Data Protection

| Ref | Section | BloomCore test |
|---|---|---|
| V14.1 | Data protection documentation | Classification and retention documented |
| V14.2 | General data protection | Minimisation, access control, encryption |
| V14.3 | Client-side data protection | No sensitive data in local/session storage or browser cache |

### V15 — Secure Coding and Architecture

| Ref | Section | BloomCore test |
|---|---|---|
| V15.1 | Documentation | Architecture and threat model exist |
| V15.2 | Architecture and dependencies | Supply-chain review, dependency scan |
| V15.3 | Defensive coding | Centralised controls, no duplicated ad-hoc checks |
| V15.4 | Safe concurrency | Race and invariant tests (`financial-integrity-tester`) |

### V16 — Security Logging and Error Handling

| Ref | Section | BloomCore test |
|---|---|---|
| V16.1 | Logging documentation | What is logged and retained |
| V16.2 | General logging | No secrets or excessive personal data in logs |
| V16.3 | Security events | Auth, authorisation, privilege changes logged |
| V16.4 | Log protection | Integrity, access control, retention |
| V16.5 | Error handling | No leakage; consistent error handling |

### V17 — WebRTC

Applies only if the application uses WebRTC. If not: `Not applicable`, with the
reason recorded (no WebRTC in the product profile).

## Status rules

- `Pass` requires the evidence column to be filled with a real artefact.
- `Fail` requires a finding ID.
- `Not applicable` requires a reason.
- Missing rows are `Not tested`, never `Pass`.
- Do not state a compliance claim. State which requirements were verified and
  which were not.
