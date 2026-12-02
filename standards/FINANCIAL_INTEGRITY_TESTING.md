# Financial and record integrity testing — full procedure

Companion to `skills/bloomcore-financial-integrity-testing`.

## System classification (record this first)

| Question | Answer determines |
|---|---|
| Does the application hold or move funds? | Whether a defect can cause direct financial loss |
| Does it record amounts, approvals, or commissions? | Whether record integrity is the concern |
| Does it settle via a provider, or only reference a transaction? | Where the money actually moves |
| Who is financially liable for an incorrect record? | Business impact |

Write one paragraph stating which type was tested. Never imply the toolkit
verified settlement or custody.

## Discovered rules (fill from the code, not from assumption)

| Rule | Source (file/migration/test/doc) | Verified |
|---|---|---|
| Approval requires role X | | |
| One approval per record | | |
| Reversal allowed within N days | | |
| Commission formula | | |
| Rounding rule | | |
| Balance = sum of what | | |

Any row left blank is a question for the product owner, not a licence to invent.

## State transition matrix

List the states and the allowed transitions. Then attempt every disallowed
transition.

Example:

| From | To | Allowed | Attempted | Result |
|---|---|---|---|---|
| draft | submitted | yes | yes | ok |
| draft | approved | no | yes | denied ✓ |
| approved | draft | no | yes | ? |
| approved | reversed | yes, role-gated | as wrong role | ? |

A successful disallowed transition is a finding.

## Approval tests

| # | Test | Expected |
|---|---|---|
| 1 | Approve with insufficient role | Denied |
| 2 | Self-approve where SoD required | Denied |
| 3 | Approve a record the approver cannot see | Denied |
| 4 | Record changed after review, then approved | Rejected or re-review required |
| 5 | Approve twice | Single effect |
| 6 | Approve while another approver acts concurrently | One wins, clear loser |

## Duplicate and replay

| # | Test | Expected |
|---|---|---|
| 1 | Double submit | One record |
| 2 | Retry after timeout | Idempotent |
| 3 | Two tabs, same action | One effect |
| 4 | Replay a signed request | Rejected (nonce/timestamp) |
| 5 | Duplicate webhook | Idempotent by event id |
| 6 | Out-of-order webhook | Handled per state rules |

## Concurrency

| # | Test | Expected |
|---|---|---|
| 1 | Two users update one record | Conflict detection |
| 2 | Two processes increment a counter | No lost update |
| 3 | Concurrent approval and reversal | Defined outcome |
| 4 | Database constraint under load | Enforced |

Concurrency tests use the scope record's limits. Record the actual concurrency and
duration.

## Computation

| # | Test | Expected |
|---|---|---|
| 1 | Reconcile reported total with source rows | Equal |
| 2 | Rounding at the boundary | Matches documented rule |
| 3 | Zero and negative amounts | Rejected or handled per rule |
| 4 | Currency handling | Consistent |
| 5 | Client-supplied amount trusted anywhere | Never |

## Audit trail

| # | Test | Expected |
|---|---|---|
| 1 | Every transition has an audit event | Yes |
| 2 | Event records real actor | Yes |
| 3 | Before/after state recorded | Yes |
| 4 | Event editable/deletable via app | No |
| 5 | Impersonation attributed to real actor | Yes |
| 6 | Audit log retained per policy | Yes |

## Reporting and export

| # | Test | Expected |
|---|---|---|
| 1 | Report totals reconcile | Yes |
| 2 | Filters/date range produce misleading totals | No |
| 3 | Export respects tenant and role | Yes |
| 4 | Export reproducible and dated | Yes |

## Certainty levels

- `confirmed` — reproduced, with the duplicate row or the mismatched total.
- `likely` — a suspected race or rule gap you could not trigger; include the
  conditions needed.
- `informational` — a weak but not exploitable design observation.
