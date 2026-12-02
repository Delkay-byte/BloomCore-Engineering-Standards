# 08 — Authentication and session assessment

**Application:** [ ] · **Environment:** [ ] · **Date:** [ ]
**Status:** TEMPLATE. Full procedure: `standards/AUTHENTICATION_TESTING.md`.

## Accounts used

| Role | Identifier reference | Tenant | MFA |
|---|---|---|---|
| | | | |

## Results

| # | Test | Method | Result | Status | Finding |
|---|---|---|---|---|---|
| R1.1 | Duplicate registration | | | | |
| R1.5 | Verification token predictability | | | | |
| R1.7 | Role field in registration ignored | | | | |
| L2.2 | Wrong password response | | | | |
| L2.3 | Non-existent account response parity | | | | |
| L2.5 | Lockout applied | | | | |
| P3.1 | Reset response parity | | | | |
| P3.3 | Reset token single use | | | | |
| P3.5 | Reset invalidates sessions | | | | |
| M4.2 | MFA code replay | | | | |
| M4.7 | MFA removal with stolen session | | | | |
| S5.2 | Session fixation | | | | |
| S5.3 | Cookie attributes | | | | |
| S5.5 | Idle timeout | | | | |
| S5.7 | Logout invalidates server session | | | | |
| S5.10 | Admin disable revokes session | | | | |
| S5.13 | CSRF protection | | | | |
| T6.2 | Refresh rotation | | | | |
| T6.5 | JWT `alg: none` rejected | | | | |
| T6.7 | JWT claims validated | | | | |
| V7.1 | Role change mid-session | | | | |
| V7.2 | Step-up before sensitive action | | | | |

## Session attribute capture

Record observed `Set-Cookie` values with the value redacted:

```
Set-Cookie: <session-cookie-name>=<redacted>; Path=/; ...attributes...
```

Assess: `Secure` [ ], `HttpOnly` [ ], `SameSite=[ ]`, `Domain=[ ]`,
`Expires/Max-Age=[ ]`, `__Host-` prefix [ ].

## Findings summary

| ID | Title | Severity | Status |
|---|---|---|---|
| | | | |

## What was not tested

- [ ] [reason]

## Notes

[Anything the next reviewer needs: unusual flows, provider behaviour, environment
quirks.]
