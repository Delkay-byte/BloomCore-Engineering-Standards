# Data protection and privacy testing — full procedure

Companion to `skills/bloomcore-data-protection-testing`.

## 1. Data inventory

Build this from the schema, not from documentation alone.

| Field / asset | Class | Stored where | Encrypted | Who can read | Retention |
|---|---|---|---|---|---|
| customer.name | personal | db:customers | at-rest | tenant members | indefinite? |
| customer.id_number | personal-sensitive | db:customers | at-rest | admin only | ? |
| invoice.amount | financial | db:invoices | at-rest | tenant members | 7 years? |
| upload.documents | confidential | object storage | ? | tenant members | ? |
| auth.password_hash | secret | db:users | hash | nobody | account life |

Any `?` is a finding or an open question. Record which.

## 2. Excessive exposure

For each response, page and export:

- [ ] No fields beyond the caller's need.
- [ ] No internal identifiers (storage keys, provider refs, internal seq ids)
      unless required.
- [ ] No flags that reveal business logic the caller should not infer.
- [ ] Error responses do not echo input or internal state.
- [ ] Pagination does not leak total counts across tenants.

## 3. Access control

- [ ] Personal fields gated by role and tenant.
- [ ] Documents: API path, direct URL and signed URL all enforce the same rule.
- [ ] Exports: scoped, authorised, and audited.
- [ ] Search does not surface records the caller cannot list.
- [ ] Report generation respects the requesting role and tenant.

## 4. Retention and deletion

- [ ] Retention period defined per data class.
- [ ] Implemented, not just documented.
- [ ] Deletion removes the record and its derivatives (backups handled per policy).
- [ ] Soft-deleted records are not retrievable through the API.
- [ ] Legal hold mechanism exists where applicable.

## 5. Logging and error leakage

- [ ] Passwords, tokens, keys never logged.
- [ ] Personal data minimised in logs; identifiers preferred over values.
- [ ] Error responses contain no stack traces or internal details.
- [ ] Log retention and access controlled.
- [ ] Monitoring/analytics pipelines do not receive raw personal data.

## 6. Encryption

| Layer | Check |
|---|---|
| In transit | TLS version, HSTS, no mixed content |
| Database at rest | Provider or volume encryption enabled |
| Backups | Encrypted, access controlled |
| Object storage | Encryption enabled, private ACL |
| Application-level | Used where classification requires it |
| Key management | Rotation, access separation, no key in source |

## 7. Disclosure through APIs and reports

- [ ] Combined endpoints do not assemble more than any single one should.
- [ ] Report generation does not cross tenant or role boundaries.
- [ ] Download endpoints do not bypass authorisation.
- [ ] GraphQL field-level filtering is enforced, not just query-level.

## Technical versus legal

Record technical facts here:

- "Passwords are hashed with Argon2id, parameters X."
- "Personal data is retained indefinitely; no deletion endpoint exists."
- "Data is transferred to an email provider outside Ghana."

Do **not** write:

- "GDPR compliant."
- "DPC compliant."
- "Lawful basis established."

Those are legal conclusions for qualified counsel. The Ghana Data Protection
Commission guidance and the OWASP privacy references are informative, not
certifications.

## Evidence

- Classification table filled from the schema.
- Sample responses showing presence/absence of sensitive fields (redacted).
- Retention configuration or its absence.
- Encryption configuration references.
- Log samples demonstrating redaction.
