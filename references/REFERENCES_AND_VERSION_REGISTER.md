# References and version register

Verified: **2026-12-02** by the security toolkit upgrade
(`BC-TOOLKIT-001` v1.1.0). The 2026-11-25 verification by the v1.0 bootstrap is
retained below where it is still the source of a value.

Recheck at least every six months and before changing a normative baseline.

A reference marked **draft** is for tracked experimentation only. It never
replaces a final/stable requirement without a reviewed standard release.

## Normative frameworks

| Reference | Verified version | Status | URL | BloomCore use |
|---|---|---|---|---|
| OWASP ASVS | **5.0.0** (published 30 May 2025) | Stable | https://asvs.owasp.org/ | Main application verification checklist. Default target L2 for SaaS with personal/business/financial data; L1 only with documented rationale; L3 for unusually high impact. |
| ASVS 5.0 chapters | V1–V17 (see mapping) | Verified structure | https://github.com/OWASP/ASVS/tree/v5.0.0/5.0/en | Chapter titles confirmed against the v5.0.0 tag when building `standards/ASVS_5_MAPPING.md`. |
| OWASP ASVS "Bleeding Edge" | master branch, release tag dated 2026-10-26 | Draft / non-stable | https://github.com/OWASP/ASVS/tree/master/5.0 | Tracked for experimentation only. Not a normative gate. |
| OWASP Top 10 | **2025** | Final released edition | https://owasp.org/Top10/2025/ | Awareness taxonomy, not a complete verification plan. |
| OWASP API Security Top 10 | **2023** | Current released edition | https://api-security.owasp.org/editions/2023/en/0x11-t10/ | API-specific coverage: object/function-level authorisation, auth, resource consumption, business flows. |
| OWASP WSTG | **v4.2** | Stable | https://wstg.owasp.org/v4.2/ | Repeatable manual/automated web test guidance. 136 tests across 13 categories; counts verified against the v4.2 checklist. The "Latest" branch is cutting edge, not the production baseline. |
| NIST SSDF | **SP 800-218 v1.1** | Final (3 Feb 2022) | https://csrc.nist.gov/pubs/sp/800/218/final | Secure SDLC, release integrity, vulnerability response. |
| NIST SSDF revision | SP 800-218r1 / SSDF v1.2 | Initial public draft, Dec 2025 | https://csrc.nist.gov/pubs/sp/800/218/r1/ipd | Tracked draft only. Do not replace final v1.1 as a gate. |
| NIST SP 800-218A | Final, 26 Jul 2024 | Final community profile | https://csrc.nist.gov/pubs/sp/800/218/a/final | Informational for generative/dual-use AI components; not a blanket requirement. |
| NIST CSF | **2.0** | Final | https://www.nist.gov/cyberframework | Organisational govern/identify/protect/detect/respond/recover framing. |
| IETF RFC 9309 | Final | https://www.rfc-editor.org/rfc/rfc9309.html | Robots.txt is a crawler preference protocol, not access control. |
| Ghana DPC compliance guidance | Current published pages | Informational | https://dpc.gov.gh/compliance/ · https://dpc.gov.gh/self-assessment-compliance-tool/ | Privacy awareness only. Legal interpretation belongs to qualified Ghana counsel. |

## Security tooling (registers separately from the QA/test tools)

Versions are the latest public release observed on 2026-12-02 from each project's
official release feed. They are **not** mandatory upgrades. Status and licence
verdicts: `tools/EVALUATED_TOOLS_REGISTER.md`.

| Tool | Verified version | Released | Official source | Use in toolkit |
|---|---|---|---|---|
| Strix | **1.8.0** | 2026-11-30 | https://github.com/usestrix/strix | AI-assisted pentest, adopted, scoped and attended |
| OWASP ZAP | **2.17.1** | 2026-11-29 | https://www.zaproxy.org/ | DAST baseline, full and API scans, adopted |
| Nuclei | **3.11.1** | 2026-08-08 | https://github.com/projectdiscovery/nuclei | Template scanning, adopted with exclusions |
| Semgrep | **1.187.0** | 2026-11-24 | https://github.com/semgrep/semgrep | SAST, adopted |
| Trivy | **0.77.0** | 2026-12-01 | https://github.com/aquasecurity/trivy | Deps, containers, IaC, secrets, SBOM, adopted |
| gitleaks | **8.30.1** | 2026-03-21 | https://github.com/gitleaks/gitleaks | Secret scanning, adopted |
| OSV-Scanner | 2.7.1 | 2026-11-09 | https://github.com/google/osv-scanner | Approved optional |
| Syft | 1.57.2 | 2026-11-16 | https://github.com/anchore/syft | Approved optional |
| Grype | 0.122.1 | 2026-11-18 | https://github.com/anchore/grype | Approved optional |
| Checkov | 3.4.14 | 2026-12-01 | https://github.com/bridgecrewio/checkov | Approved optional |
| TruffleHog | 3.100.1 | 2026-11-23 | https://github.com/trufflesecurity/trufflehog | Approved optional (AGPL) |
| OSSF Scorecard | 5.7.0 | 2026-11-19 | https://github.com/ossf/scorecard | Under evaluation |
| Cosign | 3.1.6 | 2026-11-25 | https://github.com/sigstore/cosign | Under evaluation |
| DefectDojo | 3.5.400 | 2026-11-30 | https://github.com/DefectDojo/django-DefectDojo | Under evaluation |
| OWASP dep-scan / blint | 4.1.1 | 2026-11-24 | https://github.com/owasp-dep-scan/blint | Under evaluation |

## Observability and resilience tooling (added by BC-SEC-STD-OBS-001)

Observed on **2026-12-12** from each project's official release feed. Products
pin what they run; these are not mandatory upgrades. Tier rules and templates:
`standards/SECURITY_AND_OBSERVABILITY_TIERS.md`.

| Tool | Verified version | Released | Official source | Tier | Use |
|---|---|---|---|---|---|
| gitleaks | **8.30.1** | 2026-03-21 | https://github.com/gitleaks/gitleaks | 1 & 2 | Secret scan, **pinned official binary** (no licence, unlike `gitleaks-action`) |
| Sentry JS SDK | **11.27.0** | 2026-12-11 | https://github.com/getsentry/sentry-javascript | 1 optional, 2 required | `@sentry/react`, `@sentry/nextjs`, `@sentry/node`; `sendDefaultPii: false` |
| k6 | **2.4.0** | 2026-11-12 | https://github.com/grafana/k6 | 1 & 2 | Gentle smoke (T1); thresholds + rate limits (T2) |
| k6 Prometheus remote write | **0.5.1** | 2025-01-21 | https://github.com/grafana/xk6-output-prometheus-remote | 2 | `-o experimental-prometheus-rw` |
| Prometheus | **3.17.0** | 2026-12-11 | https://github.com/prometheus/prometheus | 2 only | Scrape private/auth `/metrics` — never public unauthenticated |
| Grafana | **13.4.0** | 2026-12-08 | https://github.com/grafana/grafana | 2 only | Dashboards + alert routing |
| prom-client | **0.16.1** | 2026-08-27 | https://github.com/siimon/prom-client | 2 only | `/metrics` exporter for Node services |

**Licence note (load-bearing):** `gitleaks/gitleaks-action` requires a paid
organisation licence and validates it through the GitHub API. BloomCore
standardizes on the **official gitleaks binary**, pinned and checksum-verified,
which has no account dependency.

## OpenCode conventions

| Item | Verified | Source | Note |
|---|---|---|---|
| Agent definition | 2026-12-02 | https://opencode.ai/docs/agents/ | Markdown + YAML frontmatter at `~/.config/opencode/agents/<name>.md` or `.opencode/agents/<name>.md`; `description`, `mode` (`primary`/`subagent`/`all`), `permissions`. |
| Skill definition | 2026-12-02 | https://opencode.ai/docs/skills/ | `<skill-id>/SKILL.md`; frontmatter `name` (display only) and `description` (required for discovery); ID comes from the directory name. |
| Skill discovery | 2026-12-02 | https://opencode.ai/docs/skills/ | `~/.config/opencode/skills`, `.opencode/skills`, plus compatibility paths; nested folders allowed only for files named `SKILL.md`. |

## QA and delivery tooling (from the v1.0 baseline, 2026-11-25)

Each product pins versions that match its stack and CI; record version, reason
and last review in its test strategy.

| Tool/category | Observed current version | Official source | Note |
|---|---|---|---|
| Playwright (`@playwright/test`) | 1.65.1 | https://playwright.dev/docs/intro | Preferred for web browser journeys where compatible. |
| Vitest (`vitest`) | 5.1.2 | https://vitest.dev/ | Suitable for TypeScript/Vite stacks. |
| Jest / Pytest | stack-dependent | https://jestjs.io/ · https://docs.pytest.org/ | Use where already established; do not replace without evidence. |
| axe-core / `@axe-core/playwright` | 4.14.1 | https://github.com/dequelabs/axe-core | Automated accessibility checks plus manual keyboard/screen-reader review. |
| k6 | v2.4.0 | https://grafana.com/docs/k6/latest/ | Load/spike/stress/soak in controlled environments with documented workload. |

## Verification notes for this release

- ASVS 5.0 chapter and section headings were read from the `v5.0.0` tag, not from
  a secondary summary.
- WSTG test counts (9/14/5/13/5/11/27/1/4/11/20/10/6 = 136) were counted from the
  v4.2 checklist file.
- Tool CLI flags documented in the skills were checked against official docs or
  the project source on 2026-12-02: Semgrep CLI reference, Trivy CLI reference
  pages, ZAP Docker baseline/API scan pages, Nuclei running guide and `main.go`
  flag definitions (`json-export`, `jsonl-export`), gitleaks README, OSV-Scanner
  README, Strix README.
- Strix model selectors are examples from its README and will change. Treat them
  as illustrative, not supported combinations to rely on.

## Version policy

1. Use final/stable editions for mandatory gates.
2. Record drafts and bleeding-edge releases as tracked items with rationale.
3. A product may exceed the baseline, not silently lower it.
4. Exceptions require requirement, reason, system, risk, compensating control,
   approving owner, expiry and reassessment trigger.
