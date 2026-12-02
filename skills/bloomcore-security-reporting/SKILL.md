---
name: bloomcore-security-reporting
description: Produce defensible security reports and risk registers — coverage honesty, evidence linkage, executive summary, residual risk and the claims that must never be made.
---

# Security reporting

A report is the durable artefact. Its job is to let someone who was not present
understand what was tested, what was found, and what remains unknown — without
overstating any of it.

Full guidance: `toolkit/docs/WORKFLOW_GUIDE.md` and
`templates/security-assessment/18_FINAL_ASSESSMENT_REPORT.md`.

## Structure

1. **Scope and authorisation** — record reference, environment, dates, operator.
2. **What was tested** — modules, tools and versions, coverage.
3. **What was not tested** — explicit, with reasons.
4. **Findings** — by severity, each with evidence and reproduction.
5. **Verification status** — ASVS and WSTG matrices, with honest statuses.
6. **Remediation plan** — owner and due date per finding.
7. **Residual risk** — what remains after planned fixes, and who accepts it.
8. **Executive summary** — plain language, no tool names, business impact.
9. **Limitations and disclaimer.**

## Coverage honesty

- Report the counts you actually have. Never calculate a coverage percentage from
  a guess.
- If the toolkit's report says "Coverage was not measured", that is correct. Fill
  in real counts only from the test records.
- A module that ran is not a module that passed. Report both: "ran, N findings".

## Claims that must never appear

- "The application is secure."
- "No vulnerabilities exist."
- "Compliant with ASVS L2" / "WSTG complete" / "OWASP certified".
- "Independently penetration tested" — this work is internal and AI-assisted.
- "All issues fixed" without retest evidence.
- A fabricated CVSS score or coverage figure.

## Executive summary discipline

Written for a business owner, not an engineer:

- Three to five sentences on what was done and the overall picture.
- The most serious issues, in business terms (what data, whose, what decision).
- The decisions the owner must make: accept, fix, or delay.
- No tool names, no CVE lists, no jargon.

## Evidence linkage

Every finding in the report links to its evidence artefact. Evidence is stored
separately and referenced by path — never pasted in full, and never containing
secrets or unmasked personal data.

## Risk register

Open findings that are not being fixed now belong in the risk register with:

- finding id, severity, status,
- owner, decision (fix / accept / defer),
- compensating control,
- expiry of any acceptance,
- reassessment trigger.

An accepted risk without an owner and an expiry is not accepted; it is ignored.

## Using the generator

```bash
python -m bloomcore_sec report --findings assessments/<ID>/findings/merged.json \
  --application "<App>" --assessment-id <ID> --record assessments/<ID>/scope.json \
  --environment local --tools assessments/<ID>/tools.json \
  --not-tested assessments/<ID>/not-tested.txt \
  --out assessments/<ID>/report
```

The generator adds a mandatory disclaimer and a limitations section. Do not edit
them out.

## Related

- `templates/` — the 20 report templates.
- `bloomcore-security-remediation` — how resolution is described.
- `toolkit/docs/FINDING_AND_EVIDENCE_STANDARD.md` — finding fields.
