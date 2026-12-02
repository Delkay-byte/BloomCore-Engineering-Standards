---
name: bloomcore-strix-testing
description: Safely use Strix for AI-assisted penetration testing — installation, provider configuration, scoped source and running-app assessment, and validation of AI-generated findings.
---

# Strix AI-assisted penetration testing

Strix runs autonomous agents that attempt to find and prove vulnerabilities. It
is powerful and it is dangerous: it will actively attack whatever you point it
at. Treat every run as an authorised penetration test, because that is what it
is.

Verified against Strix v1.8.x (`usestrix/strix`). Recheck the CLI after any
upgrade; Strix changes quickly.

## Prerequisites

- Docker installed and the daemon running. Strix runs its agents in a sandbox
  container and pulls the image on first use.
- An LLM provider key or subscription. There is no free offline mode.
- A validated scope record. Not optional.

## Install and verify

```bash
curl -sSL https://strix.ai/install | bash
strix --version
strix --update        # or: pipx upgrade strix-agent / uv tool upgrade strix-agent
docker info > /dev/null && echo "docker ok"
```

If you cannot verify the installer script before running it, install with a
package manager instead (`pipx install strix-agent`) and record the method.

## Provider configuration — never hardcode

Configuration is environment-based:

```bash
export STRIX_LLM="openrouter/z-ai/glm-5.3"    # example selector; pick your provider
export LLM_API_KEY="$(< /run/secrets/llm_key)"  # from a secret manager, not a file in the repo
# export LLM_API_BASE="http://127.0.0.1:11434"  # local model endpoint, if used
```

Rules:

- Never write the key into a repository file, a Dockerfile, a scope record, or a
  report.
- Prefer a secret manager or an injected environment variable over a shell
  history entry.
- Strix caches configuration in `~/.strix/cli-config.json`. Check that file does
  not contain a key before backing it up or sharing a machine.

## Choose the mode deliberately

**Source-code assessment** — no live target, lowest risk:

```bash
strix --target ./app-directory
strix --target https://github.com/Delkay-byte/example-app
```

**Running application** — needs a target in the scope record:

```bash
strix --target https://staging.example.internal --instruction "Testing is authorised under assessment BC-SAT-2026-001"
```

**API with a definition:**

```bash
strix --target ./openapi.yaml --target https://api.staging.example.internal
```

**Headless, fails when it finds something (CI):**

```bash
strix -n --target ./ --scan-mode quick
```

Use `strix view` to review a run locally. It binds to `127.0.0.1` and prints a
tokened link: treat that link as a credential.

## Scope discipline

Strix will follow what it finds. Before running against anything live:

1. Preflight through the toolkit first:
   ```bash
   python -m bloomcore_sec preflight --record assessments/<ID>/scope.json \
     --action passive --target <url> --tool strix
   ```
2. Put the scope limits in the instruction so the agent does not wander:
   ```
   --instruction "Scope: only <host>. Do not attempt denial of service, brute
   force, or credential stuffing. Do not test payment provider or third-party
   systems. Data must remain synthetic. Stop and report rather than escalating."
   ```
3. Run in the local lab or staging. Production only if the record authorises it
   and the instruction is explicit.
4. Watch the run. `-n` is for CI on source code, not for unattended live attacks.

## Interpreting results

Strix attempts to produce working proofs of concept, which reduces — but does not
eliminate — false positives. Treat its output as **hypotheses that came with
evidence**:

- Read every claimed exploit. Does the reproduction actually demonstrate the
  impact claimed?
- Anything not reproduced is `likely`, not `confirmed`.
- An "auto-fix" suggestion is a proposal, never a fix. Hand it to
  `security-remediation-reviewer`.
- Check the run directory (`strix_runs/<run-name>`) for the raw evidence before
  trusting the summary.

## Rules

- Authorised use only. Strix actively attacks its target.
- Never point it at infrastructure you do not own, including payment providers.
- Never give it production credentials.
- Do not let it run unattended against a live target.
- Record the model, provider, Strix version and run name in the assessment log —
  results are not reproducible without them.

## Related

- `bloomcore-security-assessment` — where this fits in the plan.
- `bloomcore-zap-testing`, `bloomcore-nuclei-testing` — deterministic
  alternatives that are easier to defend and reproduce.
- `toolkit/docs/TOOLS.md` — installation detail and known limitations.
