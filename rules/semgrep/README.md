# BloomCore Semgrep rules

Custom rules for issues BloomCore's own codebases are likely to hit but that
generic rulesets miss or report noisily.

## The rule test

Before adding a rule, answer all four:

1. **What real defect does this detect?** Name an incident or a plausible one.
2. **What is the false-positive rate on the existing codebase?** If a rule fires
   on more than a handful of safe cases, don't add it.
3. **Is it already covered?** Do not duplicate a ruleset that is already enabled.
4. **What should the developer do?** If the fix is not obvious, the rule is too
   vague.

A rule that fires on safe code trains people to ignore Semgrep. That is worse than
no rule.

## Rules here

| File | Detects | Language |
|---|---|---|
| `bc-tenant-scope.yaml` | Query without a tenant predicate on tenant-scoped models | TS/JS |
| `bc-authz-client-supplied.yaml` | Tenant/role id read from request bodies | TS/JS |

These are **starting points**. Read them before enabling: the table/field names
must be adapted to the product, or the rule will produce noise. Each file says
which names to change.

## Running

```bash
semgrep scan --config rules/semgrep/ --config p/default --json --metrics off .
# or via the toolkit
python -m bloomcore_sec scan-source --record assessments/<ID>/scope.json \
  --config rules/semgrep/ --path . --out evidence/custom.json --evidence-dir evidence
```

## Writing a new rule

```yaml
rules:
  - id: bloomcore.<area>.<short-name>
    languages: [typescript]
    severity: WARNING          # ERROR only when it is almost always a real bug
    message: >-
      One or two sentences naming the problem and the fix.
    metadata:
      category: security
      confidence: MEDIUM
      cwe: ["CWE-XXX: Name"]
      references: ["https://..."]
    patterns:
      - pattern: ...
      - pattern-not: ...
```

Guidance:

- `severity: ERROR` only for near-certain defects; it can fail a pipeline.
- Include a `pattern-not` for every common safe form you observe.
- Keep the message actionable.
- Add a fixture under `toolkit/tests/fixtures/` showing one match and one
  non-match, and verify the rule fires exactly once.

## Verification

```bash
# Confirm a rule matches what you expect and nothing else
semgrep scan --config rules/semgrep/bc-tenant-scope.yaml toolkit/tests/fixtures/ --json
```
