# Project Engineering Instructions — BloomCore

## Mandatory standard

This repository follows **BloomCore Secure Engineering & Real-World Quality Standard v1.0** (`BC-SEC-STD-001`). Canonical private source: https://github.com/Delkay-byte/BloomCore-Engineering-Standards (requires GitHub authentication). Treat security, privacy, business-rule integrity, tenant isolation, reliability and realistic testing as acceptance criteria.

For tasks affecting code, APIs, authentication, data, integrations, infrastructure, tests or releases, load `@bloomcore-secure-engineering` and consult the project's `docs/security/` and `docs/testing/` guidance.

## Before changing code

- Inspect the existing architecture, conventions, commands, tests and actual business rules.
- Identify affected roles, resources, tenant/branch boundaries, sensitive data and failure modes.
- Do not invent or silently change product rules.
- Prefer the smallest safe change consistent with the current architecture.

## Required verification

- Run the appropriate lint, type, build and existing test commands.
- Add regression tests for bugs and relevant security/permission tests for sensitive operations.
- Use integration and end-to-end/scenario tests for critical journeys; do not rely only on unit tests.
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
