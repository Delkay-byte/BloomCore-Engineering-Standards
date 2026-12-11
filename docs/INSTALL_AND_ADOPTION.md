# Install and adopt the toolkit

Three levels of adoption, depending on what you need.

## The two adoption targets

| Target | What it gives you | Where |
|---|---|---|
| Security assurance toolkit | agents, skills, CLI, assessment procedures | this repository |
| Company engineering + frontend standard | the normative documents every product pins | `standard/`, `standards/` |

Most products adopt both. The standard is what a product is reviewed against; the
toolkit is one way to gather evidence. Neither replaces CI gates or human review.

## Level 1 — Use the standards only (no tools)

Copy the relevant documents into a product's restricted documentation:

- `standards/*_TESTING.md` — the procedures.
- `standards/FRONTEND_UI_UX_STANDARD.md` — the frontend requirements.
- `templates/security-assessment/*` — the records.
- `templates/DESIGN_SYSTEM_ADOPTION.md` — the checklist that proves the frontend
  standard was applied (tokens, components, interaction, responsive,
  accessibility). Copy it into the product's docs and complete it before a
  frontend review; a green build is not evidence for any row.

Nothing here executes. This is the lowest-friction adoption and still improves
consistency. Record the adopted standard version in the product's root `AGENTS.md`.

## Level 2 — Install the agents and skills in OpenCode

### Global (applies to every repository)

```bash
# Linux / macOS
mkdir -p ~/.config/opencode/{agents,skills}
cp agents/*.md ~/.config/opencode/agents/
cp -r skills/* ~/.config/opencode/skills/

# Windows (Git Bash)
mkdir -p "$HOME/.config/opencode/agents" "$HOME/.config/opencode/skills"
cp agents/*.md "$HOME/.config/opencode/agents/"
cp -r skills/* "$HOME/.config/opencode/skills/"
```

Do not overwrite files you did not create. Merge if a name collides.

Verify discovery:

```bash
opencode  # then ask: "list available skills" / open the agent picker
```

Skill IDs come from the directory name (`skills/bloomcore-zap-testing/SKILL.md`
→ `bloomcore-zap-testing`). Agent IDs come from the filename (`agents/security-auditor.md`
→ `security-auditor`).

### Installing the frontend skill for other agents

`creative-frontend-craft` uses the portable Agent Skills layout
(`<skill-id>/SKILL.md`), so it installs into any agent that scans a skills
directory. Verify the agent's current documented path before copying; do not assume
they share one directory. Common user-level locations:

| Agent | User-level skills directory |
|---|---|
| OpenCode | `~/.config/opencode/skills/` |
| Claude Code | `~/.claude/skills/` |
| Cursor | `~/.cursor/skills/` |
| ZCode | `~/.agents/skills/` (see the agent's own configuration guide) |

Copy the directory, then confirm the agent lists the skill. Keep one canonical copy
and symlink where the platform allows it; on Windows without Developer Mode, use
verified copies and re-run the copy after a standards update. Calculate SHA-256
hashes to prove the copies are identical.

### Per-product (recommended for teams)

```bash
mkdir -p .opencode/agents .opencode/skills
cp -r <this-repo>/agents/*.md .opencode/agents/
cp -r <this-repo>/skills/* .opencode/skills/
```

Commit these only if the product repository's access is at least as restricted as
this one.

### Referencing this repository instead of copying

Add a `skills` entry to `opencode.json`:

```jsonc
{
  "skills": ["../BloomCore-Engineering-Standards/skills"]
}
```

Relative paths resolve from the OpenCode working directory, not from the config
file. This keeps one copy authoritative but requires the checkout to be present.

## Level 3 — Install the Python toolkit CLI

No dependencies beyond Python 3.11+.

```bash
git clone https://github.com/Delkay-byte/BloomCore-Engineering-Standards.git
cd BloomCore-Engineering-Standards/toolkit

python -m bloomcore_sec --version
python -m bloomcore_sec doctor
```

Optional convenience — install as an editable package:

```bash
cd toolkit
pip install -e .
```

That requires a `pyproject.toml`; see the note below.

### Running without installing

```bash
cd BloomCore-Engineering-Standards/toolkit
python -m bloomcore_sec scope new --out ../assessments/BC-SAT-2026-001/scope.json
```

If you are outside the `toolkit` directory, add it to `PYTHONPATH`:

```bash
PYTHONPATH=/path/to/BloomCore-Engineering-Standards/toolkit python -m bloomcore_sec --version
```

## Verify the installation

```bash
# Toolkit integrity
python toolkit/validate.py

# Optional tools present?
python -m bloomcore_sec doctor

# End-to-end with synthetic fixtures (no target contacted)
python toolkit/tests/../validate.py
```

All should exit 0.

## Uninstall

Remove the copied agent and skill directories. Nothing else is installed.

## Packaging note

This repository does not ship a `pyproject.toml` yet. The toolkit is designed to
run from the checkout with `python -m bloomcore_sec`, which avoids adding a
package build step to a security repository. If you want an installed console
script, add a minimal `pyproject.toml` with a `[project.scripts]` entry
`bloomcore-sec = "bloomcore_sec.cli:main"` — but do that deliberately and record
it in the changelog.
