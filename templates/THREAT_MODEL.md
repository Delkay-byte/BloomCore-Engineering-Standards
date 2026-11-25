# Threat model — [PRODUCT]

**Status:** TEMPLATE. **Method:** STRIDE or equivalent. **Standard:** BloomCore v1.0.

## Scope and diagrams

- System context: [Mermaid diagram]
- Container/component: [Mermaid diagram]
- Key data flow: [Mermaid diagram with trust boundaries]
- Version/date and reviewer: [ ]

## Assets and trust boundaries

| Asset | Sensitivity | Located | Crossing |
|---|---|---|---|
| [ ] | [ ] | [ ] | [ ] |

## Threat register

| ID | STRIDE/business abuse | Affected component | Preconditions | Evidence class | Mitigation | Residual risk | Owner |
|---|---|---|---|---|---|---|---|
| T-01 | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

## Required threat questions

- Changed ID, tenant ID, branch ID, role claim or amount? [finding]
- Replayed, duplicated, delayed or concurrent request? [finding]
- Forged, repeated or out-of-order webhook? [finding]
- Connectivity lost before, during or after a write? [finding]
- What can anonymous, low-privilege, third party or crawler observe? [finding]
- Malicious file, URL, export, search or imported dataset? [finding]
- Dependency, CI credential or deployment identity compromise? [finding]
- Database, email/SMS, payment, cache or region unavailable? [finding]

## Residual risks and acceptance

Each residual risk needs an owner, compensating control, expiry and reassessment trigger. Do not record a scanner pass as mitigation.
