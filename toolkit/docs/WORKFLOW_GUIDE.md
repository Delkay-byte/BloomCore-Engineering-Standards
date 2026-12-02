# Assessment workflow guide

The end-to-end sequence with real commands. Read
`toolkit/docs/SAFETY_AND_AUTHORISATION.md` first — it is the authority when this
guide and it disagree.

Throughout, `<ID>` is the assessment id, e.g. `BC-SAT-2026-001`.

## 0. One-time setup

```bash
# From the repository root
python -m bloomcore_sec --version
python toolkit/validate.py          # the toolkit itself must be sound
python -m bloomcore_sec doctor      # what tools are installed
```

Install only the tools you will use. See `toolkit/docs/TOOLS.md`.

## 1. Create the assessment workspace

```bash
mkdir -p assessments/<ID>/{findings,evidence,report}
python -m bloomcore_sec scope new \
  --out assessments/<ID>/scope.json \
  --application "Example App" \
  --profile local
```

Edit `scope.json`:

- replace every `TODO`,
- list the real hosts,
- set the rate limits,
- set the expiry,
- name the authoriser and operator.

## 2. Validate authorisation

```bash
python -m bloomcore_sec scope validate --record assessments/<ID>/scope.json
```

Exit 0 is required. Anything else: fix the record or get authorisation. Do not
proceed.

Then write the human-readable plan from `templates/security-assessment/01_ASSESSMENT_PLAN.md`
and have the authoriser sign `02_AUTHORISATION_AND_SCOPE.md`.

## 3. Understand the target

- Fill `templates/security-assessment/03_ARCHITECTURE_REVIEW.md` from the code.
- Copy `configs/profiles/PROJECT_PROFILE.template.yaml` and complete it.
- Note the modules it requires.

Do not continue without knowing: tenancy model, data classes, roles, and whether
the app settles funds.

## 4. Preflight before each tool

```bash
python -m bloomcore_sec preflight \
  --record assessments/<ID>/scope.json \
  --action passive \
  --target http://127.0.0.1:8080 \
  --tool semgrep
```

Exit 0 = allowed. Exit 3 = refused; read the failing checks.

## 5. Source and dependency scans (local, safest)

```bash
python -m bloomcore_sec scan-source \
  --record assessments/<ID>/scope.json \
  --path . --config p/default \
  --out assessments/<ID>/evidence/semgrep.json \
  --evidence-dir assessments/<ID>/evidence

python -m bloomcore_sec scan-deps \
  --record assessments/<ID>/scope.json \
  --path . --scanners vuln,secret \
  --out assessments/<ID>/evidence/trivy-fs.json \
  --evidence-dir assessments/<ID>/evidence

python -m bloomcore_sec scan-secrets \
  --record assessments/<ID>/scope.json \
  --path . --out assessments/<ID>/evidence/gitleaks.json \
  --evidence-dir assessments/<ID>/evidence

python -m bloomcore_sec scan-iac \
  --record assessments/<ID>/scope.json \
  --path . --out assessments/<ID>/evidence/trivy-config.json \
  --evidence-dir assessments/<ID>/evidence

python -m bloomcore_sec scan-image \
  --record assessments/<ID>/scope.json \
  --image example/api:tag \
  --out assessments/<ID>/evidence/trivy-image.json \
  --evidence-dir assessments/<ID>/evidence
```

Add `--dry-run` to any of these to print the command without executing it.

## 6. Passive web and API scanning

```bash
python -m bloomcore_sec scan-web \
  --record assessments/<ID>/scope.json \
  --target http://127.0.0.1:8080 \
  --action passive \
  --context configs/zap/context.template.xml \
  --evidence-dir assessments/<ID>/evidence

python -m bloomcore_sec scan-api \
  --record assessments/<ID>/scope.json \
  --definition openapi.yaml --format openapi \
  --evidence-dir assessments/<ID>/evidence
```

Confirm from the report that the session was actually authenticated. An
"authenticated" scan that failed to log in is misleading coverage.

## 7. Specialist testing

Delegated to the specialist agents/skills. Each writes findings to
`assessments/<ID>/findings/<module>.json`.

| Module | Skill |
|---|---|
| Authentication | `bloomcore-authentication-testing` |
| API | `bloomcore-api-security-testing` |
| Tenant isolation | `bloomcore-tenant-isolation-testing` |
| Financial integrity | `bloomcore-financial-integrity-testing` |
| Data protection | `bloomcore-data-protection-testing` |
| Infrastructure | `bloomcore-infrastructure-security` |

## 8. Targeted templates (staging, approved)

```bash
python -m bloomcore_sec scan-nuclei \
  --record assessments/<ID>/scope.json \
  --target https://staging.example.internal \
  --severity critical,high --list-templates --dry-run \
  --out assessments/<ID>/evidence/nuclei.jsonl \
  --evidence-dir assessments/<ID>/evidence
```

Review the template list. Then run without `--list-templates`.

## 9. Normalise everything

```bash
for tool in semgrep trivy zap nuclei gitleaks; do
  input=$(ls assessments/<ID>/evidence/${tool}* 2>/dev/null | head -1)
  [ -n "$input" ] && python -m bloomcore_sec normalise \
    --tool "$tool" --input "$input" --application "Example App" \
    --out assessments/<ID>/findings/${tool}.json --dedupe
done
```

## 10. Merge and gate

Combine the `findings` arrays from each file into
`assessments/<ID>/findings/merged.json` (a small script or `jq`), then:

```bash
python -m bloomcore_sec gate \
  --findings assessments/<ID>/findings/merged.json \
  --threshold high
```

Exit 1 means a blocking finding exists. That is expected and useful.

## 11. Verify before reporting

For every `confirmed`: reproduction steps present, retest recorded. Demote
anything you could not reproduce to `likely`.

## 12. Report

```bash
python -m bloomcore_sec report \
  --findings assessments/<ID>/findings/merged.json \
  --application "Example App" \
  --assessment-id <ID> \
  --record assessments/<ID>/scope.json \
  --environment local \
  --out assessments/<ID>/report
```

Adds the mandatory disclaimer. Fill in the executive summary from
`templates/security-assessment/17_EXECUTIVE_SUMMARY.md`.

## 13. Clean up

- Remove test accounts and test data.
- Record the cleanup in the tool execution log.
- Keep evidence only where policy requires it; delete the rest.
- Do not commit `assessments/` or `evidence/`.

## Failure handling cheat sheet

| Exit | Meaning | Action |
|---|---|---|
| 1 | Gate failed | Expected when findings exist; triage |
| 2 | Bad arguments or record | Fix the record or the flags |
| 3 | Safety refusal | Read the check; do not work around it |
| 4 | Tool missing | Install it, or skip the module |
| 5 | Internal error | Report it; do not retry blindly |
| 130 | Interrupted | Emergency stop or operator interrupt |
