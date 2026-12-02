# Security profiles

A profile describes one application's real architecture and risk so the toolkit
selects the right modules instead of running everything.

## Files

| File | Purpose |
|---|---|
| `configs/profiles/PROJECT_PROFILE.template.yaml` | The machine-readable template |
| `profiles/maacash.example.md` | Worked example (first adopter) |
| `profiles/<app>.md` | One per BloomCore application |

## Rules

1. **No hardcoded assumptions.** A profile is per-application. Do not copy
   MaaCash's tenancy model into another product.
2. **Evidence-backed values.** Mark anything unverified as `assumption`. An
   assessment that starts from assumptions produces wrong findings.
3. **No sensitive values.** No credentials, no production hostnames, no customer
   data. If a value would be confidential, it does not go here.
4. **Modules are a decision, not a default.** `optional_modules` requires a
   separate decision with a reason.
5. **Record the unknowns.** The `unknowns` list is what the assessment must
   resolve first. An empty list usually means the profile was not written
   honestly.

## Creating a profile for a new application

1. Copy `configs/profiles/PROJECT_PROFILE.template.yaml`.
2. Read the code and configuration. Fill what you can verify.
3. Mark the rest `assumption` and add it to `unknowns`.
4. Ask the product owner the questions you cannot answer.
5. Review before each assessment; architecture changes invalidate a profile.

## How the toolkit uses it

The CLI does not parse the profile automatically — deliberately, because module
selection is a judgement call that should be made and recorded by a person or a
coordinating agent. The profile is the record of that decision.

Agents read it to choose skills. `bloomcore-security-assessment` contains the
mapping table.
