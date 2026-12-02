---
name: bloomcore-zap-testing
description: Run OWASP ZAP baseline, passive and authorised active scans with authenticated sessions and API definitions, within BloomCore scope and safety limits.
---

# OWASP ZAP testing

ZAP is a scanner and an interception proxy. It finds real issues and it also
produces a large volume of alerts that are not vulnerabilities. Your job is to
make the scan safe, scoped, and then to triage honestly.

Verified against ZAP 2.17.x Docker images (`ghcr.io/zaproxy/zaproxy:stable`).

## Modes and when each is allowed

| Mode | Script | Allowed in |
|---|---|---|
| Baseline (time-limited spider + passive rules) | `zap-baseline.py` | local, staging, production (passive only) |
| Full scan (spider + active scan) | `zap-full-scan.py` | local; staging with approval |
| API scan | `zap-api-scan.py` | local, staging; active only with approval |

The toolkit wraps these:

```bash
# Passive baseline against the local lab
python -m bloomcore_sec scan-web --record assessments/<ID>/scope.json \
  --target http://127.0.0.1:8080 --action passive --evidence-dir assessments/<ID>/evidence

# Active scan (lab only)
python -m bloomcore_sec scan-web --record assessments/<ID>/scope.json \
  --target http://127.0.0.1:8080 --action active_nondestructive \
  --context configs/zap/context.template.xml --evidence-dir assessments/<ID>/evidence

# API scan from an OpenAPI definition
python -m bloomcore_sec scan-api --record assessments/<ID>/scope.json \
  --definition docs/api/openapi.yaml --format openapi --evidence-dir assessments/<ID>/evidence
```

## Direct Docker commands (when you need the raw flags)

```bash
docker run --rm -v "$(pwd)/evidence:/zap/wrk/:rw" -t ghcr.io/zaproxy/zaproxy:stable \
  zap-baseline.py -t http://127.0.0.1:8080 -J report.json -r report.html \
  -c policy-baseline.conf -n context.xml -m 2 -I
```

Key flags: `-t` target, `-J` JSON report, `-r` HTML report, `-c` config file,
`-n` context file, `-U` authenticated user, `-m` spider minutes, `-I` do not
fail on warnings, `-S` safe mode (API scan), `-z` raw ZAP options.

Exit codes: `0` clean, `1` at least one FAIL, `2` warnings only, `3` failure.
`-I` changes this; use it deliberately, not to hide results.

## Scope configuration — the part that matters most

A context file defines the include/exclude patterns, the authentication method,
and the users. Without it, ZAP will follow links off-site.

- Template: `configs/zap/context.template.xml`
- Always exclude logout URLs: scanning logout destroys the session mid-run.
- Never allow a redirect to a payment provider or third-party host.
- Authentication: `username` in the context must match the `-U` value. Passwords
  come from ZAP's authentication settings, never from the XML file.

## Authenticated scanning

1. Create a synthetic account that represents a real role.
2. Configure form-based or token-based auth in the context.
3. Verify the session is actually authenticated: check the report for a login
   indicator and run the baseline again after confirming. An "authenticated"
   scan that silently failed login produces misleading coverage claims.
4. Record which role was used. A scan as an admin does not test the customer
   experience.

## Triage rules

ZAP's alert levels are `Critical` (newer), `High`, `Medium`, `Low`, `Info`.
Its confidence value (High/Medium/Low) matters more than the level for
prioritisation.

- `High` risk + `High` confidence: investigate first.
- `Low` confidence alerts are frequently false positives; verify before reporting.
- Passive-only scans do not test injection. A clean baseline means "no obvious
  passive issue", not "secure".
- Header findings (CSP, HSTS, clickjacking) are real but low-impact unless the
  application is exposed to a specific attack that needs them. Report them as
  hardening with business context, not as critical.

Always normalise into the common format:

```bash
python -m bloomcore_sec normalise --tool zap --input evidence/zap-report.json \
  --application "<App>" --out assessments/<ID>/findings/zap.json
```

## Rules

- Active scanning sends attack payloads. Local lab, or staging with written
  approval. Never production.
- Never leave out the context file "just to get it running".
- Never scan with a privileged account to "catch more".
- Do not claim a successful scan means the application is secure.

## Related

- `bloomcore-api-security-testing` — what to do with an API definition.
- `bloomcore-security-assessment` — the overall sequence.
