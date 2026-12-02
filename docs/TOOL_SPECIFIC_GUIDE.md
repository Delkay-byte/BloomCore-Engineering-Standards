# Tool-specific documentation

Detailed, per-tool operating notes. The shared procedures and safety rules live in
`toolkit/docs/SAFETY_AND_AUTHORISATION.md` and are not repeated here.

## Index

| Tool | Skill | Install | Verified version |
|---|---|---|---|
| Semgrep | `bloomcore-semgrep-review` | `toolkit/docs/TOOLS.md` | 1.187.0 |
| Trivy | `bloomcore-trivy-scanning` | `toolkit/docs/TOOLS.md` | 0.77.0 |
| gitleaks | `bloomcore-trivy-scanning` | `toolkit/docs/TOOLS.md` | 8.30.1 |
| OWASP ZAP | `bloomcore-zap-testing` | `toolkit/docs/TOOLS.md` | 2.17.1 |
| Nuclei | `bloomcore-nuclei-testing` | `toolkit/docs/TOOLS.md` | 3.11.1 |
| Strix | `bloomcore-strix-testing` | `toolkit/docs/TOOLS.md` | 1.8.0 |

## Cross-tool rules

1. **A match is a hypothesis.** No tool output is `confirmed` without
   reproduction. Normalisers set `likely`.
2. **A clean scan is not proof of security.** Each tool's gaps are listed in
   `standards/CONTINUOUS_SECURITY_INTEGRATION.md`.
3. **Record the version and rule set.** Results from different versions are not
   comparable.
4. **Secrets never appear in output.** The normalisers withhold secret values;
   do not paste them back.
5. **Rate limits come from the scope record.** Tool defaults are too aggressive
   for shared environments.

## Choosing between overlapping tools

| Need | Prefer | Reason |
|---|---|---|
| Dependency CVEs | Trivy | One tool also covers containers and IaC |
| Secret detection | gitleaks in CI, Trivy secret in the assessment | gitleaks is faster to run on git history; Trivy avoids a second binary |
| Web passive scanning | ZAP baseline | Purpose-built, produces structured reports |
| Known exposure / CVE probing | Nuclei | Template coverage, but rate-limited and exclusion-filtered |
| Deep exploit attempts | Strix in the lab | It proves things, but needs validation and supervision |
| Custom authorisation patterns | Semgrep custom rules | Deterministic and reviewable |

## When a tool is unavailable

Record it rather than substituting silently:

| Tool | If unavailable |
|---|---|
| Semgrep | Record `not_tested` for static analysis. Do not claim a code review happened |
| Trivy | Use osv-scanner if approved; otherwise record the dependency gap |
| ZAP | Manual passive checks for headers/cookies; record the reduced coverage |
| Nuclei | Skip; it is optional |
| Strix | Skip; it is optional |

An honest gap is acceptable. A silent substitution is not.

## Adding a new tool

1. Read `tools/EVALUATED_TOOLS_REGISTER.md` and record the evaluation.
2. Add a normaliser in `toolkit/bloomcore_sec/findings.py` and a fixture in
   `toolkit/tests/fixtures/`.
3. Add the test in `toolkit/tests/test_toolkit.py` (the normaliser test is
   table-driven).
4. Write a skill only if the tool needs real procedural guidance.
5. Run `python toolkit/validate.py`.
