# Versioning and maintenance policy

## Two version numbers

1. **Standard version** — `BC-SEC-STD-001` v1.1. Changes only through the review
   process. A product pins the version it follows.
2. **Toolkit version** — `1.1.2` for the security testing and assurance toolkit
   (this release). Independent of the standard version, because tools change
   faster than requirements.

A toolkit upgrade does not automatically change the standard. A standard upgrade
may require toolkit changes.

## Semantic versioning for the standard

| Change | Version bump |
|---|---|
| New normative requirement, new mandatory standard document, new required record | minor (`1.0` → `1.1`) |
| Clarification that does not change what a product must do | patch (`1.1` → `1.1.1`) |
| Removing, weakening or reinterpreting an existing requirement; changing a safety control | major (`1.1` → `2.0`) |

The standard is the product. A change that makes an existing accepted application
non-compliant is at least minor, and is never merged without an adoption note for
products already pinned to the previous version.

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
| Frontend standard and design-token expectations | every release | standards owner |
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

## This release (1.1.2)

v1.1.0 added the security testing and assurance toolkit alongside the existing
standard, without changing any v1.0 requirement. v1.1.1 corrects defects found by
the pre-push security review: preflight authority is now required by the runner
for network tools, the auditor's git permission was fixed, normalisers handle
malformed output, evidence paths are confined, and the enforcement claims in the
docs now match what the code actually does. See `changelog/CHANGELOG.md`.

## Standard v1.1 (2026-12-10)

The toolkit version stays at `1.1.2`; no toolkit functionality changed. Only the
validator gained documentation gates for the new normative content.

- Added standard §16, the scalability, concurrency, abuse-resistance and resilience
  principle, with a mandatory §16.8 architecture review record.
- Added `standards/FRONTEND_UI_UX_STANDARD.md` and §17, making frontend quality,
  multi-viewport QA and accessibility engineering acceptance criteria.
- Added `skills/creative-frontend-craft/` (17 skills total).
- Extended §18 (definition of done) for concurrency tests, dependency-failure
  behaviour and the frontend QA gate.
- No v1.0 requirement was removed, weakened or reinterpreted.
