# 10 — Tenant-isolation assessment

**Application:** [ ] · **Environment:** [ ] · **Date:** [ ]
**Status:** TEMPLATE. Full procedure: `standards/TENANT_ISOLATION_TESTING.md`.

## Model (from code)

- Tenancy levels: [ ]
- Tenant derived from: [session / claim / request — name the code location]
- Enforcement point: [middleware / data layer / query / RLS]
- Cross-tenant roles by design: [ ]
- Central helper or duplicated checks: [ ]

## Test tenants

| Tenant | Branch | User | Role |
|---|---|---|---|
| | | | |

## Isolation matrix

Rows: role. Columns: outcome expected.

| Role | same tenant | other branch | other tenant | no tenant claim |
|---|---|---|---|---|
| | | | | |

## Attempts per resource family

| Resource family | Read real id | Read guessed | List filter | Create foreign | Update | Delete | Export | Storage URL | Status |
|---|---|---|---|---|---|---|---|---|---|
| customers | | | | | | | | | |
| invoices | | | | | | | | | |
| documents | | | | | | | | | |
| reports | | | | | | | | | |
| audit logs | | | | | | | | | |

## The commonly-missed areas

| Area | Checked | Result |
|---|---|---|
| Export endpoint uses same scope as list | | |
| Search index scoped | | |
| Background job scoped to triggering tenant | | |
| Storage key includes tenant | | |
| Cache key includes tenant | | |
| Query always includes tenant predicate | | |
| Support impersonation attributed to real actor | | |

## Code-level observations

| Observation | File | Class (verified / assumption) |
|---|---|---|
| | | |

## Findings

| ID | Title | Severity | Status |
|---|---|---|---|
| | | | |

## Cleanup

Test accounts and records removed: [ ] Date: [ ]
