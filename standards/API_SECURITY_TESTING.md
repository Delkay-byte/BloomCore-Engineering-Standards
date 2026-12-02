# API security testing — full procedure

Companion to `skills/bloomcore-api-security-testing`.

## Preconditions

- API host in the scope record.
- API definition (OpenAPI/SOAP/GraphQL) if available; otherwise map endpoints and
  record that mapping as a limitation.
- Synthetic accounts per role and per tenant.

## 1. Endpoint inventory

| Step | Action | Evidence |
|---|---|---|
| 1.1 | Obtain the specification; record its version and last-updated date | File or note |
| 1.2 | If no spec, map from routes in code and from observed traffic | Endpoint list |
| 1.3 | Note undocumented endpoints found | Separate list |
| 1.4 | Classify: public, authenticated, privileged, admin | Table |

A stale specification is a finding in itself: endpoints that exist but are not
documented are usually the least-tested.

## 2. Authentication enforcement

For every non-public endpoint, send:

| Variation | Expected |
|---|---|
| No token | 401 |
| Expired token | 401 |
| Malformed token | 401 |
| Token signed with wrong key (lab) | 401 |
| Token from a different environment | 401 |
| Token with a removed claim | 401 |

A 500 or a 200 with filtered data is a finding.

## 3. Object-level authorisation (BOLA)

Per resource family:

| Step | Action |
|---|---|
| 3.1 | Create owners A and B in different tenants |
| 3.2 | As A, request B's object by its real id |
| 3.3 | As A, request B's object by a guessed/sequential id |
| 3.4 | As A, request B's object with a tenant parameter set to B |
| 3.5 | As A, list with a filter pointing at B |
| 3.6 | As A, update/delete B's object |
| 3.7 | As A, export/download B's object |

Record status **and** body for each. Compare the body against B's seeded values.

## 4. Function-level authorisation (BFLA)

Call every privileged endpoint with a low-privilege token. Expected denial.
Then call every admin endpoint with no token.

## 5. Input handling

| Test | Expected |
|---|---|
| Missing required fields | 400 with a structured error |
| Extra unexpected fields (mass assignment) | Ignored |
| Wrong types (string for number, array for scalar) | 400 |
| Oversized body | 413 or rejected |
| Deeply nested JSON | Bounded |
| Unicode / normalisation tricks | Handled consistently |
| Server-derived values sent by client (amount, role, tenant, status) | Ignored |
| SQL/NoSQL/template injection indicators | Code review first; active only in lab |

## 6. Resource consumption

| Test | Expected |
|---|---|
| Page size unbounded | Bounded |
| Expensive query with a costly parameter | Limited |
| Burst at the recorded rate limit | 429 |
| Very large export request | Queued or limited |

Do not exceed the scope record's rate limits.

## 7. Error handling

Error responses must not contain: stack traces, SQL fragments, internal host
names, framework versions, provider secrets, or the raw request echoed back.

## 8. GraphQL specifics (if used)

- Introspection disabled in production, or explicitly accepted as a risk.
- Query depth and complexity limits.
- Authorisation per resolver, not only at the gateway.
- Batching abuse: many operations in one request.
- Field-level authorisation on sensitive fields.

## 9. WebSocket specifics (if used)

- Origin validated on connect.
- Authentication at connect time and re-checked on message.
- Authorisation per message/topic.
- Message size and rate limits.

## Recording

Every test result records: endpoint, method, identity, request shape, response
status, and a redacted body excerpt. Findings use the common format with
`category: api` or `tenant_isolation`.
