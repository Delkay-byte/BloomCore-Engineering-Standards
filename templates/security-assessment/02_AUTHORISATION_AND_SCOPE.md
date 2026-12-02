# 02 — Authorisation and scope record

This template mirrors the machine-readable scope record validated by
`bloomcore_sec.scope`. The JSON is authoritative; this document is the human
readable companion and the sign-off evidence.

**Assessment ID:** `BC-SAT-YYYY-NNN`
**Status:** TEMPLATE. This document has no force until signed.

## Machine-readable record

```bash
python -m bloomcore_sec scope new --out assessments/<ID>/scope.json --application "<App>"
python -m bloomcore_sec scope validate --record assessments/<ID>/scope.json
```

Both must pass before any target-reaching action. Paste the record path here:
`assessments/<ID>/scope.json`

## Human-readable scope

| Field | Value |
|---|---|
| Application | |
| Repository | |
| Commit / branch | |
| Environment profile | local / staging / production |
| Environments and hosts | |
| Testing window | from … to … |
| Rate limits | … rps, concurrency … |
| Expiry | |

## Authorised actions

| Action | Granted | Notes |
|---|---|---|
| `passive` | [ ] | read-only checks |
| `active_nondestructive` | [ ] | active scanning without state change |
| `active_intrusive` | [ ] | may write/modify; local lab or explicit staging approval |
| `destructive` | [ ] | local lab only; never staging or production |

## Explicitly prohibited

Record even where redundant:

- [ ] Denial of service / volumetric testing
- [ ] Credential stuffing / brute force
- [ ] Data deletion or modification of real records
- [ ] Testing third-party or payment-provider infrastructure
- [ ] Accessing another organisation's real data
- [ ] [other]

## Test accounts

| Role | Identifier reference | Tenant | MFA state |
|---|---|---|---|
| | | | |

Never record passwords or tokens here.

## Data handling

- Data used: [synthetic only / anonymised subset, approved by …]
- Evidence storage: [restricted location]
- Cleanup: [what and when]

## Emergency stop

- Trigger conditions: [list]
- Procedure: stop command → record → notify → preserve logs
- Contact: [role, route]

## Authorisation

I confirm I have the authority to authorise testing of the systems listed above,
within the stated scope, rate limits and time window.

- **Name:** [ ]
- **Role:** [ ]
- **Signature / written approval reference:** [ ]
- **Date:** [ ]

**Operator acknowledgement:** I will not exceed this scope, and I will stop on
any uncertainty.

- **Name:** [ ] · **Date:** [ ]

## Change log

Any change to scope requires a new signed record and a new expiry.

| Date | Change | Approved by |
|---|---|---|
| | | |
