---
name: bloomcore-semgrep-review
description: Run Semgrep for BloomCore static analysis — ruleset selection, custom rules, secure-code review procedure, suppression discipline and CI integration.
---

# Semgrep static review

Semgrep finds patterns. A pattern match is the start of a review, not the end of
one. This skill covers running it well and, more importantly, reviewing the
results honestly.

Verified against Semgrep 1.187.x.

## Install and verify

```bash
brew install semgrep                      # macOS
pipx install semgrep                      # cross-platform, isolated
semgrep --version
semgrep scan --config p/default toolkit/validate.py --dryrun   # confirm config resolves
```

## Run

```bash
# Toolkit wrapper (local scan; no target, no preflight refusal risk)
python -m bloomcore_sec scan-source --record assessments/<ID>/scope.json \
  --path . --config p/default --out evidence/semgrep.json \
  --evidence-dir assessments/<ID>/evidence

# Multi-ruleset, as separate invocations (--config repeats, but keep runs comparable)
semgrep scan --config p/default --config p/security-audit \
  --json --metrics off --exclude node_modules --exclude .git . > evidence/semgrep.json
```

Flags that matter:

- `--config auto` pulls rules chosen by the service. Prefer explicit rulesets so
  results are reproducible; use `auto` only as a first exploratory pass.
- `--severity ERROR|WARNING|INFO` filters output.
- `--error` exits 1 when findings exist — use in CI, not interactively.
- `--baseline-commit <sha>` shows only findings introduced since that commit.
  Requires a clean working tree.
- `--exclude`, `--exclude-rule` for narrow, documented exclusions.
- `--metrics off` (or `SEMGREP_SEND_METRICS=off`) to avoid sending telemetry.
- `--sarif` for GitHub code scanning; `--json` for the toolkit normaliser.

## Ruleset selection

Use `configs/semgrep/policy.ini` as the reference. In short:

- Baseline: `p/default` + `p/security-audit`.
- Language: only the languages the product uses.
- Framework: framework-aware rules where they exist and are verified.
- Custom: `rules/semgrep/` — few, high-signal, reviewed rules.

Run one ruleset set per assessment and record exactly which configs were used.
"Semgrep found nothing" is meaningless without saying which rules ran.

## Secure-code review procedure

Semgrep narrows where to look. Then review manually:

1. **Sinks.** For each match, follow the data to the sink. Is the input actually
   attacker-controlled at that point?
2. **Sources.** For each dangerous operation, work backwards: can any request,
   webhook, file, or provider response reach it?
3. **Seams.** Queue handlers, cron jobs, retries and webhooks are rarely covered
   by rules and commonly contain the real bugs.
4. **Authorisation.** Rules cannot see your tenant model. Review it by hand.
5. **Consistency.** If one endpoint validates and another does not, the pattern
   of the codebase is the finding.

## Suppression discipline

False positives are normal. Suppress them narrowly:

```python
value = compute()  # nosemgrep: bloomcore.no-eval -- value is a server constant; see BC-1234
```

Rules for suppression:

- Always name the rule and give a reason with a ticket reference.
- Blanket `# nosemgrep` with no explanation is not acceptable in review.
- Central exclusions in `.semgrepignore` need an owner and a review date.
- If a rule produces mostly false positives across the codebase, fix or remove the
  rule. Do not train the team to ignore alerts.

## CI integration

```yaml
# Illustrative only. Verify commands against the real project before adopting.
- run: semgrep ci --config p/default --sarif --sarif-output semgrep.sarif
  env:
    SEMGREP_SEND_METRICS: "off"
```

`semgrep ci` is diff-aware in PR contexts: it reports findings introduced by the
change. It does not accept `--config` in CI mode in all versions — verify before
relying on it. For the full-repository gate, use `semgrep scan --error`.

Gating policy: fail on `ERROR`. Review `WARNING`. Never gate on `INFO`.

## Interpreting results

- A match is `likely`, never `confirmed`.
- Typical false positives: constants that look like user input, test fixtures,
  intentionally-permissive utility functions, framework-generated code.
- A single root cause often produces many matches. Group them before reporting;
  ten matches for one unsafe helper is one finding with ten locations.

## Related

- `rules/semgrep/README.md` — writing a rule that does not create noise.
- `bloomcore-trivy-scanning` — dependency, container and secret coverage.
- `bloomcore-security-remediation` — the fix and retest loop.
