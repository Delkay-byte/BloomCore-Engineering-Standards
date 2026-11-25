# References and version register

Verified: **2026-11-25** by the standards bootstrap task. Verification used
primary/official project pages, NIST CSRC and package/release registries.
Recheck at least every six months and before changing a normative baseline.

A reference marked **draft** is for tracked experimentation only. It never
replaces a final/stable requirement without a reviewed standard release.

## Normative frameworks

| Reference | Verified version | Status | URL | BloomCore use |
|---|---|---|---|---|
| OWASP ASVS | **5.0.0** (published 30 May 2025) | Stable | https://asvs.owasp.org/ | Main application verification checklist. Default target L2 for SaaS with personal/business/financial data; L1 only with documented rationale; L3 for unusually high impact. |
| OWASP ASVS "Bleeding Edge" | master branch, release tag dated 2026-10-26 | Draft / non-stable | https://github.com/OWASP/ASVS/tree/master/5.0 | Tracked for experimentation only. Not a normative gate. |
| OWASP Top 10 | **2025** | Final released edition | https://owasp.org/Top10/2025/ | Awareness taxonomy, not a complete verification plan. |
| OWASP API Security Top 10 | **2023** | Current released edition | https://api-security.owasp.org/editions/2023/en/0x11-t10/ | API-specific coverage: object/function-level authorisation, auth, resource consumption, business flows. |
| OWASP WSTG | **v4.2** | Stable | https://wstg.owasp.org/v4.2/ | Repeatable manual/automated web test guidance. The "Latest" branch is cutting edge, not the production baseline. |
| NIST SSDF | **SP 800-218 v1.1** | Final (3 Feb 2022) | https://csrc.nist.gov/pubs/sp/800/218/final | Secure SDLC, release integrity, vulnerability response. |
| NIST SSDF revision | SP 800-218r1 / SSDF v1.2 | Initial public draft, Dec 2025 | https://csrc.nist.gov/pubs/sp/800/218/r1/ipd | Tracked draft only. Do not replace final v1.1 as a gate. |
| NIST SP 800-218A | Final, 26 Jul 2024 | Final community profile | https://csrc.nist.gov/pubs/sp/800/218/a/final | Informational for generative/dual-use AI components; not a blanket requirement. |
| NIST CSF | **2.0** | Final | https://www.nist.gov/cyberframework | Organisational govern/identify/protect/detect/respond/recover framing. |
| IETF RFC 9309 | RFC 9309 | Final | https://www.rfc-editor.org/rfc/rfc9309.html | Robots.txt is a crawler preference protocol, not access control. |
| Ghana DPC compliance guidance | Current published pages | Informational | https://dpc.gov.gh/compliance/ · https://dpc.gov.gh/self-assessment-compliance-tool/ | Privacy awareness only. Legal interpretation belongs to qualified Ghana counsel. |

## Tool register (verify compatibility per product)

Versions below are the current public registry/release versions observed on
2026-11-25. They are **not** mandatory upgrades. Each product pins versions that
match its stack and CI; record version, reason and last review in its test
strategy.

| Tool/category | Observed current version | Official source | Note |
|---|---|---|---|
| Playwright (`@playwright/test`) | 1.65.1 | https://playwright.dev/docs/intro | Preferred for web browser journeys where compatible. |
| Vitest (`vitest`) | 5.1.2 | https://vitest.dev/ | Suitable for TypeScript/Vite stacks. |
| Jest / Pytest | stack-dependent | https://jestjs.io/ · https://docs.pytest.org/ | Use where already established; do not replace without evidence. |
| axe-core / `@axe-core/playwright` | 4.14.1 | https://github.com/dequelabs/axe-core | Automated accessibility checks plus manual keyboard/screen-reader review. |
| k6 | v2.4.0 | https://grafana.com/docs/k6/latest/ | Load/spike/stress/soak in controlled environments with documented workload. |
| OWASP ZAP | v2.17.0 | https://www.zaproxy.org/docs/automate/automation-framework/ | DAST baseline against safe staging only. |

## Version policy

1. Use final/stable editions for mandatory gates.
2. Record drafts and bleeding-edge releases as tracked items with rationale.
3. A product may exceed the baseline, not silently lower it.
4. Exceptions require requirement, reason, system, risk, compensating control,
   approving owner, expiry and reassessment trigger.
