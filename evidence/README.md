# Directory conventions for assessments and evidence

This file documents what must never be committed. The patterns are enforced by
`.gitignore` at the repository root.

## Directories in this repository

```
agents/                OpenCode agents (committed)
skills/                OpenCode skills (committed)
toolkit/               Python package, CLI, tests, validator (committed)
toolkit/tests/fixtures synthetic, non-sensitive test data (committed)
configs/               Reusable configuration templates (committed)
rules/                 Semgrep and Nuclei rules (committed)
standards/             Testing procedures and mappings (committed)
templates/             Report templates (committed)
tools/                 Evaluated-tools register (committed)
workflows/             Step-by-step workflow guides (committed)
profiles/              Project security profiles (committed examples only)
docs/                  Repository documentation (committed)
references/            Standards and version register (committed)
changelog/              Change history (committed)
```

## Directories you create per assessment — never committed

```
assessments/<ID>/
├── scope.json              # authorisation record (may contain internal hostnames)
├── plan.md
├── findings/               # normalised findings JSON
├── evidence/               # raw tool output, request/response captures
├── report/                 # generated reports
└── tools.json              # tool execution log
```

Why these are excluded: they contain internal hostnames, real (or realistic)
evidence captures, and in the worst case data that would be a disclosure if the
repository were ever shared or its history exposed.

Store them in the product's restricted assessment location. If they must live in
a repository, use a dedicated private repository with access limited to the
assessment team, never this shared standards repository.

## Evidence hygiene rules

1. Redact before saving. The normalisers withhold secret values, but request and
   response captures you save manually do not.
2. No live tokens, cookies, keys, or passwords in any file, including tool logs.
3. No unmasked personal data. Use synthetic fixtures for anything that appears in
   a report.
4. Delete test accounts and test data after the assessment.
5. If evidence must be retained for a finding, retain the minimum that proves the
   claim.

## Checking before you commit

```bash
python toolkit/validate.py
git status --short
git diff --cached --stat
```

Then read the diff. The validator catches known secret patterns and excludes
`assessments/`, but it cannot tell you that an internal hostname is confidential.
That judgement is yours.
