# Real-world scenario catalogue — [PRODUCT]

**Status:** TEMPLATE. Use synthetic identities and isolated services only.

For each scenario record: persona, preconditions, data, actions, expected state,
audit event, notification/integration, failure/retry behaviour and cleanup.

| ID | Persona | Scenario | Expected | Negative / abuse variant | Evidence | Status |
|---|---|---|---|---|---|---|
| SC-01 | new user | valid onboarding | [ ] | invalid input | [ ] | [ ] |
| SC-02 | normal user | refresh, second tab, back, double submit | [ ] | duplicate write | [ ] | [ ] |
| SC-03 | worker | connectivity lost before/during/after write | [ ] | reconnect, retries | [ ] | [ ] |
| SC-04 | two users | conflicting concurrent update | [ ] | one winner, no corruption | [ ] | [ ] |
| SC-05 | any | late, duplicate, out-of-order, expired request | [ ] | idempotent handling | [ ] | [ ] |
| SC-06 | low-privilege | changed object/tenant/branch/role/amount | [ ] | server denial + audit | [ ] | [ ] |
| SC-07 | low-privilege | direct privileged API invocation | [ ] | 403/404 | [ ] | [ ] |
| SC-08 | administrator | create, edit, approve, reverse, export, delete | [ ] | actual rule order | [ ] | [ ] |
| SC-09 | integration | provider timeout, malformed, reject, duplicate webhook | [ ] | no duplicate effect | [ ] | [ ] |
| SC-10 | any | empty, huge, invalid, long, Unicode input | [ ] | bounded validation | [ ] | [ ] |
| SC-11 | assistive user | small screen, keyboard, screen reader | [ ] | usable journey | [ ] | [ ] |
| SC-12 | abuse | rapid repeats of expensive/auth endpoint | [ ] | rate limit, no saturation | [ ] | [ ] |
| SC-13 | administrator | disable user with active session | [ ] | session revoked | [ ] | [ ] |
| SC-14 | operator | interrupted/restarted background job | [ ] | no duplicate irreversible effect | [ ] | [ ] |
| SC-15 | operator | failed migration / rollback | [ ] | recoverable, reconciled | [ ] | [ ] |

Add only workflows that actually exist in the product. Do not invent business rules.
