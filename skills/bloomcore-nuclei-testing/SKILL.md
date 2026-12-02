---
name: bloomcore-nuclei-testing
description: Run ProjectDiscovery Nuclei safely — template selection and review, severity profiles, rate limits, safe exclusions, and validation of template matches as hypotheses.
---

# Nuclei testing

Nuclei sends template-driven requests and reports matches. The templates are
executable content: a badly chosen template can send destructive requests, try
credentials, or scan far beyond the intended target. Selecting templates is a
security decision, not a convenience.

Verified against Nuclei v3.11.x.

## Install and verify

```bash
go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
# or download a release binary from the official releases page
nuclei -version
nuclei -update-templates
```

Record the Nuclei version and the `nuclei-templates` version in the assessment
log. Different template versions give different results.

## Never run these

- `-tags dos` — denial of service templates.
- `-tags fuzz` — fuzzing templates that send malformed traffic.
- `-tags brute-force`, `credential-stuffing` — authentication attacks.
- `-tags intrusive` — templates that write or mutate state.
- Any template you have not read. `nuclei -tl` lists what *would* run.
- Public IP ranges, third-party infrastructure, or anything not in the scope record.

## Safe invocation

The toolkit enforces scope, rate limits and default exclusions:

```bash
# List what would run, without running it
python -m bloomcore_sec scan-nuclei --record assessments/<ID>/scope.json \
  --target http://127.0.0.1:8080 --list-templates --dry-run \
  --evidence-dir assessments/<ID>/evidence --out evidence/nuclei.jsonl

# Run critical/high only, rate-limited to the scope record
python -m bloomcore_sec scan-nuclei --record assessments/<ID>/scope.json \
  --target http://127.0.0.1:8080 --severity critical,high \
  --exclude-tags "dos,fuzz,brute-force,credential-stuffing,intrusive" \
  --evidence-dir assessments/<ID>/evidence --out evidence/nuclei.jsonl
```

Raw equivalent, for reference:

```bash
nuclei -l targets.txt -t custom-templates/ -severity critical,high \
  -etags dos,fuzz,brute-force,credential-stuffing,intrusive \
  -rl 10 -c 4 -bs 4 -jsonl-export out.jsonl -silent -duc
```

`-rl` is requests/second, `-c` is template concurrency, `-bs` is hosts parallel
per template. `rate-limit` takes precedence over the other two. The toolkit maps
these from the scope record and clamps them to the profile ceiling.

## Template selection

1. Prefer BloomCore-authored templates in `rules/nuclei/` — narrow, reviewed.
2. Then the official `nuclei-templates` at a pinned tag.
3. Never add a third-party template repository without reading its templates.

Use `-tl` with your filters to preview:

```bash
nuclei -tags cve -severity critical,high -tl
```

If a stack-specific CVE check is genuinely needed, identify the exact technology
version from the product profile first, then select the specific template.

## Interpreting a match

A match means **the response matched a rule**. It does not establish:

- that the issue is exploitable in this application;
- that the component is reachable by an authorised attacker;
- the business impact;
- that the affected version is actually deployed at runtime.

Every match is `likely` until validated. Validation means: read the template,
understand what it matched, and confirm against the application. Where safe,
reproduce in the local lab.

Common false-positive causes: generic word/status matchers, WAF or proxy pages
that look like the vulnerable response, shared hosting showing another site's
version, and templates that check for a header the product intentionally sets.

## Rules

- Never scan public ranges or third parties.
- Never remove the exclusion list to "see more".
- Stay within the recorded rate limits; a template scan can look like an attack
  to monitoring and to the WAF.
- Coordinate with the application owner before any staging run so their alerts
  are not a mystery.

## Related

- `bloomcore-zap-testing` — passive/active web coverage.
- `configs/nuclei/safe-profile.ini` — the selection rules.
- `bloomcore-security-remediation` — closing what you find.
