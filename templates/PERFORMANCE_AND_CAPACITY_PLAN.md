# Performance and capacity plan — [PRODUCT]

**Status:** TEMPLATE. **Standard:** BloomCore v1.0.

## Workload definition (before testing)

- Registered users / active users / simultaneous sessions / concurrent requests: [distinct numbers]
- Peak RPS and endpoint mix: [verified estimate]
- Tenant/branch distribution and dataset size: [ ]
- Upload/export/report workload: [ ]
- Targets: p50/p95/p99 latency, error rate, saturation limit: [ ]
- Stop conditions and owner approval: [ ]

## Profiles

| Profile | Users/rate | Duration | Environment | Result |
|---|---|---|---|---|
| Baseline | [ ] | [ ] | isolated | [ ] |
| Load | [ ] | [ ] | isolated | [ ] |
| Spike | [ ] | [ ] | isolated | [ ] |
| Stress | [ ] | [ ] | isolated | [ ] |
| Soak | [ ] | [ ] | isolated | [ ] |
| Concurrency | [ ] | [ ] | isolated | [ ] |

## Required evidence

Script commit, environment, data size, virtual users, throughput, p50/p95/p99,
errors, CPU/memory/DB pool/queue metrics, bottleneck, pass/fail decision.

No volumetric DDoS or destructive stress test against production. Do not claim
capacity from a smaller environment without stating the extrapolation limits.
