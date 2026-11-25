# Test data and environment policy — [PRODUCT]

**Status:** TEMPLATE. **Standard:** BloomCore v1.0.

## Environments

| Environment | Purpose | Data | Credentials | Access |
|---|---|---|---|---|
| local | development | synthetic | local only | [ ] |
| test/CI | automated suites | synthetic fixtures | scoped test | [ ] |
| staging | E2E/DAST/UAT | anonymised/synthetic | staging-only | [ ] |
| production | live service | real | managed secrets | restricted |

Never seed production data into test environments without an approved data-handling process.

## Data rules

- Synthetic identities per tenant/role: [naming convention]
- Provider sandboxes or mocks for payment, SMS, email, AI: [verified]
- Cleanup and retention of test artefacts: [ ]
- No live secrets, customer records, signing keys or recovery codes in fixtures or reports.
- Isolate tests so parallel runs cannot corrupt shared data.

## Prohibited without written owner scope

- Destructive scans, fuzzing or exploitation against production.
- Volumetric DDoS, stress, load or soak tests against production.
- Mass exports, destructive migrations or unapproved credential rotation.
