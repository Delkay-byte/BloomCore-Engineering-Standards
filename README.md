# BloomCore Engineering Standards

Canonical private source of truth for BloomCore's secure engineering, testing,
quality and AI-agent rules — and the **security testing and assurance toolkit**
that puts them into practice.

- Standard version: **v1.1** (`BC-SEC-STD-001`) —
  `standard/BLOOMCORE_SECURE_ENGINEERING_AND_QUALITY_STANDARD.md`
- Toolkit version: **v1.1.2** — this repository
- Status: v1.1 is an additive release. It adds the scalability, concurrency,
  abuse-resistance and resilience principle (§16) and makes the frontend UI/UX
  standard (§17, `standards/FRONTEND_UI_UX_STANDARD.md`) mandatory. No v1.0
  requirement was removed, weakened or reinterpreted.

## The company principle

> Aim to build an application that can scale horizontally, preserve data correctness under concurrency, resist automated abuse, recover from failures and remain responsive when external services are unavailable.

Normative text: standard §16. Every product records its answers in the §16.8
architecture review table.

## What this repository governs

- The minimum secure-engineering baseline for BloomCore-owned or commissioned
  software, APIs, sites, integrations, internal tools and production services.
- The engineering acceptance criteria: backend authority, least privilege, tenant
  isolation, business invariants, privacy, realistic tests, observability,
  recovery and explicit release approval.
- **The scalability, concurrency, automated-abuse resistance and resilience
  principle** (standard §16): horizontal growth without redesign, correct data
  under concurrent access, layered resistance to automated abuse, recovery from
  dependency failure, and responsiveness when external services are unavailable.
- **The frontend UI/UX quality standard** (`standards/FRONTEND_UI_UX_STANDARD.md`):
  design-system discipline, prohibition of unconsidered "AI-generated" layouts,
  plain-language usability, mobile-first quality, accessibility, purposeful motion
  and a mandatory multi-viewport QA gate.
- **A reusable security testing and assurance capability**: agents, skills, a
  safety and authorisation framework, tool integrations, testing procedures,
  evidence and reporting standards, and a validation suite.
- Reusable OpenCode global instructions and skills.
- Starter templates for product security, threat, test, performance and
  environment documentation.
- A verified register of external standards and tool versions.

## What it does not govern

- Product-specific business rules, customer data, credentials, production
  configuration or customer contracts. Those belong in each product's restricted
  documentation.
- Legal conclusions, certifications or compliance claims. References to OWASP or
  NIST are frameworks, not certificates. A completed checklist is not compliance.
- Deployment approvals, branch protection or CI enforcement by themselves.
  Instructions guide agents; CI, protected branches, least-privilege credentials,
  human review and production access controls enforce behaviour.
- Analytics, advertising pixels, Meta Pixel, Facebook Pixel, Conversions API or
  any new tracking SDK. This repository covers defensive security, privacy,
  availability, testing, reliability and internal documentation only.

## The toolkit at a glance

**Assess, test, secure, and improve** every BloomCore application with the same
repeatable process instead of reconstructing it per project.

| Capability | Where |
|---|---|
| Safety and authorisation framework | `toolkit/docs/SAFETY_AND_AUTHORISATION.md` |
| Scope record validation and preflight | `toolkit/bloomcore_sec/` (CLI) |
| 7 specialist OpenCode agents | `agents/` |
| 17 modular OpenCode skills | `skills/` |
| Scalability, concurrency, abuse-resistance and resilience principle | `standard/…QUALITY_STANDARD.md` §16 |
| Frontend UI/UX quality standard | `standards/FRONTEND_UI_UX_STANDARD.md` |
| Creative frontend craft skill | `skills/creative-frontend-craft/` |
| Tool integrations: Semgrep, Trivy, gitleaks, ZAP, Nuclei, Strix | `configs/`, skills, CLI |
| ASVS 5.0 and WSTG mappings | `standards/ASVS_5_MAPPING.md`, `standards/WSTG_MAPPING.md` |
| Specialist testing procedures | `standards/AUTHENTICATION_TESTING.md`, `TENANT_ISOLATION_TESTING.md`, `FINANCIAL_INTEGRITY_TESTING.md`, `DATA_PROTECTION_TESTING.md`, `INFRASTRUCTURE_SECURITY.md`, `API_SECURITY_TESTING.md` |
| Findings and evidence standard | `toolkit/docs/FINDING_AND_EVIDENCE_STANDARD.md` |
| 20 assessment/report templates | `templates/security-assessment/` |
| Evaluated-tools register | `tools/EVALUATED_TOOLS_REGISTER.md` |
| Project security profiles | `configs/profiles/`, `profiles/` |
| Validation suite | `toolkit/validate.py`, `toolkit/tests/` |

**Safety principle:** make attacks difficult, limit what an attacker can do,
detect incidents quickly, recover safely, and establish clear responsibilities if
something goes wrong. An assessment demonstrates whether those properties hold;
it does not create them.

## Quick start

```bash
# 1. Verify the toolkit itself
python toolkit/validate.py

# 2. Create an assessment workspace
cd toolkit
python -m bloomcore_sec scope new --out ../assessments/BC-SAT-2026-001/scope.json \
  --application "Example App" --profile local

# 3. Validate authorisation (must exit 0)
python -m bloomcore_sec scope validate --record ../assessments/BC-SAT-2026-001/scope.json

# 4. Check a target before contacting it
python -m bloomcore_sec preflight --record ../assessments/BC-SAT-2026-001/scope.json \
  --action passive --target http://127.0.0.1:8080
```

Full walkthrough: `docs/QUICK_START.md`. Operating procedure:
`toolkit/docs/WORKFLOW_GUIDE.md`.

## The safety framework, in one table

| Profile | Permits | Ceiling |
|---|---|---|
| `local` isolated lab | Passive, active non-destructive, and approved destructive/exploit tests on a resettable environment | 50 rps, concurrency 16 |
| `staging` controlled | Passive and active non-destructive, with explicit authorisation | 20 rps, concurrency 8 |
| `production` live | Passive by default; active only with two independent approvals; destructive never | 5 rps, concurrency 2 |

Enforced in code for calls that go through the toolkit: `preflight` refuses rather
than warning, and network-capable tools (`nuclei`, `docker`, `strix`) refuse to run
without a preflight authorisation token. Exit code 3 is a refusal, 4 is a missing
tool: read it, do not route around it.

This is **not** a sandbox. An agent with shell access can still call a scanner
directly, and the OpenCode `permissions:` blocks are enforced by the host, not by
this repository. `toolkit/docs/SAFETY_AND_AUTHORISATION.md` §4.1 states exactly what
is enforced and what is advisory. Do not read the framework as a guarantee.

## Install on a developer machine

1. Clone this private repository with a GitHub-authenticated account.
2. Copy `opencode/AGENTS.md` and merge it into `~/.config/opencode/AGENTS.md`.
   Preserve unrelated rules; back up the original first.
3. Copy `opencode/skills/bloomcore-secure-engineering/` and `skills/` into
   `~/.config/opencode/skills/`, and `agents/` into `~/.config/opencode/agents/`.
4. Merge the `references.bloomcore-standards` entry from
   `opencode/OPENCODE_ADOPTION_GUIDE.md` into the existing
   `~/.config/opencode/opencode.json(c)`. Do not replace the whole file.
5. In each product repository, merge `templates/AGENTS.md` into the root
   `AGENTS.md`, pin the adopted versions and add the canonical repository URL.

A private repository reference requires valid GitHub authentication. If cloning
fails, keep the locally installed skill and instructions and report the blocker
rather than making the repository public.

Detail: `docs/INSTALL_AND_ADOPTION.md`.

## Adopt a pinned version in a product

- Record the adopted standard version **and** toolkit version in the product's
  root `AGENTS.md` and security profile.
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
4. Merge to `main`, add a dated changelog entry, and tag a new version.
5. Products then opt into the new version through their own reviewed update.

No security requirement may be silently lowered. Corrections are recorded in the
changelog with the original text and reason. Changing a safety control requires
its own reviewed proposal — see `docs/VERSIONING_AND_MAINTENANCE.md`.

## Enforcement

Required checks, protected branches, required reviews, secret scanning, least
privilege, manual production approval and monitored release procedures provide
enforcement. A green test suite or an agent following this standard is not proof
of security or production readiness.

**The toolkit is a capability, not a certificate.** It cannot make an
unauthorised test authorised, and passing its checks does not mean an application
is secure.

## Repository layout

```
standard/        BC-SEC-STD-001 v1.1
opencode/        existing global instructions, adoption guide, original skill
agents/          7 specialist security agents
skills/          17 modular skills (16 security + creative-frontend-craft)
toolkit/         Python CLI, safety framework, tests, validator, operating docs
configs/         ZAP, nuclei, semgrep, trivy, gitleaks, project-profile templates
rules/           BloomCore Semgrep and Nuclei rules
standards/       specialist testing procedures, ASVS/WSTG mappings, CI guidance,
                 frontend UI/UX standard
templates/       product templates + 20 security-assessment templates
tools/           evaluated-tools register
profiles/        per-application security profiles
docs/            repository-level guides
evidence/        evidence conventions (contents excluded from git)
references/      standards and version register
changelog/       dated change history
```

## Documentation index

`docs/README.md` routes every question to the right document.
