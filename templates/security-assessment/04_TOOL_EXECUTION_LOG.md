# 04 — Tool execution log

**Assessment ID:** [ ] · **Status:** TEMPLATE. Record every execution. This is the
audit trail if anyone asks "what did you run against us?".

## Execution log

| # | Time (UTC) | Tool | Version | Command (exact) | Target | Environment | Exit | Output | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | |

`Target` must match a host in the scope record. `Command` must be the exact argv,
not a paraphrase.

## Preflight decisions

| # | Preflight run | Action | Targets | Decision | Failing checks (if refused) |
|---|---|---|---|---|---|
| 1 | | | | ALLOW / REFUSE | |

A REFUSE row is expected at some point. Record it; do not omit it.

## Tool versions in use

```bash
python -m bloomcore_sec doctor
```

Paste the output, or the relevant subset, here:

```json
```

## Rule and template sets

| Tool | Rule/template set | Version or tag | Date updated |
|---|---|---|---|
| Semgrep | | | |
| Nuclei | | | |
| ZAP | | | |
| Trivy DB | | | |

Results are not comparable across different rule sets. This table is what makes
them comparable.

## Deviations from plan

| Deviation | Reason | Approved by |
|---|---|---|
| | | |

## Emergencies and interruptions

| Time | Trigger | Action taken | Notified |
|---|---|---|---|
| | | | |

## Evidence index

| Artefact | Path | Contains sensitive data? | Redacted? |
|---|---|---|---|
| | | | |
