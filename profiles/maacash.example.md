# MaaCash — example project security profile

**Status:** Example only. This is the first BloomCore profile, included to show
the shape of a real profile. Nothing here is a shared assumption: a second
application must create its own file with its own values.

**Application:** MaaCash · **Adopted standard:** `BC-SEC-STD-001` v1.0
**Profile prepared:** 2026-12-02 · **Last reviewed:** 2026-12-02
**Evidence class:** Values marked `assumption` have not been verified. Replace
them before running an assessment.

> This file contains no credentials, no production hostnames and no customer
> data. If a value would be sensitive, it belongs in the product's restricted
> documentation, not here.

## Classification

| Item | Value | Evidence |
|---|---|---|
| Application type | SaaS web + REST API | assumption |
| Internet-facing | Yes | assumption |
| Handles financial records | Yes | per product scope |
| Settles or holds funds | No — records and approvals, settlement handled externally | **must be confirmed before any financial-integrity test** |
| Personal data | Yes | assumption |
| Tenancy | Business → branch | assumption |
| Risk level | High | derived from the two rows above |

## Required modules

| Module | Required | Reason |
|---|---|---|
| `source_static` | Yes | codebase exists |
| `dependency_scan` | Yes | third-party dependencies |
| `secret_scan` | Yes | credentials present in configuration |
| `container_scan` | Yes | containerised deployment |
| `iac_scan` | Yes | infrastructure definitions in repo |
| `auth_testing` | Yes | authentication and MFA |
| `api_security` | Yes | REST API |
| `tenant_isolation` | Yes | multi-tenant |
| `financial_integrity` | Yes | financial records — **only after the settlement question is answered** |
| `data_protection` | Yes | personal data |
| `infrastructure` | Yes | hosted application |
| `dast_passive` | Yes | web application |
| `nuclei_targeted` | Optional | staging only |
| `strix_ai_pentest` | Optional | needs written approval and an LLM key |

## Business-critical workflows

| Workflow | Invariant to test | Rule source |
|---|---|---|
| Transaction creation | One record per submitted operation | **find in code** |
| Approval | Requires the correct role; single approval | **find in code** |
| Reversal | Role-gated; audit-attributed | **find in code** |
| Reconciliation report | Totals reconcile with source records | **find in code** |

The rules above are placeholders on purpose. A profile must not invent business
rules; the tester discovers them from the code and records them.

## Tenancy

- Levels: business, branch.
- Tenant derived from: `assumption — must be read from code`.
- Enforcement point: `assumption — must be confirmed (middleware / data layer / RLS)`.

Until these are confirmed, tenant isolation cannot be assessed. That is the first
task of the tenant-isolation module, not something to assume.

## Out of scope for this profile

- Payment-provider infrastructure testing.
- Volumetric load or DDoS testing.
- Third-party SaaS internals.

## Unknowns

- Whether the application holds or moves funds.
- Where tenant scope is enforced.
- WAF and bot protection coverage.
- Backup restore drill history.
- Data retention implementation.

## How to use this profile

1. Copy to `assessments/<ID>/project-profile.yaml` and fill the unknowns.
2. Use `required_modules` to select skills — do not run the optional modules
   without a separate decision.
3. Answer the settlement question before the financial-integrity module, because
   it changes what the findings mean.
