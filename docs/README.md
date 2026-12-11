# Repository documentation index

Start here. Each document answers one question.

## If you want to…

| Goal | Read |
|---|---|
| Get running in ten minutes | `docs/QUICK_START.md` |
| Install agents, skills and the CLI | `docs/INSTALL_AND_ADOPTION.md` |
| Know what an agent or skill is for | `docs/AGENT_AND_SKILL_GUIDE.md` |
| Understand the scalability/resilience principle | `standard/BLOOMCORE_SECURE_ENGINEERING_AND_QUALITY_STANDARD.md` §16 |
| Meet the frontend UI/UX requirements | `standards/FRONTEND_UI_UX_STANDARD.md` |
| Run a full assessment | `toolkit/docs/WORKFLOW_GUIDE.md` |
| Understand the safety rules | `toolkit/docs/SAFETY_AND_AUTHORISATION.md` |
| Format a finding | `toolkit/docs/FINDING_AND_EVIDENCE_STANDARD.md` |
| Install a security tool | `toolkit/docs/TOOLS.md` |
| Handle evidence and report honestly | `docs/EVIDENCE_AND_REPORTING.md` |
| Fix something broken | `docs/TROUBLESHOOTING.md` |
| Version and maintain the toolkit | `docs/VERSIONING_AND_MAINTENANCE.md` |

## Map of the repository

```
README.md                     What this repository is and how it is governed
changelog/CHANGELOG.md        Dated, reviewed change history

standard/                     BC-SEC-STD-001 v1.1 — the engineering baseline
opencode/                     Existing global AGENTS.md and adoption guide
                              plus the original bloomcore-secure-engineering skill
agents/                       7 OpenCode agents
skills/                       17 OpenCode skills (16 security + creative-frontend-craft)
toolkit/
├── bloomcore_sec/            Python package, standard library only
├── tests/                    Unit tests + synthetic fixtures
├── docs/                     Operating docs (safety, workflow, tools, findings)
└── validate.py               Repository self-validation
configs/                      ZAP, nuclei, semgrep, trivy, gitleaks, project profile
rules/                        BloomCore Semgrep and Nuclei rules
standards/                    Testing procedures, ASVS/WSTG mappings and the
                              frontend UI/UX standard
templates/                    Existing product templates, security-assessment/
                              and DESIGN_SYSTEM_ADOPTION.md
tools/                        Evaluated-tools register
profiles/                     Per-application security profiles
evidence/                     Evidence conventions (contents excluded from git)
docs/                         Repository-level guides
references/                   Standards and version register
```

## Reading order for a first assessment

1. `docs/QUICK_START.md`
2. `toolkit/docs/SAFETY_AND_AUTHORISATION.md`
3. `toolkit/docs/WORKFLOW_GUIDE.md`
4. The skill for each module you run
5. `toolkit/docs/FINDING_AND_EVIDENCE_STANDARD.md` before writing findings

## The three rules that matter most

1. **No scope record, no testing.** Not a formality: the record is the
   authorisation.
2. **A scanner result is a hypothesis.** `confirmed` requires reproduction.
3. **Never overstate.** Not the coverage, not the severity, not the nature of the
   assessment.
