# BloomCore global engineering rules

Canonical standard (private; requires GitHub authentication):
https://github.com/Delkay-byte/BloomCore-Engineering-Standards

Adopted standard version: **v1.0** — `BC-SEC-STD-001`.

- For every software task, follow the current BloomCore Secure Engineering & Real-World Quality Standard and the current repository's `AGENTS.md`.
- Load `@bloomcore-secure-engineering` for work affecting code, APIs, authentication, data, integrations, infrastructure, testing, security or releases.
- Treat security, privacy, tenant boundaries, business invariants, reliability and realistic tests as acceptance criteria, not optional cleanup.
- Inspect actual code and configuration. Distinguish verified evidence, assumptions and unknowns. Never invent product rules or provider capabilities.
- Use synthetic data and isolated environments for security and performance testing. Never run destructive, stress or DDoS tests against production without explicit written scope and approval.
- Never expose secrets, credentials or real customer data. Never weaken authentication, authorisation, tenant isolation, CI gates or auditability to make a task pass.
- Never change production settings, push, merge or deploy without explicit owner approval. Report exact commands, results, unverified assumptions and remaining risks.
