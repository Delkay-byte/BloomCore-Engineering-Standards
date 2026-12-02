---
name: bloomcore-tenant-isolation-testing
description: Test multi-business and cross-branch isolation — authorisation at the data layer, identifier manipulation, and leakage through exports, search, jobs, storage and caches.
---

# Tenant isolation testing

The highest-impact defect class in a multi-tenant product: one gap exposes every
customer at once.

Full procedure: `standards/TENANT_ISOLATION_TESTING.md`.

## The invariant

Tenant scope is derived from the authenticated session and enforced on the server
and at the data-access layer. It is never taken from a request parameter, a
client-side filter, or a hidden field.

## Build the matrix first

Rows: every role. Columns: every resource family. Cell values:

- `same` — may access within their tenant
- `other-tenant` — must be denied
- `other-branch` — must be denied unless cross-branch is legitimately allowed
- `no-claim` — must be denied when the tenant claim is absent

Test at least one cell per row and column. Record untested cells explicitly.

## Attempts per resource family

1. Read by the other tenant's real id.
2. Read by guessed/sequential id.
3. List with filters pointing at the other tenant.
4. Sort/pagination cursors that cross the boundary.
5. Create with a foreign tenant id in the body.
6. Update/delete another tenant's object.
7. Export/download by id or direct storage URL.

## The areas that are usually missed

| Area | Why it leaks |
|---|---|
| Exports and reports | Different query path from the list endpoint; tenant filter omitted |
| Search | Shared index; counts and highlights leak |
| Background jobs | "Process all" jobs must scope to the triggering tenant |
| File storage | Object key omits tenant; signed URL bypasses app check |
| Caches | Key is record id only, so another tenant gets the cached body |
| Database | Query lacks the tenant predicate; connection has broad privileges |
| Support access | Impersonation not attributed to the real actor in the audit log |

## Evidence

A cross-tenant finding needs: identity A (role, tenant), the request, and a
response field that could only belong to B (a synthetic name, a seeded count).
Redact actual values; keep the structural proof.

## Severity

| Situation | Severity |
|---|---|
| Any authenticated user reads another tenant's data | Critical |
| Requires an unusual role or condition to reach another tenant | High |
| Leaks metadata only (counts, titles) | Medium |

## Rules

- Synthetic tenants only.
- Large-scale enumeration in the local lab, not staging.
- Report a suspected leak to the authoriser immediately.

## Related

- `bloomcore-api-security-testing` — the request-level mechanics.
- `bloomcore-data-protection-testing` — what data classes matter.
- `standards/TENANT_ISOLATION_TESTING.md` — full checklist.
