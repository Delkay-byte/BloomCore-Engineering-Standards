# Evaluated security tools register

**Verified:** 2026-12-02. Versions are the latest public release observed on that
date via each project's official release feed. They are **not** mandatory
upgrades; each product pins what fits its stack.

**Status legend**

- **Adopted** — integrated in this toolkit, documented, wrapped by the CLI.
- **Approved optional** — recommended, not wrapped; use per product decision.
- **Under evaluation** — promising, not yet validated for BloomCore use.
- **Rejected** — assessed and declined, with the reason.

Assessed for every entry: source and ownership, maintenance, licence, reputation,
compatibility, install complexity, false-positive character, overlap, value.

---

## Integration validation status

Honest per-tool status as of 2026-12-02. "Documented" is not "tested".

| Tool | Wrapper | CLI flags verified against | Executed against a real binary | Notes |
|---|---|---|---|---|
| semgrep | `scan-source` | Official CLI reference | **Yes** — 1.187.0 installed in an isolated venv; custom rules run over a synthetic fixture; wrapper + normalise + gate verified end to end | The only tool with a true end-to-end execution |
| trivy | `scan-deps`, `scan-image`, `scan-iac`, `scan-sbom` | Official CLI reference pages | No | Argv construction and dry-run verified; normaliser tested with synthetic fixtures only |
| gitleaks | `scan-secrets` | Official README | No | Argv and normaliser verified with fixtures |
| zap | `scan-web`, `scan-api` | ZAP Docker baseline/API scan docs | No | Docker present on the review host; image not pulled and no scan run. Context/policy XML syntax validated |
| nuclei | `scan-nuclei` | Running guide + upstream `main.go` flag definitions | No | Not installed on the review host. Template/exclusion argv verified by dry-run only |
| strix | `strix` | Official README | No | Not installed; needs Docker + an LLM key. Argv verified by dry-run only |

Consequences of this table:

- Do not describe the toolkit as having "tested all integrations".
- Do not run Trivy/Nuclei/ZAP for the first time against anything other than the
  local lab, because their argv has not yet been proven against a live binary.
- The first use of each unexecuted tool should be treated as an integration test,
  with the command reviewed (`--dry-run`) before it runs.

## Adopted

| Tool | Version | Purpose | Licence | Maintenance | Platforms | Recommended use | Limitations | Install |
|---|---|---|---|---|---|---|---|---|
| **semgrep** | 1.187.0 | SAST, custom rules | LGPL-2.1 (OSS) | Very active | Linux/macOS/Win | Every code scan | Pattern-based; cannot see authorisation logic; Pro rules licensed | `pipx install semgrep` |
| **trivy** | 0.77.0 | Deps, containers, IaC, secrets, SBOM | Apache-2.0 | Very active | All | Every repo and image | Does not test runtime config or app logic | `brew install trivy` / release binary |
| **gitleaks** | 8.30.1 | Secret scanning | MIT | Active | All | Every repo, pre-commit and CI | Regex-based; needs a narrow allowlist; history scan is noisy by design | `go install` / release binary |
| **nuclei** | 3.11.1 | Template-based discovery | MIT | Very active | All | Staging, targeted, rate-limited | Templates are executable; match ≠ vulnerability; intrusive tags excluded | `go install` |
| **zap** (Docker) | 2.17.1 | DAST baseline, API scan | Apache-2.0 | Very active | Docker | Passive everywhere; active in lab/staging | Baseline is shallow; needs context config for auth; noisy alerts | `docker pull ghcr.io/zaproxy/zaproxy:stable` |
| **strix** | 1.8.0 | AI-assisted pentest | Apache-2.0 | Very active | Docker + LLM | Authorised, scoped, attended runs | Needs paid LLM; actively attacks; output needs validation; sandbox required | `curl -sSL https://strix.ai/install \| bash` |

## Approved optional

| Tool | Version | Purpose | Licence | Why approved | Caveat |
|---|---|---|---|---|---|
| **osv-scanner** | 2.7.1 | Dependency vulns via OSV database | Apache-2.0 | Best-in-class coverage of ecosystem vulnerabilities; complements Trivy | Overlaps Trivy; pick one per repo to avoid duplicate noise |
| **syft** | 1.57.2 | SBOM generation | Apache-2.0 | Wider ecosystem support than Trivy for SBOM formats | Trivy SBOM is enough unless a specific format is required |
| **grype** | 0.122.1 | Vulnerability scan of SBOMs/images | Apache-2.0 | Good when paired with syft in a supply-chain pipeline | Overlaps Trivy image |
| **checkov** | 3.4.14 | IaC scanning | Apache-2.0 | Broader IaC rule set than Trivy for some providers | High false-positive rate; needs a tuned baseline |
| **trufflehog** | 3.100.1 | Secret scanning with verification | AGPL-3.0 | Verifies whether a found secret is live, which reduces triage | AGPL: review licence obligations before embedding |

## Under evaluation

| Tool | Version | Area | Open question |
|---|---|---|---|
| **scorecard** (OSSF) | 5.7.0 | Supply-chain posture of dependencies | Value vs. operational cost of scoring every dependency |
| **cosign** | 3.1.6 | Artifact signing/verification | Requires an adopted signing process first; no signing today |
| **defectdojo** | 3.5.400 | Findings management | Worth it only at multi-project scale; JSON findings suffice now |
| **blint** (OWASP dep-scan) | 4.1.1 | Binary/container static analysis | Unclear overlap with Trivy for BloomCore's stacks |

## Rejected

| Tool / class | Reason |
|---|---|
| Commercial AI pentest SaaS platforms | Cost, data-egress risk, and unclear scope enforcement; Strix+ZAP+Nuclei cover the need |
| Mass internet scanners (e.g. Shodan-style enumeration tools) | Not relevant to assessing BloomCore's own applications; legal risk if misused |
| Automated exploitation frameworks run unattended | Unacceptable risk against any live target; manual/lab use only if ever needed |
| DDoS/load generators in the security toolkit | Separate performance programme; conflating them invites production accidents |
| Generic "security score" SaaS badges | Produce a number with no evidence; explicitly excluded by the reporting standard |
| Unmaintained one-off scanners (no release in 24+ months) | Supply-chain risk and stale rule sets |
| Any tool requiring a network-wide agent install | Out of scope for application assessment; infrastructure team owns it |

## Supply-chain rules for adopting a new tool

1. Official source only: the project's own repository or registry.
2. Check the licence against how BloomCore will use it.
3. Check the last release date and last commit. No release in 24 months is a
   warning.
4. Read the install script before running it. Prefer a package manager.
5. Pin the version. Never `latest` in CI.
6. Run it against the synthetic fixture first.
7. Record it here with status and, if rejected, the reason.
