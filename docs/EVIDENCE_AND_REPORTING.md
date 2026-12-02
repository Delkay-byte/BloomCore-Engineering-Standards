# Evidence and reporting guide

## The principle

Evidence exists to let someone else verify a finding without repeating the whole
assessment, and to do so without putting anyone's data at risk.

Those two goals conflict. Resolve the conflict by redacting structure-preserving
detail: keep the proof, remove the value.

## Evidence that is acceptable

| Type | Example | Why |
|---|---|---|
| Redacted HTTP exchange | Method, path, headers of interest, status, body excerpt | Proves the claim |
| Screenshot with data masked | Masked names, visible layout | Shows the UI consequence |
| Log excerpt | Event type, actor reference, timestamp | Proves audit behaviour |
| Tool output file | Referenced by path | Reproducible |
| Query result summary | Row count, not rows | Proves scope without exposure |
| Configuration reference | File and line, value redacted if secret | Proves the gap |

## Evidence that is not acceptable

- Live tokens, cookies, passwords, API keys, private keys — in any form.
- Unmasked personal data of real customers.
- Full database dumps.
- A screenshot showing another organisation's records.
- Anything that would let the reader access the system.

## Where evidence lives

```
assessments/<ID>/evidence/      # excluded from git
```

Never in this repository, and never in a public system. See `evidence/README.md`.

## Linking evidence to findings

Use the finding's `evidence` array:

```json
"evidence": [
  {"type": "http_exchange", "path": "evidence/F012-request.txt", "redacted": true},
  {"type": "screenshot", "path": "evidence/F012-response.png", "redacted": true}
]
```

The report links to the path; it does not inline the content. This keeps the
report shareable.

## Report structure and audience

| Audience | Document | Contains |
|---|---|---|
| Product owner | Executive summary (17) | Business impact, decisions needed |
| Engineers | Findings register (05) + remediation plan (14) | Reproductions, fixes |
| Security reviewers | Full report (18) + matrices (06, 07) | Coverage, verification status |
| Release approver | Final report section 9 | Residual risk, gate status |

## Coverage honesty

Never compute a coverage percentage you did not measure. The generator's
"Coverage was not measured" is the correct default.

If you do report coverage, define the denominator:

- "ASVS V8 sections verified: 3 of 4" — definable.
- "90% of the application tested" — not definable; do not write it.

## The claim boundary

Every report includes, verbatim:

> This report records an AI-assisted internal security assessment performed by
> BloomCore. It is not an independent professional penetration test, not a
> certification, and not evidence of compliance with any external standard.

Do not edit this out. Do not describe the work differently in a covering email or
a management presentation.

## What "no findings" means

It means the tests you ran found nothing. State:

- which tests ran,
- which did not,
- which environment,
- the tool versions,
- and that absence of a finding is not absence of a vulnerability.

## Retaining and destroying

- Retain the minimum that supports the findings and the decisions made.
- Delete test accounts, test data and superseded evidence.
- Record deletions in the tool execution log.
- Follow the product's retention policy for findings and reports.
