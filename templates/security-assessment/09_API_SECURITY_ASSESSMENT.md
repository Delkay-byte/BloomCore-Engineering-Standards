# 09 — API security assessment

**Application:** [ ] · **API base:** [ ] · **Environment:** [ ]
**Status:** TEMPLATE. Full procedure: `standards/API_SECURITY_TESTING.md`.

## Endpoint inventory

- Specification: [path or "none — mapped from code"] · Version/date: [ ]
- Documented endpoints: [count]
- Undocumented endpoints found: [count and list]

## Authentication enforcement

| Endpoint class | No token | Expired | Malformed | Wrong-env | Removed claim |
|---|---|---|---|---|---|
| Public | n/a | n/a | n/a | n/a | n/a |
| Authenticated | | | | | |
| Privileged | | | | | |
| Admin | | | | | |

## Object-level authorisation (BOLA)

| Resource family | Real-id cross-tenant | Guessed id | Tenant param | List filter | Update | Export | Status |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

## Function-level authorisation (BFLA)

| Endpoint | Low-privilege result | Expected | Status |
|---|---|---|---|
| | | | |

## Input handling

| Test | Result | Status |
|---|---|---|
| Missing required field | | |
| Extra field (mass assignment) | | |
| Wrong type | | |
| Oversized body | | |
| Deep nesting | | |
| Unicode / normalisation | | |
| Server-derived value supplied by client | | |

## Resource consumption

| Endpoint | Unbounded page size? | Rate limited? | Status |
|---|---|---|---|
| | | | |

## Error handling

Observed in error responses: stack trace [ ], SQL fragment [ ], internal host [ ],
framework version [ ], echoed input [ ].

## GraphQL / WebSocket (if applicable)

| Check | Result |
|---|---|
| Introspection policy | |
| Depth/complexity limits | |
| Per-resolver authorisation | |
| Field-level authorisation | |
| WebSocket origin check | |
| WebSocket message authorisation | |

## Findings

| ID | Title | Severity | Status |
|---|---|---|---|
| | | | |

## What was not tested

- [ ]
