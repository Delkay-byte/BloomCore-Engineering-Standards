# 06 — OWASP ASVS 5.0 verification matrix

**Application:** [ ] · **Target level:** [L1/L2/L3] · **Commit:** [ ]
**Status:** TEMPLATE. Full mapping: `standards/ASVS_5_MAPPING.md`.
Read the official ASVS 5.0.0 for exact requirement text: https://asvs.owasp.org/

## Rules

- Status is one of `Pass`, `Fail`, `Not applicable`, `Not tested`,
  `Unable to verify`. There is no partial pass.
- `Pass` requires an evidence artefact.
- `Fail` requires a finding ID.
- `Not applicable` requires a reason.
- Do not fill from memory. Fill during testing.
- This matrix does not constitute compliance.

## Summary

| Chapter | Applicable | Pass | Fail | N/A | Not tested | Unable |
|---|---|---|---|---|---|---|
| V1 Encoding and Sanitization | | | | | | |
| V2 Validation and Business Logic | | | | | | |
| V3 Web Frontend Security | | | | | | |
| V4 API and Web Service | | | | | | |
| V5 File Handling | | | | | | |
| V6 Authentication | | | | | | |
| V7 Session Management | | | | | | |
| V8 Authorization | | | | | | |
| V9 Self-contained Tokens | | | | | | |
| V10 OAuth and OIDC | | | | | | |
| V11 Cryptography | | | | | | |
| V12 Secure Communication | | | | | | |
| V13 Configuration | | | | | | |
| V14 Data Protection | | | | | | |
| V15 Secure Coding and Architecture | | | | | | |
| V16 Security Logging and Error Handling | | | | | | |
| V17 WebRTC | | | | | | |

## Detail

### V1 — Encoding and Sanitization

| Requirement | Objective | Method | Status | Finding | Evidence |
|---|---|---|---|---|---|
| V1.2 | Injection prevention | | | | |
| V1.3 | Sanitization | | | | |
| V1.5 | Safe deserialization | | | | |

### V6 — Authentication

| Requirement | Objective | Method | Status | Finding | Evidence |
|---|---|---|---|---|---|
| V6.2 | Password security | | | | |
| V6.3 | General authentication security | | | | |
| V6.4 | Factor lifecycle and recovery | | | | |
| V6.5 | MFA requirements | | | | |

### V7 — Session Management

| Requirement | Objective | Method | Status | Finding | Evidence |
|---|---|---|---|---|---|
| V7.2 | Fundamental session security | | | | |
| V7.3 | Timeout | | | | |
| V7.4 | Termination | | | | |
| V7.5 | Defences against session abuse | | | | |

### V8 — Authorization

| Requirement | Objective | Method | Status | Finding | Evidence |
|---|---|---|---|---|---|
| V8.1 | Authorization documentation | | | | |
| V8.2 | General authorization design | | | | |
| V8.3 | Operation-level authorization | | | | |
| V8.4 | Other authorization considerations | | | | |

[Continue for every applicable chapter. Do not delete chapters; mark
`Not applicable` with a reason.]

## Verified / not verified statement

Write two sentences: which chapters were verified, and which were not. Do not
write a compliance claim.
