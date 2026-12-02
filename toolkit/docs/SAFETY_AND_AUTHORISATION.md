# BloomCore Security Testing Safety and Authorisation Framework

**Status:** Normative for every assessment performed with this toolkit.
**Applies to:** All tools, agents, scripts and humans using this repository.
**Version:** 1.0, aligned with `BC-SEC-STD-001` v1.0.

This is the document an agent must load before running anything against a target.
If anything in it is unclear, the correct action is to stop and ask — never to
proceed on an assumption.

---

## 1. Why this exists

An automated scanner given a URL will attempt whatever it is configured to do.
The damage from an unauthorised or over-scoped test is not hypothetical: it
includes corrupting real records, taking a production service down, exposing
customer data, and invalidating insurance. The toolkit's controls therefore
assume that the expensive mistake is running when you should not, not the
opposite.

The core principle from the standard:

> Make attacks difficult, limit what an attacker can do, detect incidents
> quickly, recover safely, and establish clear responsibilities if something
> goes wrong.

A security assessment demonstrates whether those properties hold. It does not
create them, and passing an assessment does not prove them.

## 2. The authorisation record is mandatory

No target-reaching command in this toolkit runs without a scope record. The
record is a JSON document validated by `bloomcore_sec.scope`. A record is
**not** authorisation by itself: it is a written account of authorisation that
someone with the authority has given. Forging or over-broadening a record is a
serious breach, equivalent to testing without permission.

Minimum content (enforced by the schema):

| Field | Meaning |
|---|---|
| `assessment_id` | Unique identifier used in every finding and report |
| `application` | The system being assessed |
| `repository`, `commit`, `branch` | Exactly which code was reviewed. Never "latest". |
| `profile` | `local`, `staging` or `production`. Drives every ceiling below. |
| `environments[].hosts` / `base_urls` | The **only** addresses that may be contacted |
| `authorised_actions` | Boolean grants for `passive`, `active_nondestructive`, `active_intrusive`, `destructive` |
| `prohibited` | Explicitly banned techniques, recorded even when redundant |
| `test_accounts` | Roles and identifiers (never passwords) |
| `rate_limits` | Requests per second, concurrency, maximum duration |
| `window` | Start and end of the permitted testing period |
| `authoriser` | The named person with authority to approve this scope |
| `operator` | The named person (or delegated agent) performing it |
| `expires` | When the authorisation lapses — always in the past the moment it is stale |
| `emergency_stop` | The agreed signal to halt immediately |

A starter file is generated with:

```bash
python -m bloomcore_sec scope new --out assessments/BC-SAT-2026-001/scope.json --application "Example App"
```

The generated file contains `TODO` values. An unedited file is not a valid
authorisation; validation will accept the JSON but the authoriser field will
still read `TODO`, which a reviewer must reject.

## 3. Environment profiles and what each permits

The three profiles exist because a test that is routine in a disposable lab is
irresponsible in production. The ceilings below are enforced by `preflight` for
every command that goes through the toolkit (see §4.1 for the limits of that).

### Profile 1 — Local isolated security lab (`local`)

The primary environment for aggressive testing.

- Synthetic data only. Never a copy of production personal or financial data.
- Permitted: passive checks, active non-destructive tests, approved exploit
  simulations and destructive test cases **when the environment is isolated and
  recoverable** (snapshot, container reset, disposable database).
- Rate ceiling: 50 requests/second, concurrency 16.
- Never connect to production payment services, third-party systems, or real
  email/SMS providers. Use their sandboxes or mocks.
- Reset the environment after destructive testing and record the reset in the
  evidence log.

### Profile 2 — Controlled staging (`staging`)

Use only when explicitly authorised in writing.

- Permitted: passive and active non-destructive tests within the recorded scope.
- Destructive actions require a separate approval and are refused by the
  toolkit for this profile: run them in the local lab instead.
- Intrusive tests (e.g. SQL injection attempts that write) require
  `intrusive_approved: true` **and** a per-test note in the assessment plan.
- Rate ceiling: 20 requests/second, concurrency 8.
- Synthetic accounts and records. If staging ever holds real customer data, it
  is treated as production for the purposes of this framework.
- Do not test third-party integrations beyond their sandbox endpoints. A staging
  payment provider sandbox is not a licence to hit the live provider.

### Profile 3 — Live production (`production`)

Default to passive, read-only, non-destructive checks.

- Passive checks only, unless the record sets `production_active_approved: true`
  **and** the operator passes the per-run override. Both gates are required.
- Active intrusive testing requires an additional `intrusive_approved: true` and
  written, per-category approval naming the tests.
- Always refused: uncontrolled scanning, load testing, denial-of-service,
  destructive payloads, data deletion, financial-record manipulation.
- Rate ceiling: 5 requests/second, concurrency 2. Lower if the application
  owner says so.
- Never test payment-provider infrastructure or other third parties without
  their written authorisation. Their infrastructure is not yours to test.
- A test account does not authorise destructive testing, and it never authorises
  reading another organisation's data.

## 4. Preflight: what is checked before anything runs

`bloomcore_sec.preflight.preflight()` returns a decision with an explicit check
list. A single blocking failure refuses the operation. Checks:

1. The record is current, unexpired, inside its window, internally consistent.
2. The requested action is granted.
3. Rate and concurrency are within the profile ceiling.
4. Production constraints hold (read-only by default; both approval gates for
   active testing; destructive always refused).
5. Each target host appears in the record.
6. Each target resolves to loopback or a private address, unless it is named
   explicitly in the record (a named public host is allowed but flagged).
7. Targets are within the approved base-URL prefixes (staging/production).
8. Target count is review-sized (more than five requires splitting the
   assessment).
9. Aggressive actions are local-lab only.
10. The required tool is present.
11. The record does not authorise testing this toolkit's own repository.

Inspect without running anything:

```bash
python -m bloomcore_sec preflight --record assessments/BC-SAT-2026-001/scope.json \
  --action passive --target http://127.0.0.1:8080 --json
```

Exit code `0` means allowed, `3` means refused, `4` means the tool is missing. A
refusal is information, not an obstacle: read the failing check, correct the
record or the target, or obtain written authorisation. **Never** work around a
refusal by editing the code, widening a target, lowering a ceiling, or rerunning
with different flags.

### 4.1 What is technically enforced, and what is not

Be precise about this. Overstating it is how a framework gets trusted more than it
deserves.

**Technically enforced (the code refuses):**

- `preflight()` is the only way to obtain an `ExecutionAuthorization`.
- `runner.run()` refuses to execute a **network-capable** tool (`nuclei`, `docker`,
  `strix`) without a valid `ExecutionAuthorization`. The token is type-checked, is
  immutable, records the permitted action, and its target set is cross-checked
  against any absolute URL in the argv. A refused preflight cannot mint one.
- Local tools (`semgrep`, `trivy`, `gitleaks`) do not require a token, because they
  do not contact a target.
- Evidence output filenames are sanitised so a label cannot write outside the
  evidence directory.
- Arguments are passed as an argv list with `shell=False`; there is no shell
  interpolation.
- Scope records are validated against a strict schema; unknown fields are rejected.

**Advisory, not technically enforced:**

- An agent that is granted shell access can invoke `semgrep`, `trivy`, `nuclei` or
  `docker` **directly**, bypassing this toolkit entirely. The token control only
  covers calls that go through `runner.run()`. It is a guard against forgetting the
  check, not a sandbox.
- A determined in-process caller can construct its own `ExecutionAuthorization`
  object. Python cannot prevent that. Real isolation is an OS/container boundary.
- The agent `permissions:` blocks in `agents/*.md` are enforced by the OpenCode
  host, not by this repository. This repository can only check that they are
  present and sane.
- The rate ceilings and action grants are only enforced when the wrapper is used.
- Nothing here prevents a human from editing a scope record to widen it. The
  record is evidence of authorisation, not a cryptographic proof of it.

**Therefore:** the toolkit makes the safe path the easy path and makes accidental
scope creep fail closed. It does not make an untrusted agent safe. If you need
that guarantee, run assessment work in an isolated container with no credentials
and no network route to production, and review the command that will run before
you approve it (`--dry-run` exists for exactly this).

## 5. Emergency stop

Agreed before testing starts, recorded in the record's `emergency_stop` field.

Triggers (any one is sufficient):

- Production service shows errors, latency, or availability change.
- Any sign of data corruption or unexpected writes.
- An out-of-scope host receives traffic.
- The authoriser says stop.
- The operator is unsure whether an action is in scope.

Procedure:

1. Stop the running command immediately (`Ctrl+C`; the CLI reports the stop).
2. Stop any container or process the tool started.
3. Record the time, the command, and what was happening in the tool execution log.
4. Do not "clean up" evidence. Preserve logs.
5. Notify the authoriser through the agreed route.
6. If production was affected, follow the product's incident-response procedure,
   not this document.

## 6. Data handling

- Use synthetic data. If a real record was needed to reproduce an issue, stop and
  get explicit approval, then minimise and delete it.
- Evidence must never include a live secret, a password, a session token, a
  private key, or unmasked personal data.
- Redact before saving: the toolkit's normalisers withhold secret values by
  design (see `bloomcore_sec.findings`). Do not "helpfully" paste the raw value
  back in.
- Keep evidence and reports in the product's restricted location, not in this
  shared repository and not in a public system.
- Delete test accounts and test data after the assessment, and record the cleanup.

## 7. Honest reporting

The framework's reporting rules exist because a security report that overstates
confidence is worse than no report.

- Distinguish `confirmed`, `likely`, `informational`, `false_positive`,
  `accepted_risk`, `not_tested`, `unable_to_verify`.
- A scanner match is `likely` until reproduced.
- Never mark something fixed because a patch exists. Retest.
- Never describe this work as an independent penetration test or a certification.
- State what was not tested. An unmentioned gap reads as coverage.

## 8. Responsibilities

| Role | Responsibility |
|---|---|
| Authoriser | Owns the decision to test. Signs the scope. Can stop at any time. |
| Operator (human) | Executes. Judges scope questions. Escalates when unsure. |
| Agent | Follows the toolkit. Never expands scope. Never self-approves. Reports refusals. |
| Product owner | Receives findings, owns remediation, accepts residual risk in writing. |

An agent may never authorise its own testing, approve its own risk acceptance, or
modify this framework to permit an action it was refused.
