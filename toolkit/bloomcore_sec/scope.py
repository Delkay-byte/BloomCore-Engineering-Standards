"""Scope and authorisation record handling.

Every assessment must begin with a written scope record (task section 8). This
module loads, validates and answers questions about that record. It does not
run anything.

A scope record is JSON by default (zero dependencies). YAML is accepted only
when PyYAML is installed; the loader says so explicitly instead of guessing.

The record is deliberately strict: unknown top-level keys are rejected so a
typo cannot silently disable a safety control.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import SCOPE_SCHEMA
from .errors import UsageError

PROFILES = ("local", "staging", "production")

# Actions a scope record may grant. Anything not granted is denied.
ACTIONS = (
    "passive",
    "active_nondestructive",
    "active_intrusive",
    "destructive",
)

MAX_RPS = {"local": 50, "staging": 20, "production": 5}
MAX_CONCURRENCY = {"local": 16, "staging": 8, "production": 2}

REQUIRED_FIELDS = (
    "schema",
    "assessment_id",
    "application",
    "profile",
    "environments",
    "authorised_actions",
    "authoriser",
    "operator",
    "expires",
)

TOP_LEVEL_FIELDS = set(REQUIRED_FIELDS) | {
    "repository",
    "commit",
    "branch",
    "prohibited",
    "test_accounts",
    "rate_limits",
    "window",
    "data_handling",
    "emergency_stop",
    "intrusive_approved",
    "production_active_approved",
    "notes",
}


def _now() -> datetime:
    return datetime.now(timezone.utc)


def parse_timestamp(value: str | None) -> datetime | None:
    """Parse an ISO-8601 timestamp, accepting a trailing 'Z'."""
    if not value:
        return None
    text = str(value).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise UsageError(f"invalid ISO-8601 timestamp: {value!r}") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def load_document(path: str | os.PathLike) -> dict:
    """Load a JSON or YAML document, failing with a clear message."""
    target = Path(path)
    if not target.is_file():
        raise UsageError(f"scope record not found: {target}")
    raw = target.read_text(encoding="utf-8")
    suffix = target.suffix.lower()
    if suffix in (".json", ""):
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise UsageError(f"{target}: invalid JSON: {exc}") from exc
    elif suffix in (".yaml", ".yml"):
        try:
            import yaml  # type: ignore[import-not-found]
        except ImportError as exc:  # pragma: no cover - depends on host
            raise UsageError(
                f"{target}: YAML scope records need PyYAML. Use JSON, or install "
                "PyYAML explicitly."
            ) from exc
        data = yaml.safe_load(raw)
    else:
        raise UsageError(f"{target}: expected .json, .yaml or .yml")
    if not isinstance(data, dict):
        raise UsageError(f"{target}: top level must be a mapping")
    return data


class ScopeRecord:
    """A validated authorisation record."""

    def __init__(self, data: dict, source: str = "<memory>"):
        self.source = source
        self.data = data
        self._validate()

    # -- validation -----------------------------------------------------

    def _validate(self) -> None:
        missing = [f for f in REQUIRED_FIELDS if f not in self.data]
        if missing:
            raise UsageError(f"scope record missing required fields: {', '.join(missing)}")

        unknown = set(self.data) - TOP_LEVEL_FIELDS
        if unknown:
            raise UsageError(
                "scope record has unknown fields (a typo could disable a safety "
                f"control): {', '.join(sorted(unknown))}"
            )

        if self.data["schema"] != SCOPE_SCHEMA:
            raise UsageError(
                f"scope schema must be {SCOPE_SCHEMA!r}, got {self.data['schema']!r}"
            )

        if self.profile not in PROFILES:
            raise UsageError(
                f"profile must be one of {PROFILES}, got {self.profile!r}"
            )

        if not isinstance(self.data["environments"], list) or not self.data["environments"]:
            raise UsageError("environments must be a non-empty list")

        for env in self.data["environments"]:
            if not isinstance(env, dict):
                raise UsageError("each environment must be an object")
            if "id" not in env or "profile" not in env:
                raise UsageError("each environment needs 'id' and 'profile'")
            if env["profile"] not in PROFILES:
                raise UsageError(f"environment {env['id']}: invalid profile")
            if not env.get("hosts") and not env.get("base_urls"):
                raise UsageError(
                    f"environment {env['id']}: need at least one host or base_url"
                )

        actions = self.data["authorised_actions"]
        if not isinstance(actions, dict):
            raise UsageError("authorised_actions must be an object")
        for key in actions:
            if key not in ACTIONS:
                raise UsageError(
                    f"authorised_actions has unknown key {key!r}; allowed: {ACTIONS}"
                )
        for key in ACTIONS:
            actions.setdefault(key, False)
            if not isinstance(actions[key], bool):
                raise UsageError(f"authorised_actions.{key} must be true/false")

        for field in ("authoriser", "operator"):
            value = self.data[field]
            if isinstance(value, str):
                if not value.strip():
                    raise UsageError(f"{field} must not be empty")
            elif isinstance(value, dict):
                if not str(value.get("name", "")).strip():
                    raise UsageError(f"{field}.name must not be empty")
            else:
                raise UsageError(f"{field} must be a string or object")

        self.expires_at = parse_timestamp(self.data["expires"])
        if self.expires_at is None:
            raise UsageError("expires is required")

        self.window_start = None
        self.window_end = None
        window = self.data.get("window")
        if window:
            if not isinstance(window, dict):
                raise UsageError("window must be an object with start/end")
            self.window_start = parse_timestamp(window.get("start"))
            self.window_end = parse_timestamp(window.get("end"))
            if self.window_start and self.window_end:
                if self.window_end <= self.window_start:
                    raise UsageError("window.end must be after window.start")

        limits = self.data.get("rate_limits") or {}
        if limits and not isinstance(limits, dict):
            raise UsageError("rate_limits must be an object")
        self.rps = int(limits.get("requests_per_second", 1))
        self.concurrency = int(limits.get("concurrency", 1))
        self.max_duration_minutes = int(limits.get("max_duration_minutes", 30))
        if self.rps < 1 or self.concurrency < 1:
            raise UsageError("rate_limits values must be positive integers")

    # -- accessors ------------------------------------------------------

    @property
    def profile(self) -> str:
        return str(self.data["profile"])

    @property
    def assessment_id(self) -> str:
        return str(self.data["assessment_id"])

    @property
    def application(self) -> str:
        return str(self.data["application"])

    @property
    def emergency_stop(self) -> str:
        return str(self.data.get("emergency_stop", "STOP"))

    def granted(self, action: str) -> bool:
        return bool(self.data["authorised_actions"].get(action, False))

    def refresh(self) -> None:
        """Re-derive cached values after a deliberate in-memory edit.

        ScopeRecord caches expiry, window and limits during validation. Callers
        that mutate `data` (tests, tooling) must call this so the checks and the
        cached values cannot disagree.
        """
        self._validate()

    def allowed_hosts(self) -> set[str]:
        hosts: set[str] = set()
        for env in self.data["environments"]:
            for host in env.get("hosts", []) or []:
                hosts.add(str(host).lower())
            for url in env.get("base_urls", []) or []:
                host = _host_of(str(url))
                if host:
                    hosts.add(host)
        return hosts

    def allowed_url_prefixes(self) -> list[str]:
        prefixes: list[str] = []
        for env in self.data["environments"]:
            for url in env.get("base_urls", []) or []:
                prefixes.append(str(url).rstrip("/") + "/")
        return prefixes

    def environment_for_host(self, host: str) -> dict | None:
        host = host.lower()
        for env in self.data["environments"]:
            env_hosts = {str(h).lower() for h in env.get("hosts", []) or []}
            env_hosts |= {_host_of(str(u)) for u in env.get("base_urls", []) or []}
            env_hosts.discard("")
            if host in env_hosts:
                return env
        return None


def _host_of(url: str) -> str:
    from urllib.parse import urlparse

    parsed = urlparse(url if "://" in url else f"http://{url}")
    return (parsed.hostname or "").lower()


def load(path: str | os.PathLike) -> ScopeRecord:
    return ScopeRecord(load_document(path), source=str(path))


def validate_record(record: "ScopeRecord", now: datetime | None = None) -> tuple[bool, list[str]]:
    """Validate an already-constructed record (expiry, window, ceilings, profile)."""
    problems: list[str] = []
    now = now or _now()
    if now > record.expires_at:
        problems.append(
            f"scope expired on {record.expires_at.isoformat()} (now {now.isoformat()})"
        )
    if record.window_start or record.window_end:
        if record.window_start and now < record.window_start:
            problems.append(f"testing window has not opened ({record.window_start.isoformat()})")
        if record.window_end and now > record.window_end:
            problems.append(f"testing window has closed ({record.window_end.isoformat()})")

    ceiling = MAX_RPS[record.profile]
    if record.rps > ceiling:
        problems.append(
            f"rate limit {record.rps}/s exceeds the {record.profile} ceiling of {ceiling}/s"
        )
    ceiling_c = MAX_CONCURRENCY[record.profile]
    if record.concurrency > ceiling_c:
        problems.append(
            f"concurrency {record.concurrency} exceeds the {record.profile} ceiling of {ceiling_c}"
        )

    if record.profile == "production":
        if record.granted("destructive"):
            problems.append("production profile may never grant destructive actions")
        if record.granted("active_intrusive") and not record.data.get("intrusive_approved"):
            problems.append(
                "production intrusive testing needs intrusive_approved: true and "
                "per-category written approval"
            )
        if record.granted("active_nondestructive") and not record.data.get(
            "production_active_approved"
        ):
            problems.append(
                "production active testing needs production_active_approved: true"
            )
    if record.profile == "staging":
        if record.granted("destructive"):
            problems.append(
                "staging may not grant destructive actions; use the local lab instead"
            )
        if record.granted("active_intrusive") and not record.data.get("intrusive_approved"):
            problems.append(
                "staging intrusive testing needs intrusive_approved: true"
            )

    return (not problems), problems


def validate_file(path: str | os.PathLike, now: datetime | None = None) -> tuple[bool, list[str]]:
    """Validate a record file and return (ok, problems). Never raises on scope issues."""
    try:
        record = load(path)
    except UsageError as exc:
        return False, [str(exc)]
    return validate_record(record, now)


def blank_record(application: str = "ExampleApp", profile: str = "local") -> dict:
    """Return a starter record for humans to copy and complete."""
    now = _now()
    return {
        "schema": SCOPE_SCHEMA,
        "assessment_id": f"BC-SAT-{now:%Y}-001",
        "application": application,
        "repository": "https://github.com/Delkay-byte/example-app",
        "commit": "0000000",
        "branch": "main",
        "profile": profile,
        "environments": [
            {
                "id": "local-lab",
                "profile": profile,
                "base_urls": ["http://127.0.0.1:8080"],
                "hosts": ["127.0.0.1"],
            }
        ],
        "authorised_actions": {
            "passive": True,
            "active_nondestructive": True,
            "active_intrusive": False,
            "destructive": False,
        },
        "prohibited": ["denial_of_service", "credential_stuffing", "data_deletion"],
        "test_accounts": [
            {"role": "customer", "username_ref": "env:BC_TEST_USER"}
        ],
        "rate_limits": {"requests_per_second": 5, "concurrency": 2, "max_duration_minutes": 30},
        "window": {
            "start": (now - timedelta(hours=1)).replace(microsecond=0).isoformat(),
            "end": (now + timedelta(hours=4)).replace(microsecond=0).isoformat(),
        },
        "authoriser": {"name": "TODO: name the authorising person", "approval_ref": "TODO"},
        "operator": {"name": "TODO: assessment operator"},
        "expires": (now + timedelta(days=7)).replace(microsecond=0).isoformat(),
        "data_handling": "synthetic_only",
        "emergency_stop": "STOP",
    }
