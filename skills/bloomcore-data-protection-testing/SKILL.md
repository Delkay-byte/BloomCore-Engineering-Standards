---
name: bloomcore-data-protection-testing
description: Test data protection and privacy — sensitive-data discovery, excessive exposure, access controls, retention, exports, logging leakage, encryption and API disclosure.
---

# Data protection testing

Find where sensitive data is, then check who can reach it, how it is stored, and
where it leaks.

Full procedure: `standards/DATA_PROTECTION_TESTING.md`.

## Step 1 — discover the data

From code, schema, migrations and the project profile, identify:

- personal data fields (names, contacts, identifiers, addresses),
- financial fields (amounts, references, balances),
- authentication material (hashes, tokens, keys),
- documents and uploads,
- free-text fields that can contain anything (notes, descriptions).

Classify each as public, internal, confidential, personal, financial, or secret.
Record the classification; it drives everything after.

## Step 2 — excessive exposure

For each API response and page:

- Does it return fields the caller does not need?
- Does it return internal identifiers, storage keys, provider references, or
  flags that reveal business logic?
- Does an error message or validation response echo input or internal state?
- Does a report or export include more than the requester's role needs?

## Step 3 — access control on data

- Personal-data fields behind the correct role and tenant.
- File and document access: direct URL, signed URL, and API path all enforce the
  same rule.
- Exports: scope, authorisation, and audit.
- Search: does full-text search expose records the caller cannot list?

## Step 4 — retention and deletion

- Is there a defined retention period, and is it implemented?
- Does deletion actually delete, or only soft-delete and keep the record
  accessible?
- Where applicable, is there a legal-hold mechanism?
- Are backups subject to the same retention intention (or documented otherwise)?

## Step 5 — leakage into logs and errors

- Are secrets, tokens and personal data redacted from logs?
- Do error responses include stack traces, query fragments, or internal hosts?
- Do analytics or monitoring pipelines receive personal data?

## Step 6 — encryption

- In transit: TLS version and configuration, HSTS, no mixed content.
- At rest: databases, backups, object storage.
- Application-level encryption where the data classification requires it.
- Key management: rotation, access, and separation from data.

## Step 7 — API and report disclosure

- Combined responses that assemble more than any single endpoint should.
- Report generation that pulls across tenants or roles.
- Download endpoints that bypass the normal authorisation path.

## Keep legal separate from technical

Technical findings go in the findings register. Legal conclusions (GDPR, Ghana
DPC, contractual obligations) belong to qualified counsel and are recorded
separately. Do not write "GDPR compliant" or "non-compliant". Write what the
system does and let the legal owner draw conclusions.

## Related

- `bloomcore-tenant-isolation-testing` — the boundary that most often exposes data.
- `bloomcore-infrastructure-security` — storage and backup protection.
- `bloomcore-owasp-asvs` V5, V14.
