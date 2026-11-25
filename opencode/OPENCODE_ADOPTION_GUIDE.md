# Adopting the BloomCore Standard in OpenCode and Other Coding Agents

## The important design decision

Do not paste the full security manual into every prompt. Use three levels:

1. **Always-loaded short rules** — a small global `AGENTS.md` and a small project `AGENTS.md` tell the agent that the standard is mandatory.
2. **On-demand skill** — a reusable `bloomcore-secure-engineering` skill contains the full workflow and points to the master standard. The agent loads it when building, changing, reviewing or testing software.
3. **Enforced CI gates** — tests and scanners run automatically and block unsafe merges/releases. Instructions alone cannot enforce behaviour reliably.

Keep the standards and skill in a private BloomCore-owned repository, then distribute a reviewed copy to developer machines and product repositories. Version the standard so each project can say which version it follows.

## 1. OpenCode global instruction file

Create this file on the developer machine:

`~/.config/opencode/AGENTS.md`

Windows example:

`C:\Users\<YOUR_WINDOWS_USER>\.config\opencode\AGENTS.md`

Suggested content:

```md
# BloomCore global engineering rules

- For every software task, follow the BloomCore Secure Engineering & Real-World Quality Standard.
- Before material implementation, review the project AGENTS.md and load the `bloomcore-secure-engineering` skill when the task affects application code, APIs, data, authentication, infrastructure, integrations, testing or releases.
- Treat security, privacy, tenant isolation, business invariants, reliability and realistic testing as acceptance criteria—not optional cleanup.
- Inspect the real project architecture and current behaviour before proposing changes. Never invent product rules or provider capabilities.
- Use synthetic data and isolated environments for security/performance testing. Never run destructive, stress or DDoS tests against production without explicit written scope and approval.
- Do not expose secrets or real customer data. Do not push, merge, modify production settings or deploy without explicit owner approval.
- Report evidence, test commands/results, unverified assumptions, risks and owner-only actions.
```

## 2. Install the global skill

Create:

`~/.config/opencode/skills/bloomcore-secure-engineering/SKILL.md`

Copy the supplied `templates/bloomcore-secure-engineering/SKILL.md` into that location. OpenCode discovers global skills from the user configuration directory. Keep the skill's frontmatter description specific so it is discoverable, and keep detailed reference material in separate files rather than adding a huge prompt to every session.

## 3. Add project-level instructions to every product repository

Copy `templates/AGENTS.md` to the repository root as `AGENTS.md`. Then add the product-specific architecture, commands, role names and existing test conventions. The project file must identify the required standard version and state where its private security/test documentation lives.

Do not copy product-specific secrets or confidential business details into a global file. Global instructions apply to every repo; product facts belong in the product repo or its restricted documentation store.

## 4. Make it enforceable in CI

For each repository, have the agent inspect the current stack and create a CI workflow that runs the applicable checks on every pull request and protected branch:

- Formatting, lint, type checking and build.
- Unit/component tests.
- Integration/API tests using isolated databases/services.
- Permission and cross-tenant regression tests.
- Critical Playwright user journeys.
- Dependency/SCA and secret scanning.
- SAST where supported.
- Migration validation.
- Accessibility smoke checks on critical flows.
- Scheduled or release-time DAST against staging.
- Performance tests on a controlled schedule/environment, not every tiny PR unless cost and runtime make that sensible.

Make critical tests and secret detection required status checks in GitHub branch protection/rulesets. Keep manual approval for production deploys. The exact workflow differs by project; do not copy a generic YAML file without verifying its commands and service dependencies.

## 5. Recommended standard repository

Create a private repository such as `BloomCore-Engineering-Standards` containing:

```text
BloomCore-Engineering-Standards/
├── README.md
├── standard/
│   └── BLOOMCORE_SECURE_ENGINEERING_AND_QUALITY_STANDARD.md
├── opencode/
│   ├── AGENTS.md
│   └── skills/
│       └── bloomcore-secure-engineering/
│           └── SKILL.md
├── templates/
│   ├── AGENTS.md
│   ├── SECURITY_PROFILE.md
│   ├── THREAT_MODEL.md
│   ├── TEST_STRATEGY.md
│   └── REAL_WORLD_SCENARIO_CATALOGUE.md
└── changelog/
    └── CHANGELOG.md
```

Pin a standard version in each product. Changes to the shared standard should be reviewed and released as a version; do not silently change requirements in the middle of an important product release.

## 6. First-time rollout sequence

1. Use the MaaCash audit prompt to produce the product-specific compendium and gap assessment.
2. Review the findings and decide what belongs in the shared company standard versus MaaCash-only rules.
3. Install the global OpenCode instruction and skill on the development machine.
4. Add a short project `AGENTS.md` to each active repository.
5. Introduce CI checks incrementally: start with existing tests, secret scanning, dependency scanning, build/type checks and critical permission regression tests.
6. Add Playwright, DAST, accessibility and k6 only where appropriate to the project and risk.
7. Configure GitHub required checks and protected deployment approvals manually after verifying the workflows.
8. Add a release checklist so a green test run is not mistaken for an authorised deployment.

## 7. How to use it in a prompt

The agent should discover the global skill automatically. For an explicit task, begin with:

```text
Load @bloomcore-secure-engineering and follow the current BloomCore standard.
Inspect the existing implementation first. State the applicable security and testing gates.
Do not change production, push, merge or deploy without my explicit approval.
```

For a new feature, require a threat/abuse review, relevant role matrix, tests at the appropriate layers and updated documentation. For a bug fix, require a regression test that would have failed before the fix. For a production-readiness review, require test results, security findings, operational readiness and explicit unknowns.

## 8. Limits

A skill and `AGENTS.md` guide the agent; they do not technically guarantee that the agent follows the policy. CI gates, protected branches, least-privilege credentials, human review and production access controls provide enforcement. Do not let a coding agent change its own guardrails or weaken required status checks as part of an ordinary feature task.
