# 12 — Data-protection assessment

**Application:** [ ] · **Environment:** [ ] · **Date:** [ ]
**Status:** TEMPLATE. Full procedure: `standards/DATA_PROTECTION_TESTING.md`.

## Data inventory

| Field / asset | Class | Stored | Encrypted | Who can read | Retention |
|---|---|---|---|---|---|
| | | | | | |

## Excessive exposure

| Check | Result | Status |
|---|---|---|
| No fields beyond need | | |
| No internal identifiers | | |
| Errors do not echo input | | |
| Pagination does not leak cross-tenant totals | | |

## Access control

| Check | Result | Status |
|---|---|---|
| Personal fields role + tenant gated | | |
| Documents consistent across API/URL/signed URL | | |
| Exports scoped and audited | | |
| Search does not surface hidden records | | |
| Reports respect role and tenant | | |

## Retention and deletion

| Check | Result | Status |
|---|---|---|
| Retention defined per class | | |
| Retention implemented | | |
| Deletion removes derivatives | | |
| Soft-deleted not retrievable | | |
| Legal hold mechanism (if applicable) | | |

## Logging and leakage

| Check | Result | Status |
|---|---|---|
| No secrets in logs | | |
| Personal data minimised | | |
| No stack traces in errors | | |
| Log retention/access controlled | | |
| Analytics pipelines exclude raw personal data | | |

## Encryption

| Layer | Result | Status |
|---|---|---|
| TLS version and config | | |
| HSTS | | |
| Database at rest | | |
| Backups encrypted | | |
| Object storage encrypted + private | | |
| Key management | | |

## Findings

| ID | Title | Severity | Status |
|---|---|---|---|
| | | | |

## Legal note

Technical observations above. Legal conclusions (data-protection law, lawful
basis, cross-border transfer compliance) are **not** made here and require
qualified counsel. Do not write compliance conclusions in this document.
