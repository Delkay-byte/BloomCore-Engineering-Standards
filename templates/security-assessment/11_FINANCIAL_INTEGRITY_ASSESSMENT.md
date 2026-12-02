# 11 — Financial-integrity assessment

**Application:** [ ] · **Environment:** [ ] · **Date:** [ ]
**Status:** TEMPLATE. Full procedure: `standards/FINANCIAL_INTEGRITY_TESTING.md`.

## System classification

- Does the application hold or move funds? [yes / no]
- Does it record amounts, approvals or commissions? [yes / no]
- Where does settlement actually occur? [ ]
- Who is financially liable for an incorrect record? [ ]

Statement tested: [one paragraph naming which type was assessed. Do not imply
settlement was verified.]

## Business rules discovered

| Rule | Source | Verified |
|---|---|---|
| | | |
| | | |

Unresolved questions for the product owner:

| Question | Blocks which test |
|---|---|
| | |

## State transitions

| From | To | Allowed | Attempted | Result | Status |
|---|---|---|---|---|---|
| | | | | | |

## Approvals

| # | Test | Result | Status |
|---|---|---|---|
| 1 | Insufficient role | | |
| 2 | Self-approval | | |
| 3 | Record changed after review | | |
| 4 | Double approval | | |
| 5 | Concurrent approval | | |

## Duplicate and replay

| # | Test | Result | Status |
|---|---|---|---|
| 1 | Double submit | | |
| 2 | Retry after timeout | | |
| 3 | Replayed signed request | | |
| 4 | Duplicate webhook | | |
| 5 | Out-of-order webhook | | |

## Concurrency

| # | Test | Concurrency used | Result | Status |
|---|---|---|---|---|
| 1 | Two users, one record | | | |
| 2 | Two processes, one counter | | | |
| 3 | Concurrent approval and reversal | | | |

## Computation

| # | Test | Expected | Observed | Status |
|---|---|---|---|---|
| 1 | Reconcile totals | | | |
| 2 | Rounding | | | |
| 3 | Zero / negative | | | |
| 4 | Client-supplied amount | | | |

## Audit trail

| # | Check | Result | Status |
|---|---|---|---|
| 1 | Every transition logged | | |
| 2 | Real actor recorded | | |
| 3 | Before/after state | | |
| 4 | Not editable via app | | |
| 5 | Impersonation attributed | | |

## Findings

| ID | Title | Severity | Status |
|---|---|---|---|
| | | | |

## Certainty notes

Which findings were reproduced in the lab, and which are suspected races with
untested conditions.
