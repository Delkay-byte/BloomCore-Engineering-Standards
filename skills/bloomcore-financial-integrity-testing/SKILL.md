---
name: bloomcore-financial-integrity-testing
description: Test financial and record integrity — approvals, reversals, duplicate and replay handling, race conditions, audit attribution and business-rule enforcement.
---

# Financial integrity testing

Test whether records stay correct under normal use, retries, concurrency and
abuse. Distinguish clearly between an application that records financial data and
one that holds or transfers funds.

Full procedure: `standards/FINANCIAL_INTEGRITY_TESTING.md`.

## Establish the system type first

| Type | What a failure means |
|---|---|
| Records financial information, does not settle | Wrong records, wrong reports, wrong decisions |
| Holds or transfers funds | Potential financial loss; outside most assessment scopes |

State which one you tested. Do not describe a record defect as a payment
vulnerability, and do not imply the toolkit verified settlement.

## Discover the real rules

Read the invariants from source code, migrations, database constraints, existing
tests and approved product documentation. Record them.

If a rule is not found (an approval limit, a reversal window, a commission
formula), **stop and ask**. An invented threshold produces a wrong finding.

## Test areas

- **State transitions** — skipping required states, editing after approval,
  re-reversing, reinstating a cancelled record.
- **Approvals** — wrong role, self-approval, approving a record changed after
  review.
- **Duplicate and replay** — double submit, retry, two tabs, replayed webhook,
  replayed signed request.
- **Concurrency** — two actors on one record; two processes on one balance;
  confirm the constraint protects the invariant and the loser gets a clear error.
- **Computation** — recalculate totals from source records; rounding, currency,
  zero and negative cases; client-supplied amounts trusted anywhere.
- **Audit trail** — every transition attributed to the real actor, not editable
  or deletable through the app; impersonation shows the real actor.
- **Reporting and export** — do reports reconcile; can filters or date ranges
  produce a misleading total.

## Evidence

- The invariant that should hold (quoted from the source or docs).
- The sequence that breaks it.
- The observed result, including the duplicate row or the mismatched total.
- The reconciliation query and its output.

## Certainty

A reproduced double-credit is `confirmed`. A suspected race you could not trigger
is `likely`, with the conditions needed to reproduce it.

## Rules

- All mutation testing in the local lab with a resettable database.
- Never manipulate a real financial record anywhere.
- Stay within scope rate limits when testing concurrency.

## Related

- `agents/financial-integrity-tester.md`
- `standards/FINANCIAL_INTEGRITY_TESTING.md`
- `bloomcore-security-reporting` for how impact is described.
