---
name: bloomcore-security-assessment
description: Plan and run a complete BloomCore security assessment — scope, authorisation, module selection, tool orchestration, evidence, findings and report. Load this first for any full assessment.
---

# BloomCore security assessment

The umbrella skill. It does not contain the detailed procedure for each tool:
those live in the dedicated skills and are loaded only when needed.

## Read before anything else

- `toolkit/docs/SAFETY_AND_AUTHORISATION.md` — mandatory.
- `toolkit/docs/FINDING_AND_EVIDENCE_STANDARD.md` — output format.
- `toolkit/docs/WORKFLOW_GUIDE.md` — the step sequence with commands.

## The five gates

An assessment is not ready to start until all five are true. If any is false,
the answer is to stop and ask, not to proceed.

1. **Authorisation** — a scope record exists, validates, and names a real
   authoriser.
2. **Environment** — the profile (`local`/`staging`/`production`) matches the
   target. A mismatch is a stop condition.
3. **Modules** — the required modules are selected from the project profile, and
   the deliberately skipped modules are recorded with reasons.
4. **Emergency stop** — the procedure and the person to notify are agreed.
5. **Evidence location** — a directory exists for logs and evidence, outside
   any public repository.

## Module selection

Do not run every tool. Select from the project profile
(`configs/profiles/PROJECT_PROFILE.template.yaml`):

| Profile signal | Module | Skill |
|---|---|---|
| any code | Source static (Semgrep) | `bloomcore-semgrep-review` |
| any dependencies/containers | Dependency/container/IaC (Trivy) | `bloomcore-trivy-scanning` |
| any git repository | Secret scanning | `bloomcore-trivy-scanning` |
| internet-facing web app | Passive DAST (ZAP) | `bloomcore-zap-testing` |
| REST/GraphQL API | API testing | `bloomcore-api-security-testing` |
| authentication present | Auth testing | `bloomcore-authentication-testing` |
| `tenancy.enabled: true` | Tenant isolation | `bloomcore-tenant-isolation-testing` |
| `data.financial_records: true` | Financial integrity | `bloomcore-financial-integrity-testing` |
| personal data | Data protection | `bloomcore-data-protection-testing` |
| any hosted app | Infrastructure | `bloomcore-infrastructure-security` |
| staging + approval | Nuclei targeted | `bloomcore-nuclei-testing` |
| explicit approval + LLM key | Strix | `bloomcore-strix-testing` |

## Order of execution

Least invasive first, because an early finding can change the whole plan:

```
source scans → dependency/secret/container/IaC → passive DAST → API passive
→ specialist manual testing → targeted templates → active scanning (approved)
```

If a critical authorisation gap is found in the specialist stage, pause the
remaining schedule and report it. Continuing to enumerate every other weakness
while a critical one is open does not serve the product owner.

## Output

- One findings file per module, normalised to the common schema.
- A merged, deduplicated findings file.
- The report, generated from the merged file.
- A prose summary: tested / not tested / environment / tool versions / confirmed
  vs likely / residual risk / decisions needed.

## What this skill must never do

- Grant its own scope.
- Widen a target.
- Report an internal AI-assisted assessment as an independent penetration test.
- Claim compliance with ASVS or WSTG because a checklist exists.
