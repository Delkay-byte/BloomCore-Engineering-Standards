# Project Engineering Instructions — BloomCore

## Mandatory standard

This repository follows **BloomCore Secure Engineering & Real-World Quality Standard v1.1** (`BC-SEC-STD-001`). Canonical private source: https://github.com/Delkay-byte/BloomCore-Engineering-Standards (requires GitHub authentication). Treat security, privacy, business-rule integrity, tenant isolation, reliability and realistic testing as acceptance criteria.

Adopt a released version only. If the standards repository change you depend on is
still an open pull request, record the version as **provisional**, name the branch
or commit, and do not describe it as a released standard.

For tasks affecting code, APIs, authentication, data, integrations, infrastructure, tests or releases, load `@bloomcore-secure-engineering` and consult the project's `docs/security/` and `docs/testing/` guidance.

## Scalability and resilience principle

> Aim to build an application that can scale horizontally, preserve data correctness under concurrency, resist automated abuse, recover from failures and remain responsive when external services are unavailable.

Apply it in architecture decisions, and keep the standard's §16.8 architecture
review record current: deployment shape, primary bottleneck, critical invariants
and the mechanism enforcing each, abuse controls per layer, the dependency-failure
matrix, recovery objectives and restore-drill evidence, and capacity-test evidence
with its limitations. Do not assume infrastructure that has not been implemented.

## Frontend and UI/UX

- Frontend work (new UI, redesign, animation, audit) must load `creative-frontend-craft` and follow `standards/FRONTEND_UI_UX_STANDARD.md`.
- Use `ui-ux-pro-max` as well when available and relevant.
- The frontend standard applies to new interfaces and to redesigns of existing UI. Keep the established product identity.
- Every substantial frontend phase ends with desktop, tablet and mobile browser QA, functional interaction testing, accessibility checks and visual inspection; fix discovered defects before the next phase. A successful build is not frontend acceptance. Every visible control must work.

## Before changing code

- Inspect the existing architecture, conventions, commands, tests and actual business rules.
- Identify affected roles, resources, tenant/branch boundaries, sensitive data and failure modes.
- Do not invent or silently change product rules.
- Prefer the smallest safe change consistent with the current architecture.

## Required verification

- Run the appropriate lint, type, build and existing test commands.
- Add regression tests for bugs and relevant security/permission tests for sensitive operations.
- Use integration and end-to-end/scenario tests for critical journeys; do not rely only on unit tests.
- Test concurrency on critical invariants, not only sequential flows.
- Use synthetic data and isolated environments. Do not run destructive, stress or DDoS tests against production.
- Record exact commands, results, limitations and unverified assumptions.

## Security and privacy

- Enforce authentication, authorisation, tenant/branch scope and validation on the backend.
- Never expose secrets or real customer data in source, logs, reports, examples or test fixtures.
- Do not treat frontend hiding, minification, obfuscation or robots.txt as security controls.
- Do not add tracking/analytics SDKs unless explicitly requested and approved.

## Change and release controls

- Do not push, merge, alter repository permissions, change production settings, rotate live credentials or deploy without explicit owner approval.
- Do not weaken security checks, tests or required CI gates to make a pipeline pass.
- Separate findings, recommended changes and implemented changes in reports.
