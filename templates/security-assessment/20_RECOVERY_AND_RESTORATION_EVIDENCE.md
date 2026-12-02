# 20 — Recovery and restoration evidence

**Application:** [ ] · **Environment:** [ ] · **Drill date:** [ ]
**Status:** TEMPLATE. This document exists because a backup is not evidence of
recovery.

## Drill authorisation

- Authorised by: [ ] · Date: [ ]
- Environment used: [non-production that mirrors production]
- Maintenance window: [ ]

## Backup used

| Property | Value |
|---|---|
| Backup timestamp | |
| Backup type | [full / incremental / snapshot] |
| Size | |
| Storage location | |
| Encryption | |
| Verification method | [checksum / provider verification] |

## Restore execution

| Step | Planned duration | Actual duration | Result |
|---|---|---|---|
| Provision clean environment | | | |
| Restore backup | | | |
| Apply configuration | | | |
| Start application | | | |
| Smoke test | | | |
| Data integrity check | | | |

## Integrity verification

| Check | Expected | Observed | Pass |
|---|---|---|---|
| Row counts on key tables | | | |
| Latest record timestamp | | | |
| Referential integrity | | | |
| Application smoke test | | | |
| Authentication works | | | |
| Sample record contents | | | |

## Against objectives

| Objective | Target | Achieved | Pass |
|---|---|---|---|
| RTO (recovery time) | | | |
| RPO (data loss window) | | | |

## Gaps found

| Gap | Impact | Action | Owner | Due |
|---|---|---|---|---|
| | | | | |

## Cleanup

- Restored environment destroyed: [ ] Date: [ ]
- Any production impact: [ ] Describe: [ ]

## Conclusion

[Two sentences: can the application be recovered within its objectives, and what
must change before the next drill.]

## Notes

A drill performed in a smaller environment does not prove production recovery.
State the differences and what they could hide.
