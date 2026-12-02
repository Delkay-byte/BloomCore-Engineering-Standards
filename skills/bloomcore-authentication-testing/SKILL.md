---
name: bloomcore-authentication-testing
description: Test authentication, session lifecycle, MFA, password recovery and privilege escalation — normal and adversarial workflows, with exact preconditions and evidence.
---

# Authentication testing

Authentication failures are the most common root cause of serious breaches. Test
the lifecycle, not just "can I log in".

Full procedure: `standards/AUTHENTICATION_TESTING.md`. This skill is the working
summary.

## Test in lifecycle order

1. **Registration** — duplicate emails (case, plus-addressing, whitespace),
   verification token strength and reuse, tenant assignment on signup.
2. **Login** — correct / incorrect / non-existent account response parity,
   timing differences, lockout behaviour and its abuse as a DoS.
3. **Password policy and reset** — token entropy, single use, expiry,
   invalidation of sessions on reset, whether reset reveals account existence.
4. **MFA** — enrolment, verification, recovery, removal; replay; rate limiting;
   whether a stolen session can disable it.
5. **Session** — creation (fixation, entropy), attributes (cookie flags), expiry
   (idle and absolute), invalidation (logout, logout-everywhere, password change,
   admin disable), concurrency.
6. **Tokens** — refresh rotation and reuse detection, revocation, JWT
   validation (issuer, audience, expiry, algorithm).
7. **Privilege** — role change mid-session, step-up before sensitive actions,
   back-channel logout where an IdP is used.

## Both directions

For each control, test:

- **Normal**: a legitimate user completes the flow.
- **Adversarial**: an attacker with each of the preconditions attempts to bypass,
  replay, reuse, or escalate.

Report the adversarial result even when the normal path works. "Login works" is
not a test result.

## Evidence that proves a session issue

- A request showing a session still valid after logout or password change.
- `Set-Cookie` headers showing missing `Secure`/`HttpOnly`/`SameSite`.
- A role change reflected (or not) in a subsequent request.
- The exact timing or response difference that distinguishes a valid account
  from an invalid one.

Never include a live session token in evidence. Reference the file and show the
header name, not the value.

## Common findings and severity

| Pattern | Typical severity |
|---|---|
| Session survives logout or password change | High |
| Cross-tenant role assignment at registration | Critical |
| MFA removable with a stolen session | High |
| Account enumeration via login responses | Medium |
| Missing `SameSite` on session cookie | Medium |
| No lockout on password guessing | Medium |
| Reset token reused or never expires | High |

Adjust with business context; these are starting points, not verdicts.

## Rules

- Synthetic accounts only. Never lock out or reset a real user.
- Use provider sandboxes for SMS/email.
- Token manipulation and algorithm-confusion tests belong in the local lab.

## Related

- `bloomcore-owasp-asvs` V6, V7, V9, V10.
- `bloomcore-owasp-wstg` ATHN, SESS, IDNT.
- `bloomcore-api-security-testing` for the token enforcement side.
