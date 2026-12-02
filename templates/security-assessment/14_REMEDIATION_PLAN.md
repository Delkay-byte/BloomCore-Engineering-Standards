# 14 — Remediation plan

**Assessment ID:** [ ] · **Application:** [ ] · **Date:** [ ]
**Status:** TEMPLATE. Procedure: `standards/REMEDIATION_AND_RETEST.md`.

## Decisions

| Finding | Severity | Decision | Owner | Due | Compensating control | Expiry |
|---|---|---|---|---|---|---|
| | | fix now / schedule / accept / false positive / defer | | | | |

Decision rules:

- Critical/high: fix before release, or accept in writing with a compensating
  control and an expiry.
- Medium: scheduled backlog with an owner and a due date.
- An acceptance without an owner and an expiry is not an acceptance.

## Per-finding remediation

### [Finding ID] — [Title]

- **Root cause:** [one sentence]
- **Fix description:** [what will change and where]
- **Coverage:** [all call sites / endpoints / jobs affected]
- **Bypass paths checked:** [list]
- **Regression test:** [path::name]
- **Owner:** [ ] · **Due:** [ ]
- **Verification step:** [exact retest planned]
- **Risk if delayed:** [ ]

## Sequencing

Order by exploitability and by shared root cause. Fixing one helper may close
several findings; group those.

| Order | Findings addressed | Change | Dependency |
|---|---|---|---|
| 1 | | | |

## What will not be fixed

| Finding | Why | Accepted by | Expiry | Reassessment trigger |
|---|---|---|---|---|
| | | | | |

## Release gate impact

- Blocking release: [findings]
- Release with acceptance: [findings + approvals]
- Safe to defer: [findings]
