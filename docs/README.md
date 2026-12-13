# Repository documentation index

Start here. Each document answers one question.

## If you want to…

| Goal | Read |
|---|---|
| Get running in ten minutes | `docs/QUICK_START.md` |
| Install agents, skills and the CLI | `docs/INSTALL_AND_ADOPTION.md` |
| Know what an agent or skill is for | `docs/AGENT_AND_SKILL_GUIDE.md` |
| Run a full assessment | `toolkit/docs/WORKFLOW_GUIDE.md` |
| Understand the safety rules | `toolkit/docs/SAFETY_AND_AUTHORISATION.md` |
| Choose the security & observability stack for a project | `standards/SECURITY_AND_OBSERVABILITY_TIERS.md` |
| Set up a static storefront (GitHub/Cloudflare Pages) | `standards/TIER_1_STATIC_AND_FRONTEND_STOREFRONTS.md` |
| Set up a full-stack app, API or multi-tenant platform | `standards/TIER_2_FULL_STACK_APIS_AND_MULTI_TENANT.md` |
| Format a finding | `toolkit/docs/FINDING_AND_EVIDENCE_STANDARD.md` |
| Install a security tool | `toolkit/docs/TOOLS.md` |
| Handle evidence and report honestly | `docs/EVIDENCE_AND_REPORTING.md` |
| Fix something broken | `docs/TROUBLESHOOTING.md` |
| Version and maintain the toolkit | `docs/VERSIONING_AND_MAINTENANCE.md` |

## Map of the repository

```
README.md                     What this repository is and how it is governed
changelog/CHANGELOG.md        Dated, reviewed change history

standard/                     BC-SEC-STD-001 v1.0 — the engineering baseline
opencode/                     Existing global AGENTS.md and adoption guide
                              plus the original bloomcore-secure-engineering skill
agents/                       7 OpenCode agents
skills/                       16 OpenCode skills (adds 15 to the original one)
toolkit/
├── bloomcore_sec/            Python package, standard library only
├── tests/                    Unit tests + synthetic fixtures
├── docs/                     Operating docs (safety, workflow, tools, findings)
└── validate.py               Repository self-validation
configs/                      ZAP, nuclei, semgrep, trivy, gitleaks, sentry, k6, project profile
monitoring/                   Prometheus scrape + dashboard/alert checklist (Tier 2)
.github/workflows/            Reusable CI security gates template (checksum-pinned gitleaks)
rules/                        BloomCore Semgrep and Nuclei rules
standards/                    Tiered observability standard, testing procedures, ASVS/WSTG mappings
templates/                    Existing product templates + security-assessment/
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
