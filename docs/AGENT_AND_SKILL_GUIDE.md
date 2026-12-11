# Agent and skill usage guide

## The difference

- **Agent** — a role with a prompt, permissions and a point of view. You invoke it
  for a job ("test the tenant isolation").
- **Skill** — a procedure loaded into the current context when relevant ("here is
  how to run ZAP safely"). Agents load skills; you can load one directly too.

Agents own decisions. Skills own procedure.

## Agents

| Agent | Mode | Use when | Does not |
|---|---|---|---|
| `security-auditor` | subagent | reviewing architecture and code before or instead of attacking | run any network scan |
| `penetration-tester` | primary | coordinating a full assessment | perform specialist deep-dives itself |
| `api-security-tester` | subagent | API authorisation, input, rate limits | touch the browser UI |
| `auth-security-tester` | subagent | login, session, MFA, escalation | test business logic |
| `tenant-isolation-tester` | subagent | cross-business/branch access | assess financial rules |
| `financial-integrity-tester` | subagent | approvals, replay, concurrency, audit | invent business thresholds |
| `security-remediation-reviewer` | subagent | verifying a fix and retesting | write the fix |

### Invocation

OpenCode selects subagents by description, or you name one:

```
@security-auditor review the authorisation model in src/middleware/
```

For a full assessment, start with the primary agent:

```
@penetration-tester run an assessment for BC-SAT-2026-001.
Scope record: assessments/BC-SAT-2026-001/scope.json
Environment: local lab only.
```

### Handoffs

All agents read and write findings in the common JSON format
(`toolkit/docs/FINDING_AND_EVIDENCE_STANDARD.md`). The coordinator merges files;
specialists never edit each other's output.

## Skills

| Skill | Load when |
|---|---|
| `bloomcore-security-assessment` | starting any assessment — load first |
| `bloomcore-strix-testing` | using Strix |
| `bloomcore-zap-testing` | web/API DAST |
| `bloomcore-nuclei-testing` | template scanning |
| `bloomcore-semgrep-review` | static review |
| `bloomcore-trivy-scanning` | dependencies, containers, IaC, secrets, SBOM |
| `bloomcore-owasp-asvs` | filling the ASVS matrix |
| `bloomcore-owasp-wstg` | filling the WSTG matrix |
| `bloomcore-authentication-testing` | auth and session work |
| `bloomcore-api-security-testing` | API work |
| `bloomcore-tenant-isolation-testing` | multi-tenant work |
| `bloomcore-financial-integrity-testing` | financial records |
| `bloomcore-data-protection-testing` | personal data, exports, logs |
| `bloomcore-infrastructure-security` | database, secrets, TLS, backup |
| `bloomcore-security-remediation` | fixing and retesting |
| `bloomcore-security-reporting` | writing the report |
| `creative-frontend-craft` | any frontend build, redesign, animation, audit or "AI slop" cleanup |

`creative-frontend-craft` is not a security skill. It is the company frontend craft
skill, paired with the normative `standards/FRONTEND_UI_UX_STANDARD.md`. Load it for
UI work, and load `ui-ux-pro-max` as well where that skill is installed.

```
Load @bloomcore-tenant-isolation-testing and build the isolation matrix for this app.
```

```
Load @creative-frontend-craft and standards/FRONTEND_UI_UX_STANDARD.md before
touching src/app. Audit first, then fix in stages, then run desktop/tablet/mobile QA.
```

## Keeping token use down

This is a design goal, not an afterthought.

- Load one skill per task, not all of them.
- Agents list only the skills they need in their `permissions`.
- `bloomcore-security-assessment` contains the mapping and points elsewhere rather
  than repeating procedures.
- Shared procedures live in `standards/` and are referenced, not copied.
- Do not load a tool skill for a module you are not running.

If an agent is loading five skills to answer one question, its prompt is wrong.

## A safe default prompt

```
Load @bloomcore-security-assessment.
Scope record: assessments/<ID>/scope.json
Do not contact any host outside it.
Do not expand scope. Stop and report any refusal from preflight.
Produce findings in the common format and a report.
```

## What agents must never do

- Authorise their own testing.
- Widen scope to make a scan work.
- Approve risk acceptance.
- Modify the safety framework.
- Report an internal assessment as an independent test.
