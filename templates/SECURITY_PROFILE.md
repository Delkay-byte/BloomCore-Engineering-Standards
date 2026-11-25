# Security profile — [PRODUCT]

**Status:** TEMPLATE. Replace every bracketed item with verified evidence.
**Evidence labels:** `Verified in code`, `Verified in config`, `Verified in live environment`, `Approved product rule`, `Assumption`, `Unknown`.
**Standard:** BloomCore v1.0 (`BC-SEC-STD-001`).

## Ownership

- Product owner / technical owner / deployment owner: [names or roles]
- Emergency contact route: [internal route; no personal secrets]
- Last reviewed: [date] · Reviewer: [name]

## Purpose and users

- Purpose and boundaries: [what the product does and does not do]
- User types and roles: [anonymous, worker, administrator, platform owner, etc.]
- Privileged operators and separation of duties: [verified]

## Actual architecture

- Frontend / backend / API style: [verified paths]
- Database, queue/cache, file storage, identity provider: [verified]
- Hosting, DNS, CDN/WAF, production domains and origin exposure: [verified with source]
- Deployment pipeline and environments: [verified]
- External providers and data each receives: [verified; no tracking SDKs]

## Data classification

| Class | Examples | Storage | Access | Retention |
|---|---|---|---|---|
| Public | [ ] | [ ] | [ ] | [ ] |
| Internal/confidential | [ ] | [ ] | [ ] | [ ] |
| Personal/financial | [ ] | [ ] | [ ] | [ ] |
| Authentication/secret | [type and location category only] | [ ] | [ ] | [ ] |

Never record secret values, production connection strings or customer records here.

## Business-critical operations and invariants

- Operation / invariant: [name]. Enforced by: [server component + test path]. Failure behaviour: [verified].

## Boundaries and trust

- Trust boundaries: [diagram path]
- Third-party crossings: [provider, data, direction, authentication/signature]
- Target ASVS level and rationale: [L1/L2/L3]

## Authentication and tenancy

- Session model, cookie attributes, MFA, recovery: [verified]
- Tenant/branch scope derivation and enforcement: [verified]

## Recovery and residual risk

- Backups, restore drill date, RTO/RPO: [verified or Unknown]
- Logging, monitoring, alerts and redaction: [verified]
- Accepted residual risks and owner approval: [risk, owner, expiry]
