# 01 — Security assessment plan

**Assessment ID:** `BC-SAT-YYYY-NNN`
**Application:** [name]
**Prepared by:** [operator] · **Date:** [YYYY-MM-DD]
**Authorisation record:** `assessments/<ID>/scope.json`

**Status:** TEMPLATE. Complete every section; write `Unknown` where you cannot
verify rather than leaving it blank or guessing.

## 1. Purpose and decision this assessment supports

- What decision will this assessment inform? [release / remediation planning / baseline]
- What would make this assessment not worthwhile? [e.g. no owner available to act]

## 2. Scope

- Repository and commit: [URL @ hash]
- Environments and hosts: [from the scope record — do not restate differently]
- Environment profile: [local / staging / production]
- In scope: [modules, endpoints, roles, data classes]
- Explicitly out of scope: [list, with reason]

## 3. Risk context

- Data classes handled: [from the project profile]
- Tenancy model: [single / business / branch]
- Financial records: [yes/no — and whether the app settles funds]
- Internet-facing: [yes/no]
- Target ASVS level: [L1/L2/L3] and rationale

## 4. Module selection

| Module | Selected | Reason | Skill |
|---|---|---|---|
| Source static | [ ] | | `bloomcore-semgrep-review` |
| Dependencies | [ ] | | `bloomcore-trivy-scanning` |
| Secrets | [ ] | | `bloomcore-trivy-scanning` |
| Container | [ ] | | `bloomcore-trivy-scanning` |
| IaC | [ ] | | `bloomcore-trivy-scanning` |
| DAST passive | [ ] | | `bloomcore-zap-testing` |
| API | [ ] | | `bloomcore-api-security-testing` |
| Authentication | [ ] | | `bloomcore-authentication-testing` |
| Tenant isolation | [ ] | mandatory when tenancy enabled | `bloomcore-tenant-isolation-testing` |
| Financial integrity | [ ] | mandatory when financial records | `bloomcore-financial-integrity-testing` |
| Data protection | [ ] | | `bloomcore-data-protection-testing` |
| Infrastructure | [ ] | | `bloomcore-infrastructure-security` |
| Nuclei | [ ] | staging only | `bloomcore-nuclei-testing` |
| Strix | [ ] | written approval required | `bloomcore-strix-testing` |

Modules deliberately **not** selected: [list with reasons]

## 5. Test accounts and data

| Role | Identifier reference | Tenant | Notes |
|---|---|---|---|
| | | | |

Data handling: [synthetic only / approved anonymised subset]
Cleanup plan: [what is created, and how it is removed]

## 6. Rate and safety limits

From the scope record: [requests/second, concurrency, max duration]
Emergency stop: [procedure and contact]

## 7. Schedule

| Stage | Planned date | Environment | Duration |
|---|---|---|---|
| Source and dependency scans | | local | |
| Passive DAST | | | |
| Specialist testing | | | |
| Report | | | |

## 8. Deliverables

- Findings register (JSON + register table)
- ASVS and WSTG matrices
- Specialist module reports
- Remediation plan
- Final report with disclaimer

## 9. Assumptions and unknowns

| Item | Class (assumption / unknown) | Impact if wrong |
|---|---|---|
| | | |

## 10. Authorisation confirmation

- Authoriser: [name, role] · Date: [ ]
- Operator: [name] · Date: [ ]
- This plan matches the scope record: [yes/no — reconcile before starting]
