---
name: bloomcore-security-remediation
description: Guide and verify security remediation — root-cause fixes, regression tests, retest evidence and the exact verdicts that may be recorded.
---

# Security remediation and verification

Fixing a symptom is the normal failure mode. This skill keeps remediation honest.

Full procedure: `standards/REMEDIATION_AND_RETEST.md`.

## Root cause before fix

For each finding, state the root cause in one sentence. Then check the proposed
fix against it:

| Root cause | Real fix | Not a fix |
|---|---|---|
| Missing tenant predicate in a shared query helper | Fix the helper, all callers inherit | Add a filter to one endpoint |
| String-built SQL | Parameterise | Escape one input |
| Authorisation only in UI | Enforce on server | Add another UI check |
| Token never invalidated | Implement invalidation + a revocation path | Reduce session lifetime |
| Secret in repository | Rotate, then remove | Delete from the latest commit only |

## Regression test requirement

Every fix needs a test that would have failed before the change. Verify this
by reasoning about (or, in the lab, actually checking) the pre-fix behaviour.

A test that passes both before and after proves nothing.

## Retest procedure

1. Deploy or build with the fix.
2. Re-run the original reproduction exactly.
3. Attempt at least two variations an attacker would try next: another role,
   another object, another path (batch endpoint, export, GraphQL resolver,
   background job).
4. Record commands and results verbatim.

## Verdicts — use only these

- **Resolved** — root cause addressed, reproduction fails, bypasses checked,
  regression test present and effective.
- **Partially resolved** — some paths fixed; list the remaining paths as separate
  findings.
- **Not resolved** — reproduction still works, or the fix targets a symptom.
- **Regressed** — the fix broke a legitimate behaviour.

Never write "verified", "fixed", or "done" without one of the four verdicts and
the evidence behind it.

## Finding fields to update

- `status` — `confirmed` until retested, then `false_positive` if disproved, or
  keep `confirmed` while unresolved. Do not use `confirmed` to mean "resolved";
  resolution is expressed by the retest result and the risk register.
- `retest_result` — what you executed and observed.
- `regression_test` — the test path and name.
- `root_cause` — one sentence.

## When a fix introduces risk

Check the fix for:

- over-restriction that breaks a legitimate role or integration,
- performance regression on a hot path,
- a new dependency (review it like any other),
- a weakened control elsewhere to make the new one work.

Record these as new findings with the same severity rules.

## Related

- `agents/security-remediation-reviewer.md`
- `standards/REMEDIATION_AND_RETEST.md`
- `templates/security-assessment/14_REMEDIATION_PLAN.md`, `templates/security-assessment/15_RETEST_REPORT.md`
