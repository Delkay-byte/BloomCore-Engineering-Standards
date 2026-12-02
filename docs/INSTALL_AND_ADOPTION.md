# Install and adopt the toolkit

Three levels of adoption, depending on what you need.

## Level 1 — Use the standards only (no tools)

Copy the relevant documents into a product's restricted documentation:

- `standards/*_TESTING.md` — the procedures.
- `templates/security-assessment/*` — the records.

Nothing here executes. This is the lowest-friction adoption and still improves
consistency.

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
