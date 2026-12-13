# Versioning and maintenance policy

## Two version numbers

1. **Standard version** — `BC-SEC-STD-001` v1.0. Changes only through the review
   process. A product pins the version it follows.
2. **Toolkit version** — `1.2.0` for the security testing and assurance toolkit
   (this release). Independent of the standard version, because tools change
   faster than requirements.

A toolkit upgrade does not automatically change the standard. A standard upgrade
may require toolkit changes.

## Semantic versioning for the toolkit

| Change | Version bump |
|---|---|
| New module, skill or template; new tool integration | minor (`1.1.0` → `1.2.0`) |
| Wording fix, corrected command, new example | patch (`1.1.0` → `1.1.1`) |
| A change that alters required behaviour, safety ceilings, or finding schema | major (`2.0.0`) |

Safety ceilings and finding-schema changes are **major** even when they look
small, because an existing downstream automation may depend on them.

## Review cadence

| Item | Cadence | Owner |
|---|---|---|
| Tool versions and status | every 6 months | toolkit maintainer |
| ASVS / WSTG / NIST references | every 6 months | standards owner |
| Safety framework | every release and after any incident | standards owner |
| Suppression files in products | every 6 months | product owner |
| Risk acceptances | at expiry | product owner |

## Deprecation

A tool, skill or template is deprecated before removal:

1. Mark it deprecated in this repository and the changelog with the reason.
2. Give one minor release of overlap.
3. Remove in the next major release.
4. Record what replaces it.

## Changing a safety control

Never in an ordinary feature branch. Requires:

- a written proposal naming the control and the risk,
- review by the standards owner,
- a changelog entry with the original wording and the reason,
- a major version bump if the change loosens anything.

Loosening a safety control is exactly the change a rushed reviewer approves
wrongly. Treat the proposal as a security change, not a documentation edit.

## Product adoption

- A product records the toolkit version and standard version it adopted.
- Products upgrade deliberately, after reading the changelog.
- Never change a product's adopted version silently during a release.

## Maintenance tasks per release

```bash
python toolkit/validate.py            # must pass
python -m unittest discover -s toolkit/tests -v
```

Then check the references register for stale versions. Mark anything unverified as
unverified rather than leaving a stale date.

## This release (1.2.0)

v1.1.0 added the security testing and assurance toolkit alongside the existing
standard, without changing any v1.0 requirement. v1.1.1 corrects defects found by
the pre-push security review: preflight authority is now required by the runner
for network tools, the auditor's git permission was fixed, normalisers handle
malformed output, evidence paths are confined, and the enforcement claims in the
docs now match what the code actually does. v1.1.2 committed the three test
fixtures a fresh clone was missing. See `changelog/CHANGELOG.md`.

v1.2.0 adds the tiered security & observability standard (`BC-SEC-STD-OBS-001`)
and its templates: checksum-pinned gitleaks binary, optional browser Sentry,
gentle k6 for static storefronts, and Semgrep/dependency audit, cross-side Sentry,
k6 remote-write and Prometheus/Grafana (private or authenticated `/metrics`) for
full-stack platforms. No v1.0 requirement changed; §12.1 points at it.
