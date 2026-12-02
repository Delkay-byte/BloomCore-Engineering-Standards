# Continuous security integration

How the toolkit's checks fit into ordinary development, and how they differ from
a full assessment.

## The split

| Cadence | What runs | Where |
|---|---|---|
| Every commit / PR | Format, lint, type, unit, build, **secret scan**, **SAST**, **dependency scan** | CI (fast, < 10 min) |
| Merge to main | The above plus integration/API tests and critical E2E | CI |
| Nightly / weekly | Container image scan, IaC scan, SBOM refresh | Scheduled |
| Release candidate | Full-image scan at gate severities, migration review, security regression suite | Release pipeline |
| Periodic assessment | The full toolkit workflow, manual specialist testing, DAST against staging | Scheduled assessment |

Do not run DAST or Nuclei on every commit. Do not run a full assessment for a
trivial change.

## What each check actually buys you

| Check | Catches | Misses |
|---|---|---|
| Secret scan | Committed credentials | Secrets in runtime config, in logs |
| SAST (Semgrep) | Dangerous patterns in code | Logic bugs, authorisation gaps |
| Dependency scan (Trivy, OSV) | Known CVEs | Zero-days, unused vulnerable code |
| Container scan | Vulnerable base image packages | Application bugs |
| IaC scan | Misconfigured infrastructure | Runtime drift |
| DAST (ZAP passive) | Headers, cookies, some exposure | Anything behind authentication you did not configure |
| Nuclei | Known exposures and CVEs | Context-dependent issues |

Every row has a "misses" column. A green pipeline does not mean secure.

## Severity thresholds and exceptions

BloomCore default:

- **Critical** — block merge and release. No exception without an owner-signed
  emergency acceptance.
- **High** — block release unless accepted with a compensating control and expiry.
- **Medium** — prioritised backlog with an owner and a due date.
- **Low / Info** — documented; address proportionately.

Exceptions live in a suppression file with this metadata (see
`configs/trivy/trivyignore.template`):

```
BC-REASON: <why>
BC-OWNER: <role>
BC-EXPIRES: YYYY-MM-DD
```

`toolkit/validate.py` fails when an exception is expired or has no owner.

## Handling findings during feature work

1. A scanner finding appears in the PR. Triage it in the PR, not "later".
2. If it is a false positive, suppress narrowly with a reason.
3. If it is real but out of scope for this PR, add it to the risk register with an
   owner.
4. If it is real and in scope, fix it now. The standard does not permit knowingly
   shipping a critical defect to "the next assessment".

## Migration and database privilege review

Migrations are a common source of silent privilege expansion.

- [ ] Migration reviewed for destructive operations.
- [ ] Migration does not grant broader privileges than required.
- [ ] Migration does not disable row-level security.
- [ ] Migration tested against a disposable database with representative data.
- [ ] Rollback path exists and has been considered.

## Security-sensitive code review

Any PR touching authentication, authorisation, tenancy, payments, crypto, file
handling or logging of personal data gets an additional reviewer who understands
that area. This is a review requirement, not a tool.

## Suggested CI shape

Illustrative only — verify every command against the actual project before
adopting. Do not paste a workflow you have not run.

```yaml
# .github/workflows/security-lite.yml  (illustrative)
jobs:
  security-lite:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - run: pipx install semgrep trivy  # pin versions in real use
      - run: semgrep scan --config p/default --error --sarif --sarif-output semgrep.sarif .
        env: { SEMGREP_SEND_METRICS: "off" }
      - run: trivy fs --scanners vuln,secret --severity CRITICAL,HIGH --exit-code 1 --ignorefile .trivyignore .
      - run: gitleaks git --redact --exit-code 1 .
```

Pin action versions by SHA in production repositories. Do not run untrusted PR
code with privileged secrets.

## What to record

For each adopted check: tool, version, what it covers, the threshold, who owns
exceptions, and the last review date. Put it in the product's `TEST_STRATEGY.md`.
