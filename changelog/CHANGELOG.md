# Changelog — BloomCore Engineering Standards

All notable changes to the shared standard are recorded here with date,
version, author/reviewer and rationale. Do not silently alter requirements.

## v1.2.1 — 2026-12-13 — gitleaks checksum pinned by default

**Type:** Correction to the v1.2.0 template. No requirement changed.

The CI template made the checksum optional (`vars.GITLEAKS_SHA256`), so a
project that never set the variable got version pinning only. It now fixes the
SHA-256 in the workflow together with the version and fails closed on mismatch.
The pinned gitleaks `8.30.1` linux_x64 archive digest is
`551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`.
Tier 1 §1 and the template comments describe the same upgrade rule: review the
newly printed digest, then change version and checksum in one commit.

## v1.2.0 — 2026-12-12 — tiered security & observability standard

**Type:** Additive standard + templates. **No v1.0 requirement lowered or
removed**; §12 gains a subsection that points at the new document.

**Requirement.** Every BloomCore product must use the security and observability
stack that matches its runtime, so static storefronts are not over-engineered
with a backend monitoring stack and full-stack platforms are not under-served.

- New `standards/SECURITY_AND_OBSERVABILITY_TIERS.md` (`BC-SEC-STD-OBS-001`)
  routes a project to a tier and lists every template and its evidence.
- **Tier 1** (`standards/TIER_1_STATIC_AND_FRONTEND_STOREFRONTS.md`): static
  storefronts on GitHub/Cloudflare Pages. Checksum-pinned **gitleaks binary**;
  **optional** browser **Sentry** (`VITE_SENTRY_DSN`/`NEXT_PUBLIC_SENTRY_DSN`,
  `sendDefaultPii: false`, `https://*.ingest.sentry.io` in CSP `connect-src`);
  **gentle k6** (5–10 VUs, 15 s, p(95) < 500 ms, < 1 % errors);
  **Prometheus/Grafana exporters explicitly ruled out** — no runtime to export
  `/metrics`.
- **Tier 2** (`standards/TIER_2_FULL_STACK_APIS_AND_MULTI_TENANT.md`): apps,
  APIs, multi-tenant platforms (TillProof, MaaCash, Kiwturn, SchemeKnit).
  gitleaks **+ Semgrep + dependency audit** in CI; Sentry frontend **and**
  backend with PII scrubbing and release tags; k6 thresholds and rate limits
  recorded with `-o experimental-prometheus-rw`; Prometheus + Grafana with
  `/metrics` restricted to the private network or authentication — **never
  public and unauthenticated**.
- Templates added: `.github/workflows/security.template.yml`,
  `configs/k6/smoke.js`, `configs/sentry/{browser,server}.template.ts`,
  `monitoring/prometheus.yml`, `monitoring/DASHBOARD_AND_ALERT_CHECKLIST.md`.
- `references/` registers the observability tooling versions (gitleaks 8.30.1,
  Sentry JS 11.27.0, k6 2.4.0, Prometheus 3.17.0, Grafana 13.4.0).

**Rationale recorded here because it is load-bearing:** the js action
`gitleaks/gitleaks-action` requires a paid organisation licence and validates it
through the GitHub API (which also rate-limits on shared runners), so BloomCore
standardizes on the **checksum-pinned official gitleaks binary**. A shop
storefront must not inherit an account dependency to scan its own history.

**First adoption.** `stellas-worldoftreats` (static storefront, Tier 1) adopted
v1.2.0 at the same time; its `tests/load/smoke.js` is the reference copy of the
template, and its `security.yml` is the reference form of the secret-scan job.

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
