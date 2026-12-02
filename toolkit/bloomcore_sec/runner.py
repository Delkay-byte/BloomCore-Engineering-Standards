"""External tool discovery, version capture and guarded execution.

The runner is deliberately boring: it never decides *whether* to run (preflight
does that), it only builds an exact command, executes it without a shell, and
records what happened. `dry_run` renders the command so an operator can review
it before anything touches a target.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .errors import ToolUnavailable, UsageError

VERSION_FLAGS = {
    "nuclei": ["-version"],
    "semgrep": ["--version"],
    "trivy": ["--version"],
    "gitleaks": ["version"],
    "strix": ["--version"],
    "docker": ["--version"],
    "osv-scanner": ["--version"],
    "checkov": ["--version"],
    "syft": ["version"],
    "grype": ["version"],
}

# Tools that must never be invoked with a shell=True style string.
MAX_CAPTURE = 4_000_000


@dataclass
class ToolResult:
    tool: str
    version: str | None
    command: list[str]
    exit_code: int | None
    started: str
    finished: str
    stdout_path: str | None
    stderr_path: str | None
    dry_run: bool = False
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "tool": self.tool,
            "version": self.version,
            "command": self.command,
            "exit_code": self.exit_code,
            "started": self.started,
            "finished": self.finished,
            "stdout": self.stdout_path,
            "stderr": self.stderr_path,
            "dry_run": self.dry_run,
            "notes": self.notes,
        }


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def discover(tool: str) -> str | None:
    return shutil.which(tool)


def version(tool: str) -> str | None:
    exe = discover(tool)
    if not exe:
        return None
    flags = VERSION_FLAGS.get(tool, ["--version"])
    try:
        proc = subprocess.run(
            [exe, *flags],
            capture_output=True,
            text=True,
            timeout=30,
            shell=False,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    output = (proc.stdout or proc.stderr or "").strip().splitlines()
    for line in output:
        if line.strip():
            return line.strip()[:200]
    return None


def inventory(tools: list[str]) -> dict:
    rows = []
    for tool in tools:
        exe = discover(tool)
        rows.append(
            {
                "tool": tool,
                "present": bool(exe),
                "path": exe,
                "version": version(tool) if exe else None,
                "required": False,
            }
        )
    return {"checked": _now(), "tools": rows}


def run(
    tool: str,
    args: list[str],
    *,
    dry_run: bool,
    workdir: str | Path,
    label: str,
    timeout: int = 3600,
    env: dict | None = None,
) -> ToolResult:
    """Execute a tool with an explicit argv list. No shell, no interpolation."""
    exe = discover(tool)
    if not exe and not dry_run:
        raise ToolUnavailable(
            f"{tool} is not on PATH. Install it (see toolkit/docs/TOOLS.md) or "
            "run with --dry-run to inspect the command first."
        )
    work = Path(workdir)
    work.mkdir(parents=True, exist_ok=True)
    command = [exe or tool, *args]
    started = _now()

    if dry_run:
        return ToolResult(
            tool=tool,
            version=version(tool),
            command=command,
            exit_code=None,
            started=started,
            finished=started,
            stdout_path=None,
            stderr_path=None,
            dry_run=True,
            notes=["dry run: nothing executed"],
        )

    stdout_path = work / f"{label}.stdout.log"
    stderr_path = work / f"{label}.stderr.log"
    with open(stdout_path, "wb") as out, open(stderr_path, "wb") as err:
        try:
            proc = subprocess.run(
                command,
                stdout=out,
                stderr=err,
                timeout=timeout,
                shell=False,
                check=False,
                cwd=None,
                env=env,
            )
            code = proc.returncode
        except subprocess.TimeoutExpired:
            code = None
        except OSError as exc:
            raise ToolUnavailable(f"failed to start {tool}: {exc}") from exc

    return ToolResult(
        tool=tool,
        version=version(tool),
        command=command,
        exit_code=code,
        started=started,
        finished=_now(),
        stdout_path=str(stdout_path),
        stderr_path=str(stderr_path),
        dry_run=False,
        notes=["timed out"] if code is None else [],
    )


def read_json_output(result: ToolResult) -> dict | list:
    """Read a JSON artefact a tool wrote to its stdout log."""
    if not result.stdout_path:
        raise UsageError("no stdout captured (dry run?)")
    text = Path(result.stdout_path).read_text(encoding="utf-8", errors="replace")
    if not text.strip():
        return {}
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise UsageError(f"tool output was not JSON: {exc}") from exc


def emit(text: str) -> None:
    sys.stdout.write(text.rstrip() + "\n")
