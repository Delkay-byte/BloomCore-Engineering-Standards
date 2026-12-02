# Troubleshooting

Symptom → cause → fix. If a fix would involve weakening a safety control, the
answer is to get authorisation, not to change the control.

## Toolkit won't start

**`No module named bloomcore_sec`**
Run from the `toolkit` directory, or set `PYTHONPATH`:
```bash
cd BloomCore-Engineering-Standards/toolkit
python -m bloomcore_sec doctor
```

**`ModuleNotFoundError: tomllib`**
Python older than 3.11. Upgrade, or run with `python toolkit/validate.py --quick`
(which skips config parsing) but expect other gaps.

**`YAML scope records need PyYAML`**
The toolkit is standard-library only. Use JSON scope records, or install PyYAML
deliberately:
```bash
pip install pyyaml
```

## Scope record problems

**`scope record missing required fields`**
Every one of these is required: `schema`, `assessment_id`, `application`,
`profile`, `environments`, `authorised_actions`, `authoriser`, `operator`,
`expires`. Compare against `toolkit/bloomcore_sec/scope.py`.

**`scope record has unknown fields`**
A typo (`authroised_actions`). This check exists so a misspelling cannot silently
disable a permission. Fix the spelling, don't remove the field.

**`scope expired on ...`**
Create a new record with a new expiry. Do not edit the old date; that rewrites
the authorisation history.

**`each environment needs 'id' and 'profile'`**
Add both. `hosts` or `base_urls` is also required per environment.

**`rate limit N/s exceeds the ... ceiling`**
The profile ceilings are `local` 50, `staging` 20, `production` 5. Lower the
record, or move to a lower-risk profile. Do not raise the ceiling in code.

## Preflight refusals (exit 3)

**`X is not listed in the scope record`**
Add the host to an environment, with the authoriser's agreement. If the host is
genuinely outside scope, stop.

**`target_private ... resolves to public address`**
The target is not loopback or private. If it is truly in scope, name it
explicitly in the record — that records the decision. Otherwise you have the
wrong host.

**`production active testing needs ...`**
Production active tests need both `production_active_approved: true` in the
record and the per-run `--i-understand-production-risk` flag. This is intentional:
two independent confirmations.

**`destructive ... only permitted in the local isolated lab`**
Correct. Run destructive tests in the lab with a resettable environment.

**`refusing to run network scans from inside the standards repository`**
The record's `repository` field names this toolkit repository. That is a mistake;
use the fixture suite (`python toolkit/validate.py`) instead.

## Tool problems (exit 4)

**`semgrep is not on PATH`**
```bash
pipx install semgrep
```
Or use `--dry-run` to inspect the command without executing.

**Docker permission denied (ZAP)**
The daemon is not running or the user lacks access. `docker info` should succeed.

**Trivy database download fails**
Offline or restricted network. Mirror the DB on a connected host and copy the
cache; see `toolkit/docs/TOOLS.md`.

**Nuclei templates out of date / surprising results**
Update deliberately, record the version, then re-run. Mid-assessment template
updates make results incomparable.

## Output problems

**`tool output was not JSON`**
The tool wrote logs to stdout. Use the report flag the wrapper passes (`-J` for
ZAP, `-json-export` for Nuclei, `--json` for Semgrep) and check the artefact file,
not the console.

**`normalised 0 finding(s)`**
Either genuinely clean, or the wrong report format. Open the raw file and confirm
it contains results.

**Every Nuclei match looks like a false positive**
Common causes: generic word matchers, WAF pages, or a shared host. Read the
template. `nuclei -tl` shows what ran.

**Report says "Coverage was not measured"**
Correct and intentional. Supply `--coverage coverage.json` with counts you
actually measured. Do not fabricate percentages.

## Gate behaviour

**Gate exits 1 and I want it to pass**
Fix or risk-accept the findings. Changing the threshold to make a release pass is
the exact failure this toolkit exists to prevent.

**Findings I don't agree with are blocking**
Triage them: mark `false_positive` with the reason, or `accepted_risk` with owner
and expiry. Both require evidence.

## Agent and skill problems

**Skill not discovered**
- Directory must contain a file named exactly `SKILL.md`.
- Frontmatter must include `description`.
- Discovery paths: `~/.config/opencode/skills`, `.opencode/skills`.
- Skill ID is the directory name.

**Agent not selectable**
- File must be `agents/<name>.md` or `.opencode/agents/<name>.md`.
- Frontmatter needs `description` and a valid `mode`
  (`primary`, `subagent`, `all`).

**Agent ignores the safety rules**
Check it loaded `toolkit/docs/SAFETY_AND_AUTHORISATION.md` first. If it did not,
the agent prompt is at fault: the load-first step is mandatory, not advisory.

## Asking for help

Include: the command, the exact output, the relevant `preflight` decision, and
the toolkit version (`python -m bloomcore_sec --version`). Do not include scope
records with real hostnames, tokens, or evidence.
