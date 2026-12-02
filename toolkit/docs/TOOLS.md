# Tool installation and verification

Every tool here is optional. Install what the project profile requires. The
toolkit itself needs only Python 3.11+ (standard library).

Versions verified 2026-12-02. Check the official source before installing; this
document records what was verified, not a guarantee of future compatibility.

## Verify what you have

```bash
python -m bloomcore_sec doctor
```

Reports path and version for each known tool. A missing tool is reported, not
treated as a failure, unless a command requires it.

## Python

Requirements: Python 3.11 or newer (for `tomllib` in the validator). The toolkit
has no third-party runtime dependencies.

```bash
python --version
cd toolkit && python -m bloomcore_sec --version
```

Optional: PyYAML, only if you want to store scope records as YAML instead of JSON.

## Semgrep — static analysis

```bash
pipx install semgrep          # preferred: isolated
# or: brew install semgrep
semgrep --version            # verified 1.187.0
semgrep scan --config p/default toolkit/validate.py --dryrun   # config resolves
```

Limitations: pattern-based; cannot see authorisation logic or cross-file data
flow in the open-source tier. Pro rules are licensed.

## Trivy — dependencies, containers, IaC, secrets, SBOM

```bash
brew install trivy
# or download the release binary for your platform from the official releases page
trivy --version              # verified 0.77.0
trivy image --download-db-only
```

Offline use: mirror the vulnerability database with
`trivy image --download-db-only` on a connected host, then copy the cache.

Limitations: does not test application logic, runtime configuration, database
permissions or backups. Each scanner covers a specific area — see the skill.

## gitleaks — secret scanning

```bash
go install github.com/gitleaks/gitleaks/v8@latest
# or a release binary
gitleaks version             # verified 8.30.1
```

Limitations: regex-based; needs a narrow allowlist; scanning history produces
findings for credentials that are still live — rotate them.

## OWASP ZAP — DAST

ZAP is used through Docker so no local install is needed.

```bash
docker pull ghcr.io/zaproxy/zaproxy:stable
docker run --rm -t ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -h
```

Verified image line: ZAP 2.17.1. Pin a digest in CI.

Limitations: baseline is a shallow passive scan; authenticated scans need a
correctly configured context; alert volume is high.

## Nuclei — template scanning

```bash
go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
nuclei -version              # verified 3.11.1
nuclei -update-templates
nuclei -validate -t ../../rules/nuclei/
```

Limitations: templates are executable content; matches are hypotheses; the
default rate is far too aggressive for shared environments.

## Strix — AI-assisted pentest

```bash
# Read the installer before running it; prefer a package manager if you cannot.
pipx install strix-agent     # alternative to the install script
strix --version              # verified 1.8.0
docker info > /dev/null && echo "docker ok"
```

Requires Docker and an LLM provider. See `skills/bloomcore-strix-testing`.

Limitations: needs a paid provider; actively attacks targets; findings require
validation; run attended.

## Optional tools

| Tool | Install | Use |
|---|---|---|
| osv-scanner | release binary | Broader dependency-vulnerability coverage |
| syft | `brew install syft` | SBOM formats Trivy does not emit |
| grype | `brew install grype` | Scan SBOMs/images |
| checkov | `pipx install checkov` | Broader IaC rules |
| trufflehog | release binary | Secret scanning with live verification (AGPL) |

See `tools/EVALUATED_TOOLS_REGISTER.md` for licence notes and verdicts.

## Which tools are required

| Module | Required tool |
|---|---|
| Source static | semgrep |
| Dependencies, containers, IaC, SBOM | trivy |
| Secrets | gitleaks (or trivy secret) |
| Passive DAST, API scan | docker + ZAP image |
| Template scan | nuclei |
| AI-assisted | strix + docker + LLM |

A project with no web surface needs none of the network tools. A marketing site
needs only the source and dependency tools. Do not install everything by default.

## Air-gapped environments

- Semgrep: mirror the rulesets you use.
- Trivy: copy the vulnerability database cache.
- Nuclei: copy `nuclei-templates` at a pinned tag.
- ZAP: pull the image on a connected host and export it (`docker save`).
- Strix: not practical without provider access; skip it.

Record what was mirrored and its date.
