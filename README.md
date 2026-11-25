# BloomCore Engineering Standards

Canonical private source of truth for BloomCore's secure engineering, testing,
quality and AI-agent rules. Standard version: **v1.0** (document ID
`BC-SEC-STD-001`), represented by `standard/BLOOMCORE_SECURE_ENGINEERING_AND_QUALITY_STANDARD.md`.

## What this repository governs

- Minimum secure-engineering baseline for BloomCore-owned or commissioned
  software, APIs, sites, integrations, internal tools and production services.
- Required engineering acceptance criteria: backend authority, least privilege,
  tenant isolation, business invariants, privacy, realistic tests, observability,
  recovery and explicit release approval.
- Reusable OpenCode global instructions and the `bloomcore-secure-engineering`
  skill.
- Starter templates for product security, threat, test, performance and
  environment documentation.
- A verified register of external standards and tool versions.

## What it does not govern

- Product-specific business rules, customer data, credentials, production
  configuration or customer contracts. Those belong in each product's restricted
  documentation.
- Legal conclusions, certifications or compliance claims. References to OWASP or
  NIST are frameworks, not certificates.
- Deployment approvals, branch protection or CI enforcement by themselves.
  Instructions guide agents; CI, protected branches, least-privilege credentials,
  human review and production access controls enforce behaviour.
- Analytics, advertising pixels, Meta Pixel, Facebook Pixel, Conversions API or
  any new tracking SDK. This repository covers defensive security, privacy,
  availability, testing, reliability and internal documentation only.

## Install on a developer machine

1. Clone this private repository with a GitHub-authenticated account.
2. Copy `opencode/AGENTS.md` and merge it into `~/.config/opencode/AGENTS.md`.
   Preserve unrelated rules; back up the original first.
3. Copy `opencode/skills/bloomcore-secure-engineering/` to
   `~/.config/opencode/skills/bloomcore-secure-engineering/`. Confirm the skill ID
   is exactly `bloomcore-secure-engineering`.
4. Merge the `references.bloomcore-standards` entry from
   `opencode/OPENCODE_ADOPTION_GUIDE.md` into the existing
   `~/.config/opencode/opencode.json(c)`. Do not replace the whole file.
5. In each product repository, merge `templates/AGENTS.md` into the root
   `AGENTS.md`, pin the adopted version and add the canonical repository URL.

A private repository reference requires valid GitHub authentication on the
machine. If cloning or fetching fails, keep the locally installed skill and
instructions and report the blocker rather than making the repository public.

## Adopt a pinned version in a product

- Record the adopted version in the product's root `AGENTS.md` and security
  profile.
- Products upgrade deliberately after reviewing `changelog/CHANGELOG.md` and the
  references register.
- Do not silently change a product's adopted version during a release.
- Each product records its actual stack, commands, roles, data classification,
  provider path and residual risks in its own restricted documents.

## Propose, review and release changes

1. Open a change proposal describing the requirement, current wording, rationale
   and affected products.
2. Re-check primary sources in `references/REFERENCES_AND_VERSION_REGISTER.md`.
   Never replace a final standard with a draft as a normative gate.
3. Review by the BloomCore owner or delegated engineering reviewer.
4. Merge to `main`, add a dated changelog entry, and tag a new standard version.
5. Products then opt into the new version through their own reviewed update.

No security requirement may be silently lowered. Corrections to the supplied
baseline are recorded in the changelog with the original text and reason.

## Enforcement

Required checks, protected branches, required reviews, secret scanning, least
privilege, manual production approval and monitored release procedures provide
enforcement. A green test suite or an agent following this standard is not proof
of security or production readiness. Each product must define its own stack
specific CI workflow after inspecting real scripts, dependencies, services and
secrets. See `templates/TEST_STRATEGY.md` for the gate categories.
