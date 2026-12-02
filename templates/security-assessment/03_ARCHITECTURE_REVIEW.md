# 03 — Pre-assessment architecture review

**Application:** [ ] · **Commit:** [ ] · **Date:** [ ]
**Status:** TEMPLATE. Fill from code and configuration. Label each line
`verified in code`, `verified in config`, `approved rule`, `assumption`, `unknown`.

## System context

- Users and roles: [ ]
- External providers: [ ]
- Trust boundaries: [list, with where the control sits relative to the boundary]
- Data classes crossing each boundary: [ ]

## Components

| Component | Technology | Verified | Trusted side of boundary? |
|---|---|---|---|
| Frontend | | | never trusted |
| API / backend | | | |
| Database | | | |
| Queue / cache | | | |
| Object storage | | | |
| Identity provider | | | |
| Edge (CDN/WAF) | | | |

## Entry points

| Entry point | Auth required | Authorisation enforced where | Job/webhook? |
|---|---|---|---|
| | | | |

Include: HTTP routes, GraphQL resolvers, webhooks, queue consumers, scheduled
jobs, admin surfaces, direct storage access.

## Data flow for sensitive data

1. Where does sensitive data enter? [ ]
2. Where is it stored? [ ]
3. Who can read it (role + tenant)? [ ]
4. Where is it logged? [ ]
5. Where does it leave (providers, exports, analytics)? [ ]
6. How is it deleted? [ ]

## Authorisation model

- Where is the tenant derived? [session / claim / request — name it]
- Where is ownership checked? [middleware / data layer / query]
- Which roles are cross-tenant by design? [ ]
- Is there a central helper, or duplicated checks? [ ]

## Known weaknesses observed before testing

| Observation | Evidence | Class |
|---|---|---|
| | | |

## Questions for the product owner

| Question | Why it blocks testing |
|---|---|
| | |

## Initial risk hypothesis

Three sentences: what is most likely to be wrong, and why.
