# BloomCore global engineering rules

Canonical standard (private; requires GitHub authentication):
https://github.com/Delkay-byte/BloomCore-Engineering-Standards

Adopted standard version: **v1.1** — `BC-SEC-STD-001`.
Adopted toolkit version: **v1.1.2**.

## Apply the standard

- BloomCore Engineering Standards are **mandatory** for every BloomCore-owned or
  commissioned project. Follow the current standard and the current repository's
  `AGENTS.md`.
- Load `@bloomcore-secure-engineering` for work affecting code, APIs,
  authentication, data, integrations, infrastructure, testing, security or releases.
- Treat security, privacy, tenant boundaries, business invariants, reliability and
  realistic tests as acceptance criteria, not optional cleanup.
- Inspect actual code and configuration. Distinguish verified evidence, assumptions
  and unknowns. Never invent product rules or provider capabilities.

## The scalability and resilience principle

> Aim to build an application that can scale horizontally, preserve data correctness under concurrency, resist automated abuse, recover from failures and remain responsive when external services are unavailable.

Consider this principle in every architecture decision: horizontal growth without
redesign, transaction/constraint/idempotency choices for concurrency, layered
abuse controls, dependency-failure behaviour, and keeping the critical journey
responsive when a provider is slow. Normative detail: standard §16.

- Never assume a product uses infrastructure that has not actually been
  implemented. Do not describe a queue, cache, replica, cluster, CDN or WAF that
  is absent from the repository, the infrastructure code and the deployed
  environment.
- Always distinguish **proposed architecture**, **implemented code** and
  **deployed infrastructure** when reporting.

## Frontend and UI/UX work

- For any frontend task — new interface, redesign, animation, polish or audit —
  load `creative-frontend-craft` (`skills/creative-frontend-craft/`) and apply
  `standards/FRONTEND_UI_UX_STANDARD.md`.
- Use the `ui-ux-pro-max` skill as well whenever it is installed and relevant.
- The frontend standard applies to new interfaces **and** to redesigns of existing
  UI. Preserve established product identity; do not replace the brand to look modern.
- **Every substantial frontend phase must end with desktop, tablet and mobile
  browser QA**, functional interaction testing, accessibility checks and visual
  inspection for clipping, overlap and broken responsive layout — and the
  discovered defects must be fixed before the next phase.
- A successful build is not frontend acceptance. Every visible control must work.

## Evidence and safety

- Use synthetic data and isolated environments for security and performance
  testing. Never run destructive, stress or DDoS tests against production without
  explicit written scope and approval.
- Never expose secrets, credentials or real customer data. Never weaken
  authentication, authorisation, tenant isolation, CI gates or auditability to make
  a task pass.
- Never change production settings, push, merge or deploy without explicit owner
  approval. Report exact commands, results, unverified assumptions and remaining
  risks.
