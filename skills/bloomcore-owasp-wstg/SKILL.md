---
name: bloomcore-owasp-wstg
description: Apply OWASP WSTG v4.2 as the practical web testing procedure — category map, BloomCore test sequences, tool pairing and evidence expectations.
---

# OWASP Web Security Testing Guide

WSTG is the "how to test" companion to ASVS's "what to verify". This skill maps
WSTG categories to BloomCore procedures and tools, and keeps the distinction
between a performed test and a passed test.

Reference: https://wstg.owasp.org/ (stable v4.2). The "latest" branch is
cutting edge and is not the production baseline. This repository contains
original summaries, never copied WSTG text.

## Categories (v4.2)

| Code | Category | Tests |
|---|---|---|
| INFO | Information Gathering | 9 |
| CONF | Configuration and Deployment | 14 |
| IDNT | Identity Management | 5 |
| ATHN | Authentication | 13 |
| ATHZ | Authorization | 5 |
| SESS | Session Management | 11 |
| INPV | Input Validation | 27 |
| ERRH | Error Handling | 1 |
| CRYP | Weak Cryptography | 4 |
| BUSL | Business Logic | 11 |
| CLNT | Client-side | 20 |
| APIT | API Testing | 10 |
| WASM | WebAssembly | 6 |

The counts are the number of tests in the official checklist, included so a
coverage claim can be checked against the real corpus.

## BloomCore priority order

Not every WSTG test applies to every application. Prioritise by impact:

**Tier 1 — always, for any authenticated application**
- ATHZ: authorization at object and function level.
- ATHN: authentication lifecycle.
- SESS: session management.
- BUSL: business-logic abuse.
- IDNT: account provisioning.
- INPV: the subset covering injection, file upload, and SSRF.

**Tier 2 — when the architecture implies it**
- APIT: when an API exists.
- CONF: always, but breadth varies.
- CRYP: when TLS, hashing or encryption is implemented in-house.
- ERRH: error disclosure.
- CLNT: XSS, CSRF, DOM issues for browser apps.

**Tier 3 — conditional**
- INFO: recon, mainly for the passive/API phases.
- WASM: only if the application ships WebAssembly.

## Mapping to BloomCore modules

| WSTG | BloomCore module |
|---|---|
| INFO, CONF | `bloomcore-infrastructure-security`, `bloomcore-zap-testing` |
| IDNT, ATHN, SESS | `bloomcore-authentication-testing` |
| ATHZ | `bloomcore-api-security-testing`, `bloomcore-tenant-isolation-testing` |
| INPV | `bloomcore-semgrep-review` + manual + lab active testing |
| ERRH | Manual, `bloomcore-data-protection-testing` |
| CRYP | Code review, TLS config check |
| BUSL | `bloomcore-financial-integrity-testing` |
| CLNT | `bloomcore-zap-testing`, manual |
| APIT | `bloomcore-api-security-testing` |

## Test record format

Each WSTG test you perform gets a row:

| Field | Content |
|---|---|
| Test ID | e.g. `WSTG-ATHZ-04` |
| Objective | What the test establishes |
| Method | What you actually did (tool, request, sequence) |
| Environment | local / staging / production |
| Evidence | Path to the artefact |
| Status | Pass / Fail / Not applicable / Not tested / Unable to verify |
| Finding | Link to the finding ID if Fail |

A row without a method and an environment is not a test.

## What WSTG does not cover

- Multi-tenancy. WSTG has BOLA/IDOR tests but no tenant-isolation model. Use
  `bloomcore-tenant-isolation-testing`.
- Financial record integrity. Use `bloomcore-financial-integrity-testing`.
- Infrastructure recovery. Use `bloomcore-infrastructure-security`.
- Supply chain. Use `bloomcore-trivy-scanning` and the evaluated-tools register.

Referencing WSTG for these areas overstates what the guide says.

## Related

- `bloomcore-owasp-asvs` — the requirements side.
- `standards/WSTG_MAPPING.md` — the full matrix.
- `templates/security-assessment/07_WSTG_TESTING_MATRIX.md` — the record template.
