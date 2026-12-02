# Infrastructure, resilience and recovery — full procedure

Companion to `skills/bloomcore-infrastructure-security`.

## Scope note

Most of this is configuration review and operational verification. It is not
scanning. Where a check requires a live operational exercise (restore drill),
record `Not tested` unless one has genuinely been performed.

## 1. Database

| # | Check | How | Evidence |
|---|---|---|---|
| 1.1 | Not publicly reachable | Network config / DNS | Config ref |
| 1.2 | Least-privilege app identity | Grants inspection | Grant listing |
| 1.3 | Separate identities per service | Config | Config refs |
| 1.4 | Row-level security where relied upon | Schema inspection | Policy definitions |
| 1.5 | Backups enabled and encrypted | Provider config | Config ref |
| 1.6 | Backup access restricted | IAM / policy | Policy ref |
| 1.7 | Migration review process | Repo process | Evidence of review |
| 1.8 | Destructive migrations gated | CI review | CI config |

## 2. Secrets

| # | Check | Evidence |
|---|---|---|
| 2.1 | Stored in a secret manager | Config ref |
| 2.2 | Not in source, frontend vars, or build artefacts | Scan output |
| 2.3 | Rotation procedure exists | Document |
| 2.4 | Rotation exercised at least once | Recorded exercise |
| 2.5 | Access logged | Log sample |
| 2.6 | No secret in CI logs | CI config + sample log |

## 3. Storage

| # | Check | Evidence |
|---|---|---|
| 3.1 | Buckets/containers private by default | Policy config |
| 3.2 | No public listing | Policy config |
| 3.3 | Object keys include tenant scope where applicable | Key examples |
| 3.4 | Signed URL expiry short | Code ref |
| 3.5 | Deletion actually deletes | Test in lab |

## 4. TLS and headers

| # | Check | Evidence |
|---|---|---|
| 4.1 | TLS 1.2+ only | Configuration / scan |
| 4.2 | Strong cipher suite | Configuration |
| 4.3 | HSTS with appropriate max-age | Header capture |
| 4.4 | CSP present and meaningful | Header capture |
| 4.5 | `X-Content-Type-Options: nosniff` | Header capture |
| 4.6 | `Referrer-Policy` set | Header capture |
| 4.7 | No mixed content | Page scan |

## 5. Rate limiting and exposure

| # | Check | Evidence |
|---|---|---|
| 5.1 | Auth endpoints rate-limited | Config / test (lab) |
| 5.2 | OTP and reset rate-limited | Config / test |
| 5.3 | Exports and expensive endpoints limited | Config |
| 5.4 | Debug endpoints not public | Probe from outside |
| 5.5 | Admin interfaces not public | Network config |
| 5.6 | Origin not directly reachable if CDN/WAF intended | DNS + network check |

Verify 5.6 against actual DNS and provider configuration. Do not assume that
"we have a CDN" means the origin is protected.

## 6. Logging and monitoring

| # | Check | Evidence |
|---|---|---|
| 6.1 | Structured logs with correlation IDs | Sample |
| 6.2 | Auth failures alertable | Alert config |
| 6.3 | Privilege changes logged | Log sample |
| 6.4 | Cross-tenant denials logged | Log sample |
| 6.5 | Unusual exports logged | Log sample |
| 6.6 | Rate-limit spikes alertable | Alert config |
| 6.7 | Provider failures alertable | Alert config |
| 6.8 | Alert routing known and tested | Runbook |

## 7. Incident detection and response

| # | Check | Evidence |
|---|---|---|
| 7.1 | Documented IR procedure | Document |
| 7.2 | Roles and contact route defined | Document |
| 7.3 | Containment actions available | Runbook steps |
| 7.4 | Evidence preservation possible | Log retention |
| 7.5 | Post-incident review process | Document |

## 8. Recovery (do not skip)

| # | Check | Evidence |
|---|---|---|
| 8.1 | RTO/RPO defined with the owner | Document |
| 8.2 | Restore drill performed | Date + result |
| 8.3 | Restored application healthy | Drill notes |
| 8.4 | Data integrity verified after restore | Drill notes |
| 8.5 | Drill repeated at a documented cadence | Schedule |

> A backup existing is not proof that the application can be restored. Without a
> completed drill with notes, 8.2–8.5 are `Not tested`.

## Running a drill

Requires explicit authorisation and a maintenance window. A failed restore
attempt on production is an outage, not a test.

1. Choose a non-production environment that mirrors production.
2. Record the backup used (timestamp, size, source).
3. Restore into a clean environment.
4. Start the application and run a smoke test.
5. Verify data integrity on a sample of records.
6. Record timings against RTO/RPO.
7. Destroy the restored environment.
8. Record the result and any gaps.

An untested recovery path is an unproven recovery path.
