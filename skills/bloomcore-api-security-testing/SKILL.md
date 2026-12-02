---
name: bloomcore-api-security-testing
description: Test API authentication, object-level and function-level authorisation, input handling, rate limits and cross-boundary access through direct API requests.
---

# API security testing

An API is not safe because the UI does not show the dangerous thing. Test the
API directly, with each role, against objects the caller does not own.

Full procedure: `standards/API_SECURITY_TESTING.md`.

## The core test: object-level authorisation

For every object-returning endpoint:

1. Two owners (A and B) in different tenants, synthetic.
2. As A, create or identify an object owned by B.
3. As A, request B's object by its real id.
4. Repeat with a sequential/guessed id and with a foreign tenant id in the query.
5. Compare status **and** body. A 200 with a subtly different body can still leak.

Do this per resource family. Report families not tested.

## Function-level authorisation

Call each privileged endpoint with a low-privilege token. Expected: denial
(403/404), not a redirect and not a 200 with filtered data.

## Authentication enforcement

Every protected endpoint, with: no token, expired token, malformed token,
token from another environment, and (in the lab) a token signed with the wrong
key.

## Input handling

- Missing, extra, wrong-typed fields.
- Oversized bodies and deeply nested JSON.
- Unicode and normalisation tricks.
- Server-derived values sent by the client (amount, role, tenant, status). The
  server must ignore them.
- Mass assignment: extra fields silently persisted.

## Resource consumption

- Pagination: can a client request an unbounded page size?
- Expensive endpoints: rate limits, query costing, timeouts.
- Burst within the scope record's rate limit, not beyond it.

## Error handling

Error bodies must not contain stack traces, SQL fragments, internal hostnames,
framework versions, or provider credentials.

## Tooling

```bash
# ZAP API scan from an OpenAPI definition (passive)
python -m bloomcore_sec scan-api --record assessments/<ID>/scope.json \
  --definition docs/api/openapi.yaml --format openapi \
  --evidence-dir assessments/<ID>/evidence
```

Precise authorisation tests are better done with a small reproducible script than
with a scanner: you control the identity, the target and the assertion, and the
script becomes the evidence.

## Distinguish clearly

- **Confirmed**: A's token returned B's data, reproducibly.
- **Likely**: the response shape suggests a leak but you could not prove ownership
  of the returned record.
- **Informational**: an unnecessary field returned, with no ownership implication.

## Related

- `bloomcore-tenant-isolation-testing` — the multi-tenant model in depth.
- `bloomcore-authentication-testing` — the identity layer itself.
- `bloomcore-owasp-asvs` V4, V8.
