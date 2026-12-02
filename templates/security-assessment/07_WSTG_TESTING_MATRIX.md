# 07 — WSTG testing matrix

**Application:** [ ] · **Environment:** [ ] · **Commit:** [ ]
**Status:** TEMPLATE. Full mapping: `standards/WSTG_MAPPING.md`.
Reference: OWASP WSTG v4.2, https://wstg.owasp.org/

## Rules

- Status: `Pass`, `Fail`, `Not applicable`, `Not tested`, `Unable to verify`.
- A row without a method and an environment is not a test result.
- Do not claim "WSTG complete". Claim which tests were performed.

## Category summary

| Category | Total tests in v4.2 | Tested | Pass | Fail | N/A | Not tested |
|---|---|---|---|---|---|---|
| INFO — Information Gathering | 9 | | | | | |
| CONF — Configuration and Deployment | 14 | | | | | |
| IDNT — Identity Management | 5 | | | | | |
| ATHN — Authentication | 13 | | | | | |
| ATHZ — Authorization | 5 | | | | | |
| SESS — Session Management | 11 | | | | | |
| INPV — Input Validation | 27 | | | | | |
| ERRH — Error Handling | 1 | | | | | |
| CRYP — Weak Cryptography | 4 | | | | | |
| BUSL — Business Logic | 11 | | | | | |
| CLNT — Client-side | 20 | | | | | |
| APIT — API Testing | 10 | | | | | |
| WASM — WebAssembly | 6 | | | | | |
| **Total** | **136** | | | | | |

## Priority tests (Tier 1)

| Test ID | Objective | Method performed | Environment | Status | Finding |
|---|---|---|---|---|---|
| WSTG-ATHZ-01 | Directory traversal / authorisation bypass | | | | |
| WSTG-ATHZ-02 | Bypassing authorization schema | | | | |
| WSTG-ATHZ-03 | Privilege escalation | | | | |
| WSTG-ATHZ-04 | Insecure direct object references | | | | |
| WSTG-ATHN-01 | Credentials over encrypted channel | | | | |
| WSTG-ATHN-02 | Default credentials | | | | |
| WSTG-ATHN-03 | Lockout mechanism | | | | |
| WSTG-ATHN-04 | Bypassing authentication schema | | | | |
| WSTG-ATHN-05 | Remember password / weak recovery | | | | |
| WSTG-ATHN-07 | Weak password policy | | | | |
| WSTG-ATHN-09 | Weak password change/reset | | | | |
| WSTG-SESS-01 | Session token in URL | | | | |
| WSTG-SESS-02 | Cookie attributes | | | | |
| WSTG-SESS-03 | Session fixation | | | | |
| WSTG-SESS-04 | Exposed session variables | | | | |
| WSTG-SESS-05 | CSRF | | | | |
| WSTG-SESS-06 | Logout invalidation | | | | |
| WSTG-SESS-07 | Session timeout | | | | |
| WSTG-BUSL-01 | Business logic data validation | | | | |
| WSTG-BUSL-04 | Process timing | | | | |
| WSTG-BUSL-05 | Function-use limits | | | | |
| WSTG-BUSL-06 | Circumvention of workflow | | | | |

## Tier 2 and 3

Add rows for the tests you actually performed, using the same columns. For tests
you deliberately skipped, add the row with `Not tested` and the reason — a skipped
test that is not recorded looks like coverage.

## Verified / not verified statement

Which categories were tested, which were not, and why. Do not claim completeness.
