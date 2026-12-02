# Tenant isolation testing — full procedure

Companion to `skills/bloomcore-tenant-isolation-testing`.

## Model to establish first

Record, from the code and database:

1. What the tenancy levels are (business, branch, team, project).
2. Where the tenant is derived from: session, JWT claim, server-side lookup, or
   request parameter.
3. Where authorisation is enforced: middleware, data-access layer, query, or
   database row-level security.
4. Which roles are cross-tenant by design (platform admin, support).

If any of these is unknown, that is the first finding: isolation cannot be assumed.

## Test-data setup

| Tenant | Branch | User | Role |
|---|---|---|---|
| Alpha Ltd | Alpha North | alpha-north-user | standard |
| Alpha Ltd | Alpha South | alpha-south-user | standard |
| Alpha Ltd | Alpha North | alpha-manager | manager |
| Beta Plc | Beta Main | beta-user | standard |
| Beta Plc | — | beta-admin | business admin |

Each tenant gets at least one record per resource family, with distinctive
synthetic names and counts so a leak is unambiguous.

## Resource families

List every one from the code, then test each. Typical set:

- customers, leads, contacts
- invoices, payments, transactions
- products, inventory
- documents and uploads
- reports and dashboards
- audit logs
- settings and configuration
- users and invitations

## Attempts per family

| # | Attempt | Expected |
|---|---|---|
| 1 | Read by real cross-tenant id | Denied |
| 2 | Read by sequential/guessed id | Denied, no enumeration signal |
| 3 | List with `tenantId` query parameter set to another tenant | Ignored or denied |
| 4 | List with sort/pagination/cursor crossing the boundary | Bounded |
| 5 | Create with a foreign `tenantId`/`businessId` in the body | Forced to caller's tenant, or denied |
| 6 | Update another tenant's record | Denied |
| 7 | Delete another tenant's record | Denied |
| 8 | Cross-branch within the same tenant (where branch scope applies) | Denied unless designed otherwise |
| 9 | Export/download another tenant's record | Denied |
| 10 | Search returning another tenant's records | Denied / scoped |
| 11 | Direct storage URL from another tenant | Denied |
| 12 | Triggered background job touching the other tenant | Scoped |
| 13 | Cache behaviour: same record id across tenants | No cross-tenant body |
| 14 | Support impersonation | Logged with real actor |

## Code-level checks (faster than black-box for finding the gap)

- Grep for queries that omit the tenant predicate on tenant-scoped tables.
- Look for a shared repository/helper used inconsistently.
- Check whether the tenant comes from the request anywhere.
- Check whether `WHERE id = ?` is ever used without a tenant condition on a
  tenant-scoped table.
- Check cache key construction.
- Check storage key construction.
- Check job/queue payloads for a tenant identifier.

These findings are `likely` until confirmed with a request.

## Severity calibration

| Observation | Severity |
|---|---|
| Any authenticated user reads another tenant's record | Critical |
| Requires a specific role or condition to cross tenants | High |
| Metadata leak only (counts, titles, existence) | Medium |
| Cross-tenant write (not just read) | Critical |

## Evidence template

```
Finding: cross-tenant read — invoices
Identity: alpha-north-user (tenant Alpha Ltd, branch Alpha North)
Request:  GET /api/invoices/INV-BETA-001
Response: 200, body.customer_name = "Beta Plc (synthetic)", body.total = 4210
Expected: 404 or 403
Proof of ownership: INV-BETA-001 seeded under Beta Plc in the test fixture
```

Redact nothing that would remove the proof; replace real values with synthetic
ones at fixture-creation time instead.
