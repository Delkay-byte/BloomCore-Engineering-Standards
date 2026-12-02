# BloomCore Nuclei templates

Reviewed, narrow, high-signal templates for issues specific to BloomCore
applications. These are deliberately few.

Templates are **executable content**: each sends requests. Review before adding,
and never accept a template from an untrusted source.

## Standards for a template here

1. It detects a specific, real defect, not a general technology fingerprint.
2. It is non-destructive: no writes, no brute force, no fuzzing.
3. It has a precise matcher, not a single generic word, to avoid false positives.
4. It states the required precondition in `info.description`.
5. It documents how to validate a match manually.

## Naming

`<area>-<short-name>.yaml`, e.g. `exposure-debug-endpoint.yaml`.

## Validate before use

```bash
nuclei -validate -t rules/nuclei/
nuclei -tl -t rules/nuclei/          # list without running
```

## Example structure

```yaml
id: bloomcore-exposure-debug-endpoint

info:
  name: Debug endpoint exposed
  author: bloomcore
  severity: high
  description: |
    Precondition: an application deployed with debug routing enabled.
    A match indicates the endpoint responded; confirm it returns internal
    detail and is reachable without authentication before rating severity.
  tags: exposure,bloomcore
  reference:
    - https://owasp.org/www-project-web-security-testing-guide/
  classification:
    cwe-id: ["CWE-489"]

requests:
  - method: GET
    path:
      - "{{BaseURL}}/debug/"
    matchers-condition: and
    matchers:
      - type: status
        status: [200]
      - type: word
        part: body
        words:
          - "debug"
          - "environment"
        condition: and
```

A match is a hypothesis. Validate it manually and record the finding as `likely`
until reproduced.
