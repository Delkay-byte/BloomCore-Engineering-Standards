"""Preflight: the single choke point every scan wrapper must pass through.

Nothing in this toolkit may reach a target without a `PreflightDecision` that
says ALLOW. The design goal is that a wrong or missing safety input fails
closed, with an explanation a human can act on, rather than defaults to "run".
"""

from __future__ import annotations

import ipaddress
import shutil
import socket
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

from . import __version__
from .errors import SafetyRefusal, ToolUnavailable
from .scope import MAX_CONCURRENCY, MAX_RPS, PROFILES, ScopeRecord

# Repository-level guard: this toolkit repository must never be pointed at a
# live application during toolkit development. See workflows/TOOLKIT_VALIDATION.md.
TOOLKIT_REPO_SENTINEL = "BloomCore-Engineering-Standards"

PUBLIC_SUFFIX_HINT = (
    "Targets must resolve to loopback or a private RFC1918/unique-local address "
    "unless the scope record names them explicitly with written authorisation."
)


@dataclass
class Target:
    raw: str
    scheme: str
    host: str
    port: int | None
    path: str

    @property
    def origin(self) -> str:
        port = f":{self.port}" if self.port and self.port not in (80, 443) else ""
        return f"{self.scheme}://{self.host}{port}"


@dataclass
class Check:
    name: str
    ok: bool
    detail: str
    blocking: bool = True


@dataclass
class PreflightDecision:
    allowed: bool
    assessment_id: str
    action: str
    checks: list[Check] = field(default_factory=list)
    targets: list[Target] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    toolkit_version: str = __version__

    @property
    def failures(self) -> list[Check]:
        return [c for c in self.checks if not c.ok and c.blocking]

    def explain(self) -> str:
        lines = [
            f"assessment: {self.assessment_id}",
            f"requested action: {self.action}",
            f"decision: {'ALLOW' if self.allowed else 'REFUSE'}",
        ]
        for check in self.checks:
            mark = "ok  " if check.ok else ("FAIL" if check.blocking else "warn")
            lines.append(f"  [{mark}] {check.name}: {check.detail}")
        for note in self.notes:
            lines.append(f"  note: {note}")
        return "\n".join(lines)

    def require_allowed(self) -> None:
        if self.allowed:
            return
        failures = self.failures
        # Distinguish "you have not installed the tool" from "you are not
        # authorised". Both refuse, but the operator's next action differs, and
        # the documented exit-code contract says so (3 = refused, 4 = tool).
        if failures and all(c.name.startswith("tool_present:") for c in failures):
            tool = failures[0].name.split(":", 1)[1]
            raise ToolUnavailable(
                f"{tool} is required by this command but is not on PATH. Install it "
                "(see toolkit/docs/TOOLS.md) or use --dry-run to inspect the command."
            )
        detail = "\n".join(f"- {c.name}: {c.detail}" for c in failures)
        raise SafetyRefusal(
            "preflight refused this operation. Fix these checks or obtain "
            f"written authorisation:\n{detail}"
        )

    def to_dict(self) -> dict:
        return {
            "toolkit_version": self.toolkit_version,
            "assessment_id": self.assessment_id,
            "action": self.action,
            "allowed": self.allowed,
            "checks": [
                {"name": c.name, "ok": c.ok, "detail": c.detail, "blocking": c.blocking}
                for c in self.checks
            ],
            "targets": [t.__dict__ for t in self.targets],
            "notes": self.notes,
        }

    def authorization(self):
        """Mint an ExecutionAuthorization for run().

        Refuses unless the decision allowed the action, so a refused preflight
        cannot be turned into a runnable token.
        """
        from .runner import ExecutionAuthorization

        self.require_allowed()
        return ExecutionAuthorization(
            assessment_id=self.assessment_id,
            action=self.action,
            targets=tuple(t.host for t in self.targets),
            toolkit_version=self.toolkit_version,
        )


def parse_target(raw: str) -> Target:
    """Parse a target without silently inventing a scheme for URLs.

    A bare host or IP is treated as http for local lab convenience; anything with
    a scheme keeps it. Refuses schemes we do not test (e.g. file://, gopher://).
    """
    text = raw.strip()
    if not text:
        raise SafetyRefusal("empty target")
    if "://" not in text:
        text = f"http://{text}"
    parsed = urlparse(text)
    if parsed.scheme not in ("http", "https"):
        raise SafetyRefusal(
            f"target scheme {parsed.scheme!r} is not testable; only http and https are allowed"
        )
    host = (parsed.hostname or "").lower()
    if not host:
        raise SafetyRefusal(f"target has no host: {raw!r}")
    return Target(
        raw=raw,
        scheme=parsed.scheme,
        host=host,
        port=parsed.port,
        path=parsed.path or "/",
    )


def _resolves_to_private(host: str) -> tuple[bool, str]:
    if host in ("localhost",):
        return True, "loopback hostname"
    try:
        addr = ipaddress.ip_address(host)
    except ValueError:
        try:
            infos = socket.getaddrinfo(host, None)
        except OSError:
            return False, "could not resolve host"
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if not (ip.is_private or ip.is_loopback or ip.is_link_local):
                return False, f"resolves to public address {ip}"
        return True, "resolves only to private/loopback addresses"
    if addr.is_loopback:
        return True, "loopback address"
    if addr.is_private or addr.is_link_local:
        return True, "private address"
    if addr.is_global:
        return False, f"public address {addr}"
    return False, f"unsupported address class {addr}"


def preflight(
    record: ScopeRecord,
    action: str,
    targets: list[str] | None = None,
    tool: str | None = None,
    require_tool: bool = False,
    production_override: bool = False,
) -> PreflightDecision:
    """Evaluate whether `action` may run against `targets` under `record`.

    `action` is one of scope.ACTIONS. Source-code and filesystem scans do not
    take targets; they still pass through here for record/profile checks and to
    confirm the scan is not aimed at this toolkit's own repository.
    """
    checks: list[Check] = []
    parsed: list[Target] = []
    notes: list[str] = []

    def add(name: str, ok: bool, detail: str, blocking: bool = True) -> None:
        checks.append(Check(name, ok, detail, blocking))

    # 1. Record validity and expiry ---------------------------------
    from .scope import validate_record

    ok, problems = validate_record(record)
    add(
        "scope_record_valid",
        ok,
        "record is current and internally consistent" if ok else "; ".join(problems),
    )

    # 2. Requested action must be granted ----------------------------
    add(
        f"action_granted:{action}",
        record.granted(action),
        f"{action} is {'granted' if record.granted(action) else 'NOT granted'} by the record",
    )

    # 3. Profile ceilings --------------------------------------------
    if record.rps > MAX_RPS[record.profile]:
        add("rate_within_profile", False, f"{record.rps}/s > {MAX_RPS[record.profile]}/s")
    else:
        add("rate_within_profile", True, f"{record.rps}/s within profile ceiling")
    if record.concurrency > MAX_CONCURRENCY[record.profile]:
        add(
            "concurrency_within_profile",
            False,
            f"{record.concurrency} > {MAX_CONCURRENCY[record.profile]}",
        )
    else:
        add("concurrency_within_profile", True, f"{record.concurrency} within ceiling")

    # 4. Production read-only by default ------------------------------
    if record.profile == "production":
        if action == "destructive":
            add("production_readonly", False, "destructive actions are never allowed in production")
        elif action == "active_intrusive":
            add(
                "production_readonly",
                bool(record.data.get("intrusive_approved")) and production_override,
                "production intrusive testing needs intrusive_approved and an explicit override flag",
            )
        elif action == "active_nondestructive":
            # Two independent gates: the record must carry written approval, and
            # the operator must re-confirm per run. Neither implies the other.
            record_ok = bool(record.data.get("production_active_approved"))
            add(
                "production_readonly",
                record_ok and production_override,
                "production active testing needs production_active_approved in the record "
                f"({'present' if record_ok else 'missing'}) and the per-run override flag "
                f"({'given' if production_override else 'missing'})",
            )
            notes.append(
                "production: non-destructive active tests only; stop on any unexpected "
                "error, latency or error-rate change"
            )
        else:
            add("production_readonly", True, "passive checks only", blocking=False)

    # 5. Targets -----------------------------------------------------
    if targets:
        allowed_hosts = record.allowed_hosts()
        prefixes = record.allowed_url_prefixes()
        for raw in targets:
            try:
                target = parse_target(raw)
            except SafetyRefusal as exc:
                add("target_parse", False, f"{raw}: {exc}")
                continue
            parsed.append(target)

            if target.host not in allowed_hosts:
                add(
                    f"target_in_scope:{target.host}",
                    False,
                    f"{target.host} is not listed in the scope record",
                )
                continue
            add(f"target_in_scope:{target.host}", True, "host listed in scope record")

            private, why = _resolves_to_private(target.host)
            if target.host in allowed_hosts and not private:
                # Explicitly named in the scope record: still require a human-approved
                # record, but do not hard-block; record it as an auditable note.
                add(f"target_private:{target.host}", True, f"explicitly scoped; {why}", blocking=False)
            else:
                add(f"target_private:{target.host}", private, why)

            if prefixes and record.profile != "local":
                matched = any(
                    (target.scheme + "://" + target.host + (":" + str(target.port) if target.port else "")).rstrip("/")
                    .startswith(p.rstrip("/"))
                    for p in prefixes
                )
                if not matched:
                    add(
                        f"target_url_prefix:{target.host}",
                        False,
                        "target is outside the approved base_url prefixes",
                    )

        if len(parsed) > 5:
            add("target_count", False, f"{len(parsed)} targets is more than a review-sized assessment")
        else:
            add("target_count", True, f"{len(parsed)} target(s)")
    else:
        notes.append("no network targets requested (source/filesystem scan)")

    # 6. Local-lab-only intrusive/destructive -------------------------
    if action in ("active_intrusive", "destructive") and record.profile != "local":
        add(
            "aggressive_tests_local_only",
            False,
            f"{action} is only permitted in the local isolated lab",
        )
    elif action in ("active_intrusive", "destructive"):
        add("aggressive_tests_local_only", True, "local isolated lab")

    # 7. Tool presence -----------------------------------------------
    if tool:
        path = shutil.which(tool)
        if path:
            add(f"tool_present:{tool}", True, path)
        elif require_tool:
            add(f"tool_present:{tool}", False, f"{tool} not found on PATH")
        else:
            add(f"tool_present:{tool}", False, f"{tool} not on PATH (optional)", blocking=False)

    # 8. Never scan this standards repository -------------------------------
    # A scope record that authorises testing the toolkit's own repository is a
    # mistake: this repository must be exercised with the local fixture suite,
    # never with live scans.
    repo_field = str(record.data.get("repository", ""))
    if TOOLKIT_REPO_SENTINEL in repo_field:
        add(
            "not_toolkit_repo",
            False,
            "scope record authorises testing the standards repository itself; "
            "use the fixture validation suite instead (toolkit/validate.py)",
        )

    allowed = not [c for c in checks if not c.ok and c.blocking]
    return PreflightDecision(
        allowed=allowed,
        assessment_id=record.assessment_id,
        action=action,
        checks=checks,
        targets=parsed,
        notes=notes,
    )
