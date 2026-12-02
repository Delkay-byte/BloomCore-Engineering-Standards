---
name: bloomcore-trivy-scanning
description: Run Trivy for dependency, container, IaC and secret scanning plus SBOM generation, with ignore-file governance and a dependency/infrastructure review checklist.
---

# Trivy scanning

Trivy covers several areas with one binary. Each area uses different flags, and
it is easy to believe you checked something you did not. Be precise about what
each command actually does.

Verified against Trivy 0.77.x.

## Install and verify

```bash
brew install trivy
# or: check the official install page for your platform
trivy --version
trivy image --download-db-only    # warm the vulnerability database
```

## What each scan actually checks

| Goal | Command | Checks |
|---|---|---|
| Dependency vulnerabilities | `trivy fs --scanners vuln .` | Known CVEs in OS packages and language dependencies |
| Secret exposure | `trivy fs --scanners secret .` | Patterns that look like credentials |
| IaC misconfiguration | `trivy config .` | Build-time config in Terraform, Helm, Kubernetes, Dockerfiles |
| Container image | `trivy image --scanners vuln <image>` | CVEs in the image's packages |
| Licences | `trivy fs --scanners license .` | Dependency licence identifiers |
| SBOM | `trivy fs --format cyclonedx .` | Inventory, not a vulnerability check by itself |

It does **not**: test runtime configuration of a live system, check database
permissions, verify backups, or assess application authorisation. Do not claim it
does.

## Toolkit invocations

```bash
python -m bloomcore_sec scan-deps   --record assessments/<ID>/scope.json --path . \
  --scanners vuln,secret --severity CRITICAL,HIGH,MEDIUM --out evidence/trivy-fs.json

python -m bloomcore_sec scan-image  --record assessments/<ID>/scope.json \
  --image example/api:tag --out evidence/trivy-image.json

python -m bloomcore_sec scan-iac    --record assessments/<ID>/scope.json --path . \
  --out evidence/trivy-config.json

python -m bloomcore_sec scan-sbom   --record assessments/<ID>/scope.json --path . \
  --format cyclonedx --out evidence/sbom.json
```

## Ignore-file governance

A `.trivyignore` suppresses findings. Every line is an accepted risk.

- Use the annotation format in `configs/trivy/trivyignore.template`:
  `BC-REASON`, `BC-OWNER`, `BC-EXPIRES`.
- `toolkit/validate.py` fails when an ignore is expired or missing an owner.
- Prefer upgrading. An ignore is a last resort with a dated plan.
- Never ignore by severity. Ignore a specific CVE with a specific reason.
- A secret finding is never ignored: rotate the credential first.

## Dependency and infrastructure review checklist

Trivy covers part of this. The rest needs a human.

**Dependencies**
- [ ] Vulnerable packages identified and triaged.
- [ ] Unmaintained packages identified (no release in 24+ months, archived repo).
- [ ] Lockfile present and committed; integrity verified.
- [ ] Dependency sources are the official registry, not a fork or a URL.
- [ ] Transitive dependencies reviewed, not just direct ones.

**Containers**
- [ ] Base images are minimal and from a trusted registry.
- [ ] Base image digests pinned, not floating tags.
- [ ] Container does not run as root.
- [ ] No secrets baked into layers.
- [ ] Read-only filesystem and dropped capabilities where feasible.

**Infrastructure**
- [ ] Exposed services: only the intended ports; management interfaces not public.
- [ ] Environment configuration: production values not in build artifacts.
- [ ] Secrets: in a secret manager, not env files in the repo.
- [ ] Database: not publicly reachable, least-privilege service identity, TLS on.
- [ ] Storage: object permissions private by default; no public buckets.
- [ ] Cloud configuration: reviewed for public access paths and over-broad IAM.
- [ ] Backup and recovery: backups exist, are protected, and a restore has been
  tested. A backup that has never been restored is not evidence.

## Remediation and rescan

1. Record the finding with the installed and fixed versions.
2. Fix by upgrading; if no fix exists, document the compensating control and the
   expiry of the acceptance.
3. Rescan the same target and record the result. Do not mark resolved without a
   clean rescan.
4. Regenerate the SBOM after the change.

## Related

- `bloomcore-semgrep-review` — source-level issues Trivy cannot see.
- `bloomcore-infrastructure-security` — the operational checks Trivy does not do.
- `bloomcore-security-remediation` — fix verification.
