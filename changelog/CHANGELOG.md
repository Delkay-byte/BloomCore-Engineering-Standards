# Changelog — BloomCore Engineering Standards

All notable changes to the shared standard are recorded here with date,
version, author/reviewer and rationale. Do not silently alter requirements.

## Standard v1.1 — 2026-12-10 — scalability/resilience principle and frontend quality standard

**Type:** Minor, purely additive. No v1.0 requirement was removed, weakened or
reinterpreted. The toolkit version is unchanged at `1.1.2`, because no toolkit
functionality changed; only documentation gates were added to `toolkit/validate.py`.

**Proposed by:** BloomCore Technologies (owner review required before merge).
**Base:** `main` at `1424577` (standard v1.0, toolkit v1.1.2).
**Branch:** `feat/scalability-and-frontend-standard`.

### 1. New non-negotiable engineering principle

Standard §16, "Scalability, concurrency, abuse resistance and resilience", with
this normative statement at §16.0:

> Aim to build an application that can scale horizontally, preserve data correctness under concurrency, resist automated abuse, recover from failures and remain responsive when external services are unavailable.

Also added as non-negotiable principle 9 in §1 so it is visible alongside the
existing principles.

Normative subsections, each written to be reviewable rather than aspirational:

| Section | Coverage |
|---|---|
| §16.1 Horizontal scalability | stateless instances, shared state, avoiding process-local memory and local filesystem dependence, load balancing/CDN/caching/pooling/queues/multiple instances as recorded decisions, bottleneck identification before launch, N-instance correctness. Explicitly does **not** mandate microservices, Redis, Kubernetes or multiple servers. |
| §16.2 Data correctness under concurrency | transactions and isolation, constraints, atomic conditional updates, optimistic/pessimistic locking, idempotency; named integrity failures (double booking, duplicate payment, duplicate credit, double refund); check-then-act race warning; caching never authoritative for financial truth; mandatory race testing. |
| §16.3 Automated abuse resistance | threat-modelling credential stuffing, OTP guessing, signup/referral abuse, enumeration, resource exhaustion, expensive-operation abuse and business-logic abuse; layered edge/application/data controls; endpoint-aware limits; bot detection with a legitimate-user path; provider-spend protection; WAF is not sufficient alone; mobile-carrier-NAT fairness; per-tenant blast-radius limits. |
| §16.4 Failure recovery and resilience | timeouts, bounded backoff with jitter, request budgets, idempotency, backpressure, circuit breakers, bulkheads, graceful degradation; per-dependency failure behaviour; authoritative-vs-derived-vs-notification state; never lose a booking because SMS/email failed (outbox pattern); backup/restore/DR/incident procedures; tested recovery, not asserted backups; replay-safe webhooks. |
| §16.5 Responsiveness under degraded conditions | external slowness must not block customer journeys; reliable background jobs with visibility; skeletons and progress states; duplicate-submission prevention and safe retries; verify before retrying a payment; monitoring of queues, workers, pools, latency and saturation. |
| §16.6 Evidence and capacity testing | proportionate measured evidence, p50/p95/p99, throughput, error rate, resource utilisation, tested environment and limitations stated, no local-test-proves-production claims, residual risk register. |
| §16.7 Architecture honesty | do not assume unimplemented infrastructure; distinguish proposed architecture, implemented code and deployed infrastructure; evidence labels. |
| §16.8 Minimum review record | a mandatory per-product table: deployment shape, primary bottleneck, critical invariants and enforcing mechanism, abuse controls, dependency-failure matrix, recovery objectives and restore-drill result, capacity evidence. |

**Why it is phrased with enduring obligations rather than a dated toolchain:** the
requirements describe properties a product must hold (correct under concurrency,
recoverable, bounded under abuse), not named products. A future stack change does
not invalidate the requirement.

### 2. New frontend UI/UX quality standard

- New normative document `standards/FRONTEND_UI_UX_STANDARD.md`
  (`BC-SEC-STD-FE-001`), incorporated into the standard by the new §17.
- New `templates/DESIGN_SYSTEM_ADOPTION.md`: the checklist a product completes to
  show the frontend standard was applied — tokens, component states, interaction
  requirements, and a responsive/accessibility matrix at 360 / 768 / 1280-1440 px.
  It is evidence, not decoration: a green build is not evidence for any row.
- Requires a design system before implementation: colour tokens including tinted
  and strong semantic variants, typography (display + body, tabular numerals for
  money), a spacing scale, named radii, named elevation levels, and a component
  inventory.
- Prohibits unconsidered "AI-generated" defaults with a named table: hero +
  exactly three cards, uniform card grids, cards inside cards, generic purple/cyan
  glows, arbitrary icons, repetitive feature sections, placeholder marketing copy,
  unmotivated motion, inconsistent radii/shadows, dashed "coming soon" panels, and
  a different visual language per page.
- Permits but does not mandate bento-grid and Claymorphism composition, with a rule
  that they must not be applied to dense tables or forms where they hurt legibility.
- Requires preserving established product identity during redesign.
- UX: plain language, visible outcome per action, working controls, **stable form
  focus while typing**, no validation-induced layout shift on the active field,
  actionable errors, consistent feedback, preserved state, duplicate-submit
  prevention, explicit empty/loading/success/error/offline states, skeletons for
  structured data instead of indefinite spinners.
- Mobile-first: 44–48 px tap targets, 16 px minimum input text, safe-area insets,
  fixed navigation must not cover content or CTAs, bottom navigation where it
  genuinely helps, a mobile representation for dense data, no unhandled horizontal
  page scroll.
- Accessibility: WCAG 2.2 AA target, contrast ratios, keyboard operability, visible
  focus, programmatic labels, no colour-only state, real semantics, live regions,
  reduced motion, 200% zoom, automated **plus** manual evidence.
- Motion: GPU-composited properties, restrained durations, focal-moment drama,
  mandatory `prefers-reduced-motion` fallback.
- Performance as UX: CLS control, no megabytes of JS for static content, bounded
  list rendering.
- §12 is the mandatory QA gate: desktop, tablet and mobile browser QA, functional
  interaction testing, accessibility checks, visual inspection and **correction of
  defects before the next phase**. A successful build is explicitly not acceptance.
- §13 requires honest frontend reporting: verified vs changed vs found-not-fixed vs
  not-accessible.

### 3. New skill

- Added `skills/creative-frontend-craft/SKILL.md`, supplied verbatim by the owner
  (frontmatter and structure preserved, not abridged).
- Skill inventory is now **17** (16 security skills + 1 frontend craft skill).
  Every hardcoded count in `README.md` and `docs/README.md` was updated from the
  validated inventory rather than edited by hand.
- Registered in `README.md` (capability table and layout), `docs/README.md`
  (map and routing table), `docs/AGENT_AND_SKILL_GUIDE.md` (skill table and an
  invocation example), `docs/INSTALL_AND_ADOPTION.md` (multi-agent install
  guidance), `opencode/AGENTS.md`, `templates/AGENTS.md`, and
  `toolkit/validate.py` (`EXPECTED_SKILLS`).
- No OpenCode-specific duplicate was created under `opencode/skills/`. The portable
  `SKILL.md` layout in `skills/` is the single canonical definition, so there is no
  second definition to drift.

### 4. Global instructions and adoption updates

- `opencode/AGENTS.md`: adopted version raised to v1.1, toolkit pinned at v1.1.2;
  added the principle, the frontend rules, the multi-viewport QA gate, the
  architecture-honesty rules, and the requirement to load `creative-frontend-craft`
  and `ui-ux-pro-max` for frontend work. Kept concise — the detailed procedure stays
  in the on-demand skill and standard document.
- `templates/AGENTS.md`: adopted version raised to v1.1; added the principle and
  the §16.8 record requirement; added a frontend section; added concurrency testing
  to required verification; added explicit guidance to label an unreleased standard
  as **provisional** rather than claiming adoption of a released version.
- `docs/INSTALL_AND_ADOPTION.md`: added the two-target adoption model, per-agent
  user-level skill paths with a warning not to assume they are shared, symlink
  versus verified-copy guidance, and the SHA-256 verification requirement.
- `docs/VERSIONING_AND_MAINTENANCE.md`: added **semantic versioning for the
  standard** (this was previously undefined — only the toolkit had rules), recorded
  v1.1, and added the frontend standard to the review cadence.

### 5. Validation

`toolkit/validate.py` gained `check_standard_docs`, which asserts:

- the §16.0 statement is present **verbatim** (whitespace-normalised comparison),
- the standard declares `**Version:** 1.1`,
- every required §16.1–§16.8, §17 and §18 heading exists,
- `standards/FRONTEND_UI_UX_STANDARD.md` exists with its §3/§4/§7/§8/§10/§12
  sections and the desktop/tablet/mobile QA requirement,
- `skills/creative-frontend-craft/SKILL.md` exists and still contains the
  `prefers-reduced-motion` and `44px to 48px` rules that make the skill safe.

These are documentation gates. Their purpose is to stop the normative content
silently disappearing in a later edit, which is a real regression for a repository
whose product is the standard itself.

**Results:** see the "Validation evidence" section below.

### 6. Files changed

```
standard/BLOOMCORE_SECURE_ENGINEERING_AND_QUALITY_STANDARD.md   §1 principle 9, header/version history, §16 new, §17 new, §18 renumbered+extended
standards/FRONTEND_UI_UX_STANDARD.md                            NEW
templates/DESIGN_SYSTEM_ADOPTION.md                              NEW (checklist for the frontend standard)
skills/creative-frontend-craft/SKILL.md                         NEW
toolkit/validate.py                                             EXPECTED_SKILLS +17, check_standard_docs, main() wiring
README.md                                                       version metadata, principle, capability table, layout, skill count
docs/README.md                                                  routing rows, map, skill count
docs/AGENT_AND_SKILL_GUIDE.md                                   skill table + invocation example
docs/INSTALL_AND_ADOPTION.md                                    adoption targets, per-agent paths, verification
docs/VERSIONING_AND_MAINTENANCE.md                              standard semver, cadence, this release
opencode/AGENTS.md                                              v1.1 global rules
templates/AGENTS.md                                             v1.1 product template
changelog/CHANGELOG.md                                          this entry
```

### 7. Reason

Two gaps were found in v1.0 by applying it to a real product:

1. The standard covered security, testing and operations, but never stated that a
   product must survive concurrency, growth, automated abuse and provider failure.
   Those requirements existed only implicitly, scattered across §6.1, §7, §10.4 and
   §12, so architecture decisions were inconsistent between products and capacity
   claims were unverifiable. §16 makes them explicit, reviewable and recorded.
2. The standard treated "realistic tests" as the quality bar but said nothing about
   interface quality beyond "success, empty, loading, error, retry and offline
   states" in the v1.0 definition of done (now §18). Products therefore passed
   technical review while shipping interfaces that were generic, unusable on a
   phone, or visibly unfinished. `standards/FRONTEND_UI_UX_STANDARD.md` makes visual
   quality, usability, mobile behaviour, accessibility and multi-viewport QA
   acceptance criteria.

### 8. Compatibility and adoption

- Additive: a product compliant with v1.0 is not made non-compliant by v1.1, but it
  now has additional §16.8 record and frontend obligations to schedule.
- Products pin the version they adopt. Upgrading to v1.1 is a deliberate, reviewed
  change and must not be made silently during a release.
- The standard version may not be published as adopted until this change is merged.
  Until then, downstream products must label v1.1 as **provisional**, naming the
  branch or commit.

### 9. Validation evidence

Recorded after the final commit on the branch. See "Validation evidence — standard
v1.1" at the end of this entry.

## v1.1.2 — 2026-12-02 — commit the test fixtures

**Type:** Corrective patch found during post-merge verification.

**Defect (High, fixed).** Three synthetic fixtures
(`toolkit/tests/fixtures/semgrep.json`, `trivy.json`, `nuclei.jsonl`) were never
committed. `.gitignore` patterns intended for scan output (`semgrep.json`,
`trivy*.json`, `nuclei*.jsonl`) matched them by filename anywhere in the tree.
Local tests passed only because the files existed on the development machine; a
**fresh clone failed 9 of 59 tests**, and `python toolkit/validate.py` on a fresh
clone would fail its normaliser checks.

This was missed by the pre-push review, which validated the working tree rather
than a clean checkout. That is the lesson recorded here: validate the artefact
that will actually be cloned.

**Fix.**
- `.gitignore` now re-includes `toolkit/tests/fixtures/*` explicitly, by file
  pattern rather than directory (negating a directory does not re-include files a
  later pattern already matched). Real scan output remains ignored: verified with
  `git check-ignore` in both directions.
- The three fixtures are committed.
- `toolkit/validate.py` gained a `check_fixtures_tracked` guard that compares the
  fixtures on disk with the git index and fails if any is untracked.

**Verification.** A fresh `git clone` of `main` was checked out and, after this
change, runs the full suite cleanly.

## v1.1.1 — 2026-12-02 — pre-push security review corrections

**Type:** Corrective patch to v1.1.0. **No v1.0 requirement changed.** The
`standard/` and `opencode/` baseline remains byte-identical to `main`.

This entry records defects found by an independent pre-push review of the
toolkit, and the fixes. Everything below is a change to the toolkit, not to the
engineering standard.

**Security-control defect fixed (High)**

- `runner.run()` executed any tool with any argv and had no scope awareness, so
  code calling it directly bypassed every preflight check. Network-capable tools
  (`nuclei`, `docker`, `strix`) now require an immutable `ExecutionAuthorization`
  minted only by an allowed preflight decision. The token carries the permitted
  action and target set, and the runner cross-checks any absolute URL in the argv
  against that target set. A refused preflight cannot mint one. Nine regression
  tests cover it. **This does not make the toolkit a sandbox** — see the new
  §4.1 in `toolkit/docs/SAFETY_AND_AUTHORISATION.md`, which now states exactly
  what is enforced and what remains advisory.

**Agent permission defect fixed (High)**

- `security-auditor` was granted shell `git read*`, which matches no real git
  subcommand, so the auditor could run no git command at all. Replaced with
  explicit `git log`/`show`/`diff`/`status` grants plus a catch-all deny, and the
  validator now rejects a git permission pattern that matches no real
  subcommand.

**Robustness defect fixed (Medium)**

- Normalisers crashed with an unhandled `AttributeError` (exit 5) when a tool's
  array field had an unexpected shape. All five normalisers now raise a
  `UsageError` (exit 2) with the field named. Eight regression tests added.

**Path-handling defect fixed (Medium)**

- A tool result `label` containing `../` could write evidence logs outside the
  evidence directory. Labels are now reduced to a filename and the resolved path
  is checked against the evidence directory. Two regression tests added.

**Contract mismatch fixed (Low)**

- A missing required tool produced exit 3 (refused). The documented contract says
  3 = refused, 4 = tool missing. `require_allowed()` now raises `ToolUnavailable`
  when every failing check is a missing tool. Two regression tests added.

**Documentation corrections (Medium)**

- Six backticked repository paths in skills did not exist: the
  infrastructure, WSTG, remediation and reporting skills pointed at
  `templates/*.md` instead of `templates/security-assessment/*.md`. Fixed, and the
  validator now checks every backticked repo path so this cannot regress.
- `README.md` and the safety guide claimed the framework was "enforced in code,
  not just documented". That overstated the position. Both now point to the
  enforced/advisory split in §4.1.
- `tools/EVALUATED_TOOLS_REGISTER.md` gained an explicit integration-validation
  table stating which tools were executed against a real binary and which were
  only documented or syntax-checked.

**Known pre-existing issues recorded, not changed**

Two dangling references exist in the v1.0 baseline and were deliberately left
untouched to preserve compatibility: `templates/bloomcore-secure-engineering/SKILL.md`
referenced by `opencode/OPENCODE_ADOPTION_GUIDE.md`, and
`docs/security/SECURITY_PROFILE.md` referenced by the standard. Both are listed as
known gaps in the validator so a new broken link still fails.

**Verification after these changes**

- `python toolkit/validate.py` — 177 checks pass.
- `python -m unittest discover -s toolkit/tests` — 59 tests pass.
- Semgrep 1.187.0 executed end to end (wrapper → normalise → gate) against a
  synthetic fixture: both custom rules fired on the unsafe sample, the safe
  tenant-scoped query was not flagged.

## v1.1.0 — 2026-12-02 — security testing and assurance toolkit

**Type:** Additive capability release. **No v1.0 requirement was changed,
lowered or reworded.** The standard document is untouched.

**Added — safety and authorisation framework**

- `toolkit/docs/SAFETY_AND_AUTHORISATION.md` — three environment profiles,
  denied-by-default action grants, ceilings, emergency stop, data handling and
  reporting obligations.
- `toolkit/bloomcore_sec/scope.py` — strict scope-record schema; unknown fields
  rejected so a typo cannot disable a control.
- `toolkit/bloomcore_sec/preflight.py` — 11 blocking checks; any failure refuses
  the operation rather than warning.

**Added — toolkit CLI (standard library only)**

- `toolkit/bloomcore_sec/` — scope validation, preflight, guarded wrappers for
  Semgrep, Trivy (fs/image/config/SBOM), gitleaks, ZAP (baseline/full/API),
  Nuclei and Strix; findings normalisation, severity gate and report generation.
- `toolkit/bloomcore_sec/findings.py` — one finding schema for all tools;
  every normaliser emits `likely`, never `confirmed`; secret values are withheld
  from output by design.
- `toolkit/bloomcore_sec/report.py` — JSON/Markdown/HTML reports with a
  non-configurable disclaimer and an honest "not measured" coverage default.

**Added — agents (7)**

`security-auditor`, `penetration-tester`, `api-security-tester`,
`auth-security-tester`, `tenant-isolation-tester`, `financial-integrity-tester`,
`security-remediation-reviewer`. Frontmatter follows the current OpenCode agent
format (`description`, `mode`, `permissions`).

**Added — skills (15 new, 16 total)**

`bloomcore-security-assessment`, `bloomcore-strix-testing`,
`bloomcore-zap-testing`, `bloomcore-nuclei-testing`,
`bloomcore-semgrep-review`, `bloomcore-trivy-scanning`,
`bloomcore-owasp-asvs`, `bloomcore-owasp-wstg`,
`bloomcore-authentication-testing`, `bloomcore-api-security-testing`,
`bloomcore-tenant-isolation-testing`, `bloomcore-financial-integrity-testing`,
`bloomcore-data-protection-testing`, `bloomcore-infrastructure-security`,
`bloomcore-security-remediation`, `bloomcore-security-reporting`.
The v1.0 `bloomcore-secure-engineering` skill is unchanged.

**Added — standards and mappings**

- `standards/ASVS_5_MAPPING.md` — chapter/section map to BloomCore test methods
  with required evidence. Original text; no ASVS content reproduced.
- `standards/WSTG_MAPPING.md` — 136-test corpus, applicability by application
  type, BloomCore methods. Original text.
- `standards/AUTHENTICATION_TESTING.md`, `API_SECURITY_TESTING.md`,
  `TENANT_ISOLATION_TESTING.md`, `FINANCIAL_INTEGRITY_TESTING.md`,
  `DATA_PROTECTION_TESTING.md`, `INFRASTRUCTURE_SECURITY.md`,
  `REMEDIATION_AND_RETEST.md`, `CONTINUOUS_SECURITY_INTEGRATION.md`.

**Added — templates (20)**

`templates/security-assessment/01…20` covering plan, authorisation, architecture
review, tool log, findings register, ASVS and WSTG matrices, the five specialist
assessments, remediation, retest, risk register, executive summary, final report,
incident record and recovery evidence.

**Added — configs, rules and profiles**

- `configs/zap/` context and baseline policy templates.
- `configs/nuclei/safe-profile.ini` — selection rules and forbidden templates.
- `configs/semgrep/policy.ini` — ruleset governance.
- `configs/trivy/trivyignore.template` — annotated expiring suppressions.
- `configs/gitleaks/gitleaks.template.toml` — narrow allowlist.
- `configs/profiles/PROJECT_PROFILE.template.yaml` — configurable application
  profile driving module selection.
- `rules/semgrep/` — multi-tenant scoping and client-supplied authorisation
  rules, plus authoring guidance.
- `rules/nuclei/` — template standards and structure.
- `profiles/maacash.example.md` — first-adopter example, explicitly not a shared
  assumption.

**Added — documentation and validation**

- `toolkit/docs/` — workflow, tools, finding/evidence standard, safety framework.
- `docs/` — quick start, install and adoption, agent/skill guide, evidence and
  reporting, troubleshooting, versioning, tool guide, index.
- `toolkit/validate.py` — 169-check repository self-validation including secret
  pattern scanning and an agent/skill/template inventory.
- `toolkit/tests/` — 39 unit tests over synthetic fixtures in
  `toolkit/tests/fixtures/`.
- `.gitignore` — excludes `assessments/`, `evidence/` and `reports/` so evidence
  cannot be committed by accident.

**Security posture:** unchanged for v1.0 requirements. The toolkit adds
deny-by-default testing controls; it does not relax any existing rule. No
certification, compliance claim or external approval is asserted.

**Explicitly not done in this release**

- No application was tested. No live environment was contacted. No scan was run
  against MaaCash, BIK Prestige, AgroBridge, Styled by D.Y.D or any other
  application. All validation used synthetic fixtures and loopback-only scope
  records.
- No push, merge, deployment or visibility change. Work is on
  `feature/security-assurance-toolkit`.

**Verification performed (2026-12-02)**

- `python toolkit/validate.py` — 169 checks pass.
- `python -m unittest discover -s toolkit/tests` — 39 tests pass.
- CLI end-to-end with synthetic fixtures: scope create/validate, preflight allow
  and refuse, dry-run for each wrapper, normalise all five tool formats, gate,
  and report generation in three formats with a secret-leak check.
- **Real-tool validation (Semgrep 1.187.0, installed in a temporary venv):**
  the two custom rules in `rules/semgrep/` were run against a synthetic
  TypeScript fixture. Both real defects were flagged
  (`bloomcore.authz.tenant-from-request-body`,
  `bloomcore.tenant-scope.query-without-tenant`) and the tenant-scoped safe query
  was correctly not flagged: 4 rules, 1 file, 2 findings, 0 errors. The wrapper
  `scan-source` was then run end-to-end against the same fixture and produced the
  same 2 results.

**Bugs found and fixed during validation**

- `scan-web`, `scan-api` and `strix` required an `--out` argument they never used.
- `scan-api` accepted a remote API definition URL without scope-checking its host,
  so ZAP could have fetched an out-of-scope target. The definition host is now
  passed through preflight.
- `scan-source --gate` checked for Semgrep exit code 1 but never passed
  `--error`, so the gate could never fire. Both the flag and a regression test
  were added.
- The HTML report renderer double-escaped text because it parsed the already
  escaped Markdown; it now renders from the report structure.
- The committed scope fixture had a near-future expiry and `TODO` placeholders,
  which would have broken validation later; it is now long-lived, complete, and
  covered by a test.
- `.gitignore` excluded `evidence/` so broadly that the conventions README could
  not be committed; re-included while keeping all evidence artefacts ignored
  (verified in both directions with `git check-ignore`).

**Tracked items, not standard changes**

- OWASP ASVS bleeding-edge material and NIST SP 800-218r1 (SSDF v1.2) remain
  drafts; recorded as experimental only in the references register.
- Tool versions re-verified 2026-12-02 and remain product-selected, not
  mandatory.
- Optional and evaluated tools are classified in `tools/EVALUATED_TOOLS_REGISTER.md`.

## v1.0 — 2026-11-25 — initial baseline

**Type:** Initial reviewed publication of the supplied BloomCore Security &
Quality Standard Pack.

**Files published**

- `standard/BLOOMCORE_SECURE_ENGINEERING_AND_QUALITY_STANDARD.md` — copied
  verbatim from the supplied pack (`BC-SEC-STD-001`, v1.0).
- `opencode/AGENTS.md` — concise global instructions with canonical private
  repository URL and pinned v1.0.
- `opencode/OPENCODE_ADOPTION_GUIDE.md` — copied verbatim from the supplied pack.
- `opencode/skills/bloomcore-secure-engineering/SKILL.md` — copied verbatim from
  the supplied pack; skill ID confirmed as `bloomcore-secure-engineering`.
- `templates/AGENTS.md` — supplied template with one addition: canonical private
  repository URL and pinned v1.0. All original security requirements retained.
- `templates/SECURITY_PROFILE.md`, `THREAT_MODEL.md`, `TEST_STRATEGY.md`,
  `REAL_WORLD_SCENARIO_CATALOGUE.md`, `PERFORMANCE_AND_CAPACITY_PLAN.md`,
  `TEST_DATA_AND_ENVIRONMENT_POLICY.md` — new starter templates.
- `references/REFERENCES_AND_VERSION_REGISTER.md` — verified primary-source
  register with dates, versions and status.
- `README.md` — governance scope, installation, adoption, change process and
  enforcement limits.

**Security posture:** unchanged. No requirement was removed, weakened or
reworded to lower the baseline. No certification, compliance claim or external
approval is asserted.

**Tracked items, not standard changes**

- OWASP ASVS bleeding-edge material and NIST SP 800-218r1 (SSDF v1.2) are drafts;
  recorded as experimental only in the references register.
- Tool versions were verified as current on 2026-11-25 and remain
  product-selected, not mandatory.

**Original pack:** retained unchanged at its supplied location. Proposed future
corrections must cite the original wording and be reviewed before release.
