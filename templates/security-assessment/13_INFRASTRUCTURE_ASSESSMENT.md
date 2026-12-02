# 13 — Infrastructure assessment

**Application:** [ ] · **Environment:** [ ] · **Date:** [ ]
**Status:** TEMPLATE. Full procedure: `standards/INFRASTRUCTURE_SECURITY.md`.

## Database

| Check | Result | Evidence | Status |
|---|---|---|---|
| Not publicly reachable | | | |
| Least-privilege app identity | | | |
| Separate identities per service | | | |
| RLS where relied upon | | | |
| Backups enabled + encrypted | | | |
| Backup access restricted | | | |
| Migration review process | | | |

## Secrets

| Check | Result | Evidence | Status |
|---|---|---|---|
| In a secret manager | | | |
| Not in source/artefacts | | | |
| Rotation procedure exists | | | |
| Rotation exercised | | | |
| Access logged | | | |

## Storage

| Check | Result | Evidence | Status |
|---|---|---|---|
| Private by default | | | |
| No public listing | | | |
| Keys include tenant scope | | | |
| Signed URL expiry short | | | |

## TLS and headers

| Check | Result | Evidence | Status |
|---|---|---|---|
| TLS 1.2+ | | | |
| Strong ciphers | | | |
| HSTS | | | |
| CSP | | | |
| `X-Content-Type-Options` | | | |
| `Referrer-Policy` | | | |
| No mixed content | | | |

## Exposure and rate limiting

| Check | Result | Evidence | Status |
|---|---|---|---|
| Auth endpoints rate limited | | | |
| OTP/reset rate limited | | | |
| Expensive endpoints limited | | | |
| Debug endpoints not public | | | |
| Admin interfaces not public | | | |
| Origin not directly reachable (if CDN/WAF) | | | |

## Monitoring

| Check | Result | Evidence | Status |
|---|---|---|---|
| Structured logs + correlation | | | |
| Auth-failure alerts | | | |
| Privilege-change logging | | | |
| Cross-tenant denial logging | | | |
| Alert routing tested | | | |

## Recovery

| Check | Result | Evidence | Status |
|---|---|---|---|
| RTO/RPO defined | | | |
| Restore drill performed (date) | | | |
| Restored app healthy | | | |
| Data integrity verified | | | |

> A backup that exists is not proof of recoverability. Without a completed drill
> with notes, the recovery rows are `Not tested`.

## Findings

| ID | Title | Severity | Status |
|---|---|---|---|
| | | | |
