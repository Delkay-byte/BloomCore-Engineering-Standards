---
name: bloomcore-infrastructure-security
description: Assess infrastructure, resilience and recovery — database security, secrets, storage, TLS, headers, rate limiting, exposure, monitoring, incident response and restore evidence.
---

# Infrastructure, resilience and recovery

Application defects are only part of the picture. This skill covers the
environment the application runs in, and — critically — whether it can be
recovered.

Full procedure: `standards/INFRASTRUCTURE_SECURITY.md`.

## What to check

**Database**
- Network reachability: not publicly accessible.
- Privileges: application identity is least-privilege, not the owner or superuser.
- Separate identities per service.
- Row-level security or equivalent, where the architecture relies on it.
- Backups: encrypted, access-controlled, and separate from the primary.
- Migrations reviewed for destructive operations and privilege changes.

**Application secrets**
- Stored in a secret manager or a controlled environment, never in source or
  frontend variables.
- Rotation procedure exists and has been exercised.
- Access is logged.
- No secret in a build artifact, container layer, or CI log.

**Storage**
- Buckets private by default.
- Object keys include tenant scope where applicable.
- Signed URLs have short expiry and appropriate scope.
- No public listing.

**TLS and headers**
- TLS version and cipher configuration.
- HSTS, and correct `includeSubDomains` where applicable.
- Security headers: CSP, `X-Content-Type-Options`, `Referrer-Policy`,
  frame-ancestors.
- No mixed content.

**Rate limiting and exposure**
- Login, OTP, password reset, registration, exports and expensive endpoints are
  rate-limited.
- Management interfaces and debug endpoints are not publicly reachable.
- Origin is not directly reachable, bypassing the CDN/WAF, if that is the design.
- Verified, not assumed: check the actual DNS and provider configuration.

**Logging and monitoring**
- Structured logs with correlation IDs.
- Alerts for repeated auth failures, privilege changes, cross-tenant denials,
  unusual exports, rate-limit spikes, provider failures.
- Alert routing is known and tested.
- Logs are retained and protected.

**Incident detection and response**
- A documented procedure with roles and a contact route.
- Containment actions available: revoke sessions, disable credentials, restrict
  endpoints.
- Evidence preservation is possible (logs not overwritten too quickly).

**Recovery — the part people skip**
- RTO and RPO defined with the product owner, not invented after an incident.
- Backup restoration exercised, with a date and result recorded.
- Restoration verified to produce a working application, not just a restored file.
- Post-incident review process with corrective actions.

> A backup existing is not proof that the application can be restored. Require
> evidence of a restoration exercise: a date, what was restored, and whether the
> application came back healthy.

## Assessment approach

This is mostly configuration review and operational verification, not scanning.

- Trivy `config` covers IaC misconfiguration.
- Provider consoles and configuration files cover the rest.
- Restoration exercises are scheduled operational tests, not something you run
  during an assessment. If none has been done, record `Not tested` and say so.

## Rules

- Read configuration; do not change it.
- Do not run restoration drills without explicit authorisation and a maintenance
  window; a failed restore attempt on production is an outage.
- Do not test DDoS protection by attacking it.

## Related

- `bloomcore-trivy-scanning` — IaC and container checks.
- `bloomcore-data-protection-testing` — data classification and encryption.
- `templates/security-assessment/13_INFRASTRUCTURE_ASSESSMENT.md`
