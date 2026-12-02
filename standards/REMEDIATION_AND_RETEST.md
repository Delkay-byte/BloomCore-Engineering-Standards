# Remediation and retest — full procedure

Companion to `skills/bloomcore-security-remediation`.

## 1. Triage before remediation

Every confirmed finding gets a decision, recorded:

| Decision | When | Requires |
|---|---|---|
| Fix now | Critical/high, exploitable | Owner assigns |
| Fix scheduled | Medium, or high with mitigations | Owner, due date |
| Accept risk | Low impact or non-exploitable | Owner, compensating control, **expiry** |
| False positive | Disproved with evidence | Reviewer records the reason |
| Defer | Not currently exploitable; revisit at a trigger | Owner, trigger |

An "accepted risk" without an expiry is not accepted.

## 2. Root-cause statement

One sentence. Examples:

- "The reports query is built in a helper that never applies tenant scope."
- "Session invalidation only deletes the cookie; server-side state persists."
- "The upload handler trusts the client-supplied `Content-Type`."

If you cannot state the root cause, the fix will be a guess.

## 3. Fix review checklist

| Check | Question |
|---|---|
| Root cause | Does the fix remove the cause, not the symptom? |
| Coverage | Are all call sites / endpoints / jobs fixed? |
| Consistency | Is the fix centralised, or duplicated ad hoc? |
| Bypass paths | Are batch endpoints, exports, GraphQL resolvers, admin routes, jobs covered? |
| Input variants | Does the new validation handle null, arrays, type confusion, Unicode? |
| Side effects | Does it break a legitimate role or integration? |
| Performance | Hot-path regression? |
| Dependencies | New dependency introduced? Reviewed? |
| Test quality | Would the new regression test fail before the fix? |

## 4. Regression test

Required for every fix. It must:

- reproduce the original condition,
- assert the corrected behaviour,
- fail against the pre-fix code.

A test that passes both ways is not a regression test. When you cannot verify the
pre-fix failure directly, reason it through and record the reasoning.

## 5. Retest

| Step | Record |
|---|---|
| Build/commit retested | Hash or version |
| Original reproduction re-run | Result |
| Variation 1 (different role/object) | Result |
| Variation 2 (different path) | Result |
| Regression test run | Pass/fail |

## 6. Verdicts

Only these four:

- **Resolved** — root cause addressed, reproduction fails, bypasses checked,
  regression test effective.
- **Partially resolved** — some paths fixed. The remaining paths become new
  findings; do not leave them implicit.
- **Not resolved** — reproduction still works, or the fix targets a symptom.
- **Regressed** — the fix broke legitimate behaviour.

## 7. Updating the register

After retest:

- Update `retest_result` with exactly what was executed.
- Set `regression_test` to the test path and name.
- Keep `status` honest. `confirmed` means "the vulnerability is real"; it does
  not mean "unfixed" or "fixed". Resolution is expressed by the retest result and
  the risk-register entry being closed.
- Close the risk-register row only with evidence.

## 8. When a fix is delayed

Record in the risk register:

- the finding,
- the compensating control that is actually in place (not a plan),
- the owner who accepted it,
- the expiry,
- the trigger that forces reassessment (e.g. "next release touching reports").

## 9. What not to do

- Do not edit the finding to lower its severity to make a release pass.
- Do not mark resolved because the code "looks right".
- Do not close a finding without a retest against a build containing the fix.
- Do not bundle an unrelated weakening of a control into a "security fix".
