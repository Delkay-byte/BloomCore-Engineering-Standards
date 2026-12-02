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

from .errors import SafetyRefusal, ToolUnavailable, UsageError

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

# Tools that can send traffic to a network target. `run()` refuses to execute
# these without an ExecutionAuthorization minted by a passing preflight. This is
# defence against accidental and naive bypass (a script that calls run() directly,
# forgetting the scope check), not a sandbox: in-process code that deliberately
# constructs its own authorization can still proceed. Real isolation is a
# container/OS boundary, not a Python one. See docs/SAFETY_AND_AUTHORISATION.md.
NETWORK_TOOLS = frozenset({"nuclei", "docker", "strix", "zaproxy", "nikto", "sqlmap"})


class ExecutionAuthorization:
    """Proof that a preflight decision allowed this specific action.

    Minted only by `preflight.PreflightDecision.authorization()`. Carries the
    assessment id, the permitted action and the exact targets, so `run()` can
    refuse an argv that reaches a different host than the one authorised.
    """

    __slots__ = ("assessment_id", "action", "targets", "toolkit_version", "_sealed")

    def __init__(self, *, assessment_id: str, action: str, targets: tuple[str, ...] = (),
                 toolkit_version: str = ""):
        object.__setattr__(self, "_sealed", False)
        self.assessment_id = assessment_id
        self.action = action
        self.targets = tuple(targets)
        self.toolkit_version = toolkit_version
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, name, value):  # keep the token immutable once built
        if getattr(self, "_sealed", False):
            raise AttributeError("ExecutionAuthorization is immutable")
        object.__setattr__(self, name, value)

    @property
    def permits_network(self) -> bool:
        return self.action in ("passive", "active_nondestructive", "active_intrusive", "destructive")

    def __repr__(self) -> str:
        return (
            f"ExecutionAuthorization(assessment_id={self.assessment_id!r}, "
            f"action={self.action!r}, targets={self.targets!r})"
        )


def _argv_hosts(args: list[str]) -> set[str]:
    """Best-effort extraction of hosts an argv points at, for cross-checking."""
    from urllib.parse import urlparse

    hosts: set[str] = set()
    for arg in args:
        if "://" in arg:
            host = urlparse(arg).hostname
            if host:
                hosts.add(host.lower())
    return hosts


def _check_authorization(authorization: "ExecutionAuthorization | None", tool: str, args: list[str]) -> None:
    """Refuse network-capable execution that lacks a valid preflight token."""
    if tool not in NETWORK_TOOLS:
        return
    if authorization is None:
        raise SafetyRefusal(
            f"{tool} can reach a network target and requires a preflight authority. "
            "Run the matching `python -m bloomcore_sec scan-*` command, or obtain "
            "`preflight(...).authorization()` first. Refusing to execute."
        )
    if not isinstance(authorization, ExecutionAuthorization):
        raise SafetyRefusal(
            f"authorization must be an ExecutionAuthorization from preflight, got "
            f"{type(authorization).__name__}"
        )
    if not authorization.permits_network:
        raise SafetyRefusal(
            f"authorization action {authorization.action!r} does not permit network tools"
        )
    # If the argv names an absolute URL, it must be one the authorization covered.
    if authorization.targets:
        allowed = {t.lower() for t in authorization.targets}
        for host in _argv_hosts(args):
            if host not in allowed:
                raise SafetyRefusal(
                    f"{tool} argv targets {host!r}, which is not in the authorised "
                    f"set {sorted(allowed)}. Refusing to execute."
                )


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
    authorization: "ExecutionAuthorization | None" = None,
) -> ToolResult:
    """Execute a tool with an explicit argv list. No shell, no interpolation.

    Network-capable tools require an `authorization` minted by a passing
    preflight; otherwise this refuses before spawning anything.
    """
    _check_authorization(authorization, tool, args)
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

    # Evidence files must stay inside the evidence directory. `label` becomes a
    # filename, so strip any path component rather than trusting the caller.
    safe_label = Path(str(label).replace("\\", "/")).name or "tool"
    if safe_label in (".", ".."):
        safe_label = "tool"
    resolved_work = work.resolve()
    stdout_path = resolved_work / f"{safe_label}.stdout.log"
    stderr_path = resolved_work / f"{safe_label}.stderr.log"
    for path in (stdout_path, stderr_path):
        if path.resolve().parent != resolved_work:
            raise UsageError(f"evidence path escaped the evidence directory: {path}")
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
