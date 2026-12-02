# Quick start

Ten minutes from clone to a validated assessment workspace. Nothing here contacts
a real application.

## 1. Check the toolkit

```bash
cd BloomCore-Engineering-Standards
python toolkit/validate.py
```

Exit 0 means the toolkit itself is sound. If it fails, fix that before using it.

## 2. See what tools you have

```bash
cd toolkit
python -m bloomcore_sec doctor
```

Missing tools are fine. Install only what your project profile lists.

## 3. Create an assessment workspace

```bash
mkdir -p ../assessments/BC-SAT-2026-001/{findings,evidence,report}

python -m bloomcore_sec scope new \
  --out ../assessments/BC-SAT-2026-001/scope.json \
  --application "Example App" \
  --profile local
```

## 4. Fill in the scope record

Open `scope.json` and replace:

- `authoriser.name` — the real person who approved this
- `operator.name` — you
- `environments[0].hosts` and `base_urls` — the actual loopback/staging hosts
- `rate_limits` — sensible for the environment
- `expires` — a realistic end date

Then validate:

```bash
python -m bloomcore_sec scope validate --record ../assessments/BC-SAT-2026-001/scope.json
```

## 5. Inspect a decision before running anything

```bash
python -m bloomcore_sec preflight \
  --record ../assessments/BC-SAT-2026-001/scope.json \
  --action passive \
  --target http://127.0.0.1:8080
```

`decision: ALLOW` with exit 0 means the scope and safety checks passed. Exit 3
means refused — read the failing lines.

## 6. Dry-run a scan

```bash
python -m bloomcore_sec scan-source \
  --record ../assessments/BC-SAT-2026-001/scope.json \
  --path .. --out ../assessments/BC-SAT-2026-001/evidence/semgrep.json \
  --evidence-dir ../assessments/BC-SAT-2026-001/evidence \
  --dry-run
```

It prints the exact command. Nothing executes.

## 7. Prove the finding pipeline without any tool

Using the synthetic fixtures:

```bash
python -m bloomcore_sec normalise --tool semgrep \
  --input tests/fixtures/semgrep.json --application "Example App" \
  --out ../assessments/BC-SAT-2026-001/findings/semgrep.json --dedupe

python -m bloomcore_sec gate \
  --findings ../assessments/BC-SAT-2026-001/findings/semgrep.json --threshold high
```

Exit 1 is correct: the fixture contains a high finding.

## 8. Generate a report

```bash
python -m bloomcore_sec report \
  --findings ../assessments/BC-SAT-2026-001/findings/semgrep.json \
  --application "Example App" \
  --assessment-id BC-SAT-2026-001 \
  --record ../assessments/BC-SAT-2026-001/scope.json \
  --environment local \
  --out ../assessments/BC-SAT-2026-001/report
```

Three files appear: JSON, Markdown, HTML. Read the Markdown. Note the mandatory
disclaimer and the "Coverage was not measured" line — both are correct.

## 9. Load a skill and run a real module

In OpenCode:

```
Load @bloomcore-security-assessment and follow the workflow.
The scope record is at assessments/BC-SAT-2026-001/scope.json.
Do not contact any host outside it.
```

## Next reading

| Need | Read |
|---|---|
| Full procedure | `toolkit/docs/WORKFLOW_GUIDE.md` |
| Safety rules | `toolkit/docs/SAFETY_AND_AUTHORISATION.md` |
| Finding format | `toolkit/docs/FINDING_AND_EVIDENCE_STANDARD.md` |
| Tool setup | `toolkit/docs/TOOLS.md` |
| Reports | `templates/security-assessment/` |
