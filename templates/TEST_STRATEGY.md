# Test strategy — [PRODUCT]

**Status:** TEMPLATE. **Standard:** BloomCore v1.0.

## Commands and environment

| Check | Exact command | Environment | Required gate |
|---|---|---|---|
| Install from lockfile | [ ] | [ ] | yes/no |
| Format / lint / type | [ ] | [ ] | [ ] |
| Unit / component | [ ] | isolated | [ ] |
| Integration / API | [ ] | isolated DB/services | [ ] |
| Build | [ ] | [ ] | [ ] |
| Migration validation | [ ] | disposable DB | [ ] |
| Permission / tenant regressions | [ ] | synthetic tenants | [ ] |
| Critical browser journeys | [ ] | isolated app | [ ] |
| Accessibility smoke | [ ] | [ ] | [ ] |
| Secret scan / SCA / SAST | [ ] | [ ] | [ ] |
| Staging DAST | [ ] | staging only | scheduled |
| Performance / capacity | [ ] | controlled env | scheduled, approved |

Do not paste generic YAML without verifying real scripts, services, secrets, runtimes and test data.

## Layer coverage

| Layer | Covered | Tool | Gap / owner |
|---|---|---|---|
| Static, unit, component | [ ] | [ ] | [ ] |
| Integration / API / contract | [ ] | [ ] | [ ] |
| E2E / scenario | [ ] | [ ] | [ ] |
| Security / abuse | [ ] | [ ] | [ ] |
| Accessibility | [ ] | [ ] | [ ] |
| Performance / resilience / recovery | [ ] | [ ] | [ ] |

## Exit criteria

No unresolved critical finding; high findings fixed or risk-accepted with expiry and compensating controls; critical permission and tenant tests passing; build and migration checks green; exact commands and results recorded. A green suite alone is not production readiness.
