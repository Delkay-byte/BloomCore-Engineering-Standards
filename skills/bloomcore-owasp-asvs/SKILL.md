---
name: bloomcore-owasp-asvs
description: Apply OWASP ASVS 5.0 as a verification framework — chapter map, BloomCore target levels, requirement-to-test mapping and honest verification status.
---

# OWASP ASVS 5.0

ASVS is a verification requirements catalogue. It tells you what to verify, not
how. This skill supplies the BloomCore mapping from requirement areas to
practical tests, and the discipline for reporting status.

Reference: official ASVS 5.0.0 at https://asvs.owasp.org/. This repository
contains original summaries and mappings only — never reproduce the standard text.

## Chapters in ASVS 5.0

ASVS 5.0 reorganised the chapters. The structure:

| Ch | Title |
|---|---|
| V1 | Encoding and Sanitization |
| V2 | Validation and Business Logic |
| V3 | Web Frontend Security |
| V4 | API and Web Service |
| V5 | File Handling |
| V6 | Authentication |
| V7 | Session Management |
| V8 | Authorization |
| V9 | Self-contained Tokens |
| V10 | OAuth and OIDC |
| V11 | Cryptography |
| V12 | Secure Communication |
| V13 | Configuration |
| V14 | Data Protection |
| V15 | Secure Coding and Architecture |
| V16 | Security Logging and Error Handling |
| V17 | WebRTC |

## Target levels for BloomCore

- **L1** — low-risk public sites, with documented rationale.
- **L2** — default for SaaS handling personal, business, financial or
  operational data.
- **L3** — unusually high-impact systems, only with owner agreement.

Record the target in the project profile and the security profile.

## Mapping to BloomCore test modules

Full mapping table: `standards/ASVS_5_MAPPING.md`. The short version:

| ASVS area | Primary test module | Tool or method |
|---|---|---|
| V1, V2 | Input validation, injection | Semgrep + manual + active scan (lab) |
| V3 | Browser controls, cookies, headers | ZAP passive + header review |
| V4 | API structure, GraphQL, WebSocket | Manual API testing |
| V5 | Upload, storage, download | Manual + file-handling procedure |
| V6 | Authentication | `bloomcore-authentication-testing` |
| V7 | Session management | `bloomcore-authentication-testing` |
| V8 | Authorization | `bloomcore-api-security-testing`, `tenant-isolation-testing` |
| V9, V10 | Tokens, OAuth/OIDC | Manual token and flow testing |
| V11 | Cryptography | Code review + configuration review |
| V12 | TLS/transport | Config scan + live header check |
| V13 | Configuration, secrets | Trivy + manual |
| V14 | Data protection | `bloomcore-data-protection-testing` |
| V15 | Architecture, dependencies, concurrency | Trivy + `bloomcore-financial-integrity-testing` |
| V16 | Logging, error handling | Manual + log review |

## Verification status

Every requirement in the matrix gets exactly one status:

- `Pass` — tested, evidence exists, control works.
- `Fail` — tested, control missing or ineffective; links to a finding.
- `Not applicable` — the control does not apply to this architecture, with a reason.
- `Not tested` — in scope but not executed.
- `Unable to verify` — attempted, blocked.

There is no "partial pass". If a requirement is partly met, it is `Fail` with a
finding describing what remains.

## The honesty rule

A completed checklist is not compliance. Specifically:

- Do not write "ASVS L2 compliant" because most boxes are ticked.
- Do not tick `Pass` for a control that exists in code but is not enforced on the
  path you tested.
- Blank cells are `Not tested`, not `Pass`.
- If you did not test a chapter because the architecture does not have it (e.g.
  no WebRTC), say so and mark `Not applicable` with the reason.

## Using the matrix

```bash
# The matrix template lives here; copy it into the assessment folder.
cp templates/ASVS_VERIFICATION_MATRIX.md assessments/<ID>/asvs-matrix.md
```

Fill it during testing, not from memory afterwards. Requirements you cannot test
manually through the interface are tested through the API or in code review, and
the evidence should say which.

## Related

- `bloomcore-owasp-wstg` — the "how to test" companion.
- `standards/ASVS_5_MAPPING.md` — the full mapping.
- `bloomcore-security-reporting` — how the matrix appears in the report.
