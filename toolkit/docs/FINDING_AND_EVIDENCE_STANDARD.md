# BloomCore Finding and Evidence Standard

**Status:** Normative. Every tool, agent and report uses this format.

The point of one format is that a Semgrep match, a ZAP alert, a Nuclei template
hit and a manual finding from an authenticated test session all look the same to
the reader, the reporter and the person who has to fix them.

---

## 1. Status taxonomy (the most important field)

| Status | Means | Who sets it |
|---|---|---|
| `confirmed` | Reproduced; root cause understood; exploit path closed or demonstrated | Human verifier |
| `likely` | Credible, evidence-backed, not yet reproduced | Tool normaliser; human |
| `informational` | Observation with no direct vulnerability | Human |
| `false_positive` | Investigated and disproved, with the reason recorded | Human only |
| `accepted_risk` | Owner decision with compensating control and expiry | Owner, recorded |
| `not_tested` | In scope, not executed | Human |
| `unable_to_verify` | Attempted, blocked (no access, environment issue) | Human |

A scanner's output is **never** `confirmed`. Normalisers set `likely`. Promotion
requires reproduction. A finding is never promoted by editing its status field
alone; the reproduction and retest fields must be populated.

## 2. Required fields

Every finding carries:

```json
{
  "schema": "bloomcore-finding/v1",
  "id": "BC-SAT-2026-001-F012",
  "title": "Short, specific, no jargon-only",
  "application": "Example App",
  "component": "reports-api",
  "endpoint": "GET /api/reports/{id}",
  "file": "src/api/reports.ts",
  "line": 42,
  "category": "tenant_isolation",
  "severity": "high",
  "status": "likely",
  "confidence": "medium",
  "exploitability": "Low effort; any authenticated customer role",
  "business_impact": "One business could read another business's reports",
  "description": "What the defect is, in plain language",
  "preconditions": ["Authenticated as any customer", "Know or guess another report id"],
  "reproduction": ["Sign in as customer A", "Request report id belonging to business B", "Response contains B's data"],
  "evidence": [{"type": "http_exchange", "path": "evidence/F012-request.txt", "redacted": true}],
  "tool": "manual",
  "tool_version": null,
  "discovered": "2026-12-02",
  "standard_refs": ["ASVS-5.0 V8.2.1", "WSTG-ATHZ-04", "OWASP-API1"],
  "cwe": ["CWE-639"],
  "cve": [],
  "cvss": null,
  "root_cause": "Ownership check uses client-supplied businessId instead of the authenticated tenant",
  "remediation": "Derive tenant scope from the session; check report.owner_tenant == session.tenant",
  "regression_test": "tests/api/reports.tenant.spec.ts::cross-tenant read denied",
  "retest_result": null,
  "owner": null,
  "accepted_risk_expiry": null,
  "source": {},
  "fingerprint": "a1b2c3d4e5f60718"
}
```

## 3. Severity and impact

Severity is a product-context judgement, guided by technical scoring.

| Severity | Guidance for BloomCore |
|---|---|
| Critical | Unauthenticated or trivially-authenticated path to cross-tenant data, financial manipulation, or full compromise |
| High | Requires normal user access but reaches sensitive data or a financial operation outside the user's scope |
| Medium | Requires specific conditions, or exposes limited information / a defence-in-depth control |
| Low | Hard to exploit, minimal impact, or a missing hardening measure |
| Info | Observation; no action required, but recorded |

CVSS may be recorded in `cvss`. It never replaces `business_impact`. A CVSS 9.8
in an unreachable build tool is not a production critical; a CVSS 5.3 that lets
one business read another's invoices is.

## 4. Evidence rules

Evidence must be sufficient for someone else to verify the finding without
redoing the whole test, and safe to store.

Acceptable evidence:

- Redacted HTTP request/response pairs (status, headers of interest, a body
  excerpt that proves the claim).
- Screenshots with personal data masked.
- Log excerpts showing the relevant event, with identifiers redacted.
- Tool output files referenced by path.
- Database query results showing an unexpected row count, not row contents.

Unacceptable evidence:

- Live credentials, tokens, cookies, or keys — even in an "obviously fake" form
  if it matched a real rule.
- Unmasked customer data.
- Full production database dumps.
- Screenshots containing another customer's details.

Redaction is verifiable: `toolkit/validate.py` scans finding and evidence text
for common secret patterns and refuses to pass if one is present.

## 5. Retest discipline

A finding moves to resolved only when:

1. A retest has been executed against a build containing the fix.
2. The `retest_result` field records what was attempted and what happened.
3. A regression test exists that would fail before the fix and pass after.
4. The regression test is linked in `regression_test`.

"Code changed" is not a resolution. "Developer says it's fixed" is not a
resolution.

## 6. Fingerprints and deduplication

`fingerprint` is derived from application, component, location and title so the
same issue reported by two tools, or found twice, collapses to one finding. When
two findings collapse, the higher severity and the stronger status win. The
collapsed duplicates are not deleted silently: normalisation reports the count.

## 7. Handoff between agents

Agents exchange findings using this JSON, not prose. A specialist agent
(`auth-security-tester`, `tenant-isolation-tester`, `financial-integrity-tester`)
writes findings to a file; the coordinating `penetration-tester` reads them and
merges. This is why the format is a schema and not a table in a chat log.

Minimum handoff contract:

```bash
# Specialist writes
python -m bloomcore_sec gate --findings assessments/BC-SAT-2026-001/findings/auth.json --threshold medium
# Coordinator merges by concatenating findings arrays, then dedupes via normalise
```

## 8. Never fabricate

Do not invent:

- findings to look thorough;
- coverage percentages;
- CVSS scores;
- "all tests passed" summaries;
- a remediation status.

If a test was not run, it is `not_tested`. If it could not be completed, it is
`unable_to_verify`. Both are legitimate, honest outcomes.
