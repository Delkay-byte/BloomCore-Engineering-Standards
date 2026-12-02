# Authentication and session testing — full procedure

Companion to `skills/bloomcore-authentication-testing`. This is the detailed
checklist.

## Preconditions

- Synthetic accounts for every role, in the local lab or staging.
- Email and SMS provider sandboxes or test mode.
- Access to the application's auth code for code-assisted tests.
- Scope record grants `active_nondestructive` for the environment in use.

## 1. Registration and account verification

| # | Test | Expected |
|---|---|---|
| 1.1 | Register with an existing email | Rejected, without confirming the account exists |
| 1.2 | Same email, different case / plus-addressing / whitespace | Consistent handling: no duplicate account or takeover |
| 1.3 | Verification token: reuse after use | Rejected |
| 1.4 | Verification token: expiry | Expired tokens rejected |
| 1.5 | Verification token: predictability | High entropy; not sequential or timestamp-derived |
| 1.6 | Register into a tenant/branch the user should not join | Rejected server-side |
| 1.7 | Register with a role field in the request | Ignored; role assigned server-side |

## 2. Login

| # | Test | Expected |
|---|---|---|
| 2.1 | Correct credentials | Session issued with correct attributes |
| 2.2 | Wrong password | Generic failure; no account-existence signal |
| 2.3 | Non-existent account | Same generic response as 2.2 |
| 2.4 | Timing comparison of 2.2 vs 2.3 | No meaningful difference |
| 2.5 | Repeated failures | Lockout/throttle applied |
| 2.6 | Lockout on a synthetic account | Cannot be used against a real user |
| 2.7 | Credentials in logs | Not logged |

## 3. Password policy and reset

| # | Test | Expected |
|---|---|---|
| 3.1 | Reset request for existing vs non-existing account | Same response |
| 3.2 | Reset token entropy | High; not guessable |
| 3.3 | Reset token single use | Rejected on second use |
| 3.4 | Reset token expiry | Expires quickly |
| 3.5 | Reset invalidates existing sessions | Yes |
| 3.6 | Password change requires current password | Yes |
| 3.7 | Password history / reuse policy | As documented |

## 4. MFA

| # | Test | Expected |
|---|---|---|
| 4.1 | Enrolment binds to the session's account | Cannot enrol to another account |
| 4.2 | Replay an already-used code | Rejected |
| 4.3 | Code from a different account | Rejected |
| 4.4 | Brute force within the window | Rate-limited |
| 4.5 | Recovery codes single use | Yes |
| 4.6 | Recovery weaker than primary | Not materially weaker |
| 4.7 | Remove MFA with a stolen session | Requires reauth or is blocked |
| 4.8 | MFA enforced for privileged roles | Yes, per policy |
| 4.9 | Bypass by calling an API directly | MFA enforced server-side |

## 5. Session management

| # | Test | Expected |
|---|---|---|
| 5.1 | Session identifier entropy | High |
| 5.2 | Fixation: pre-set identifier adopted | Not adopted; rotated on login |
| 5.3 | Cookie attributes | `Secure`, `HttpOnly`, `SameSite` per policy |
| 5.4 | Cookie scope | Host-only where possible; no overly broad `Domain` |
| 5.5 | Idle timeout | Enforced server-side |
| 5.6 | Absolute timeout | Enforced |
| 5.7 | Logout invalidates server-side session | Yes (not just cookie deletion) |
| 5.8 | Logout everywhere invalidates all sessions | Yes |
| 5.9 | Password change invalidates other sessions | Yes |
| 5.10 | Admin disables user: active session | Revoked promptly |
| 5.11 | Concurrent sessions | Enumerated/limited per policy |
| 5.12 | Session after privilege change | Scoped correctly; no cached stale privileges |
| 5.13 | CSRF on state-changing requests | Protected (token or appropriate `SameSite` + origin check) |

## 6. Tokens

| # | Test | Expected |
|---|---|---|
| 6.1 | Access token expiry enforced | Yes |
| 6.2 | Refresh rotation | New refresh token each use |
| 6.3 | Refresh reuse detection | Revokes the family |
| 6.4 | Revocation on logout | Yes |
| 6.5 | JWT: `alg: none` | Rejected |
| 6.6 | JWT: HS/RS key confusion | Rejected |
| 6.7 | JWT: `iss`, `aud`, `exp` validated | Yes |
| 6.8 | Token in URL query | Not used (leaks via logs/referrer) |

## 7. Privilege and step-up

| # | Test | Expected |
|---|---|---|
| 7.1 | Role change mid-session | New role not applied until reauth, or applied correctly with fresh authorisation |
| 7.2 | Step-up before sensitive action | Enforced server-side |
| 7.3 | Back-channel logout (IdP) | Session terminated |
| 7.4 | Impersonation/support access | Logged with the real actor |

## Evidence requirements

For each finding: the request(s), the response(s), the identity used, and the
observable difference that proves the claim. Redact token values; keep the header
names and the behavioural evidence.

## Common mistakes in this procedure

- Testing only the UI and concluding the API is protected.
- Testing as an admin and reporting that the flow works.
- Treating "the reset email arrived" as proof the reset is secure.
- Forgetting to check whether a fix invalidates sessions already issued.
