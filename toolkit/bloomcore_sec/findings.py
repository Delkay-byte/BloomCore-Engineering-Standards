"""The common finding format and normalisers for each supported tool.

Design rules taken from the task:

* One schema for every tool and agent (section 10).
* A tool match is never automatically a confirmed vulnerability.
  Normalisers set `status` to `likely` and `confidence` conservatively; only a
  human (or a documented verification step) promotes to `confirmed`.
* Never invent values. Fields that a tool does not supply stay None/empty and
  the normaliser records what it did supply in `source`.

Severity uses a five-level scale. CVSS may accompany it but never replaces
business impact.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from . import FINDING_SCHEMA
from .errors import UsageError

SEVERITIES = ("critical", "high", "medium", "low", "info")

# Statuses: the distinction the task demands between evidence classes.
STATUSES = (
    "confirmed",       # reproduced, root cause understood
    "likely",          # credible, needs validation
    "informational",   # observation, no direct vulnerability
    "false_positive",  # investigated and disproved
    "accepted_risk",   # owner decision, with expiry
    "not_tested",      # in scope but not executed
    "unable_to_verify",  # attempted, blocked
)

CATEGORIES = (
    "authentication",
    "authorization",
    "tenant_isolation",
    "session_management",
    "input_validation",
    "injection",
    "business_logic",
    "financial_integrity",
    "data_protection",
    "privacy",
    "cryptography",
    "configuration",
    "dependency",
    "container",
    "infrastructure",
    "secret_exposure",
    "logging_monitoring",
    "error_handling",
    "api",
    "supply_chain",
    "other",
)

REQUIRED = (
    "id",
    "title",
    "application",
    "component",
    "category",
    "severity",
    "status",
    "confidence",
    "description",
)

SEVERITY_ALIASES = {
    "critical": "critical",
    "blocker": "critical",
    "high": "high",
    "error": "high",
    "medium": "medium",
    "moderate": "medium",
    "warning": "medium",
    "warn": "medium",
    "low": "low",
    "note": "low",
    "info": "info",
    "informational": "info",
    "unknown": "info",
    "undefined": "info",
}

# A tool's own notion of confidence, mapped conservatively.
CONFIDENCE_ALIASES = {
    "certain": "high",
    "firm": "high",
    "high": "high",
    "tentative": "low",
    "low": "low",
    "medium": "medium",
    "moderate": "medium",
}


def normalize_severity(value: str | None) -> str:
    if not value:
        return "info"
    # ZAP and other tools write values like "Medium (High)" or "High (Medium)".
    key = str(value).strip().lower().split(" (")[0].strip()
    return SEVERITY_ALIASES.get(key, "info")


def normalize_confidence(value: str | None, default: str = "medium") -> str:
    if not value:
        return default
    return CONFIDENCE_ALIASES.get(str(value).strip().lower(), default)


def fingerprint(*parts: str) -> str:
    raw = "|".join(str(p).strip().lower() for p in parts if p)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


@dataclass
class Finding:
    id: str
    title: str
    application: str
    component: str
    category: str
    severity: str
    status: str = "likely"
    confidence: str = "medium"
    description: str = ""
    # Optional / populated by verification
    endpoint: str | None = None
    file: str | None = None
    line: int | None = None
    configuration: str | None = None
    exploitability: str | None = None
    business_impact: str | None = None
    preconditions: list[str] = field(default_factory=list)
    reproduction: list[str] = field(default_factory=list)
    evidence: list[dict] = field(default_factory=list)
    tool: str | None = None
    tool_version: str | None = None
    discovered: str | None = None
    standard_refs: list[str] = field(default_factory=list)
    cwe: list[str] = field(default_factory=list)
    cve: list[str] = field(default_factory=list)
    cvss: float | None = None
    root_cause: str | None = None
    remediation: str | None = None
    regression_test: str | None = None
    retest_result: str | None = None
    owner: str | None = None
    accepted_risk_expiry: str | None = None
    source: dict = field(default_factory=dict)
    fingerprint: str = ""

    def __post_init__(self) -> None:
        self.severity = normalize_severity(self.severity)
        self.confidence = normalize_confidence(self.confidence)
        if not self.fingerprint:
            self.fingerprint = fingerprint(
                self.application,
                self.component or "",
                self.endpoint or "",
                self.file or "",
                self.title,
            )
        if not self.discovered:
            self.discovered = datetime.now(timezone.utc).date().isoformat()

    def to_dict(self) -> dict:
        return {
            "schema": FINDING_SCHEMA,
            "id": self.id,
            "title": self.title,
            "application": self.application,
            "component": self.component,
            "endpoint": self.endpoint,
            "file": self.file,
            "line": self.line,
            "configuration": self.configuration,
            "category": self.category,
            "severity": self.severity,
            "status": self.status,
            "confidence": self.confidence,
            "exploitability": self.exploitability,
            "business_impact": self.business_impact,
            "description": self.description,
            "preconditions": self.preconditions,
            "reproduction": self.reproduction,
            "evidence": self.evidence,
            "tool": self.tool,
            "tool_version": self.tool_version,
            "discovered": self.discovered,
            "standard_refs": self.standard_refs,
            "cwe": self.cwe,
            "cve": self.cve,
            "cvss": self.cvss,
            "root_cause": self.root_cause,
            "remediation": self.remediation,
            "regression_test": self.regression_test,
            "retest_result": self.retest_result,
            "owner": self.owner,
            "accepted_risk_expiry": self.accepted_risk_expiry,
            "source": self.source,
            "fingerprint": self.fingerprint,
        }


def validate(finding: dict) -> list[str]:
    """Return a list of problems; empty means valid."""
    problems: list[str] = []
    for key in REQUIRED:
        if not finding.get(key):
            problems.append(f"missing required field: {key}")
    if finding.get("severity") not in SEVERITIES:
        problems.append(f"severity must be one of {SEVERITIES}")
    if finding.get("status") not in STATUSES:
        problems.append(f"status must be one of {STATUSES}")
    if finding.get("category") not in CATEGORIES:
        problems.append(f"category must be one of {CATEGORIES}")
    if finding.get("confidence") not in ("low", "medium", "high"):
        problems.append("confidence must be low, medium or high")
    if finding.get("status") == "accepted_risk" and not finding.get("accepted_risk_expiry"):
        problems.append("accepted_risk needs an accepted_risk_expiry")
    if finding.get("status") == "confirmed" and not finding.get("reproduction"):
        problems.append("confirmed findings need reproduction steps")
    return problems


# ---------------------------------------------------------------------------
# Normalisers. Each takes the parsed tool output plus assessment context.
# ---------------------------------------------------------------------------


def _text(value) -> str:
    if value is None:
        return ""
    return str(value)


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise UsageError(f"{path}: invalid JSON: {exc}") from exc


def _iter_jsonl(path: Path):
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            yield json.loads(line)
        except json.JSONDecodeError as exc:
            raise UsageError(f"{path}:{lineno}: invalid JSON line: {exc}") from exc


def _list_of(value, path: Path, what: str) -> list:
    """Coerce a tool's array field, refusing a wrong shape with a clear error.

    A tool output whose shape drifted (or a corrupted file) must produce a
    UsageError, not an AttributeError deep in a normaliser.
    """
    if value is None:
        return []
    if not isinstance(value, list):
        raise UsageError(
            f"{path}: expected {what} to be a list, got {type(value).__name__}"
        )
    return value


def from_semgrep(path: Path, application: str, tool_version: str | None = None) -> list[Finding]:
    data = _read_json(path)
    results = _list_of(data.get("results") if isinstance(data, dict) else None, path, "results")
    out: list[Finding] = []
    for idx, item in enumerate(results, 1):
        if not isinstance(item, dict):
            raise UsageError(f"{path}: results[{idx}] is not an object")
        extra = item.get("extra", {}) or {}
        meta = extra.get("metadata", {}) or {}
        check_id = _text(item.get("check_id"))
        out.append(
            Finding(
                id=f"SEMGREP-{idx:04d}",
                title=_text(meta.get("message") or check_id).split("\n")[0][:180],
                application=application,
                component=_text(item.get("path")),
                category="injection" if "injection" in _text(meta.get("category")).lower() else "input_validation",
                severity=normalize_severity(extra.get("severity")),
                status="likely",
                confidence=normalize_confidence(meta.get("confidence"), "medium"),
                description=_text(extra.get("message")),
                file=_text(item.get("path")),
                line=(item.get("start") or {}).get("line"),
                tool="semgrep",
                tool_version=tool_version,
                cwe=[_text(c) for c in meta.get("cwe", []) or []],
                standard_refs=[_text(r) for r in meta.get("references", []) or []][:3],
                remediation=_text(meta.get("remediation")),
                source={"check_id": check_id, "rule": meta.get("id")},
            )
        )
    return out


def from_trivy(path: Path, application: str, tool_version: str | None = None) -> list[Finding]:
    data = _read_json(path)
    out: list[Finding] = []
    counter = 0
    results = _list_of(data.get("Results") if isinstance(data, dict) else None, path, "Results")
    for result in results:
        target = _text(result.get("Target"))
        kind = _text(result.get("Class") or result.get("Type"))
        for vuln in result.get("Vulnerabilities", []) or []:
            counter += 1
            out.append(
                Finding(
                    id=f"TRIVY-{counter:04d}",
                    title=f"{_text(vuln.get('VulnerabilityID'))} in {_text(vuln.get('PkgName'))}",
                    application=application,
                    component=target,
                    category="dependency" if kind.lower() in ("", "os-pkgs", "lang-pkgs") else "container",
                    severity=normalize_severity(vuln.get("Severity")),
                    description=_text(vuln.get("Title") or vuln.get("Description")),
                    file=target,
                    cve=[_text(vuln.get("VulnerabilityID"))],
                    remediation=(
                        f"Upgrade {_text(vuln.get('PkgName'))} to "
                        f"{_text(vuln.get('FixedVersion')) or 'a fixed release'}"
                    ),
                    tool="trivy",
                    tool_version=tool_version,
                    source={
                        "installed_version": vuln.get("InstalledVersion"),
                        "fixed_version": vuln.get("FixedVersion"),
                    },
                )
            )
        for misconf in result.get("Misconfigurations", []) or []:
            counter += 1
            out.append(
                Finding(
                    id=f"TRIVY-{counter:04d}",
                    title=_text(misconf.get("Title") or misconf.get("ID")),
                    application=application,
                    component=target,
                    category="configuration",
                    severity=normalize_severity(misconf.get("Severity")),
                    description=_text(misconf.get("Description")),
                    file=_text(misconf.get("CauseMetadata", {}).get("Resource") or target),
                    remediation=_text(misconf.get("Resolution")),
                    tool="trivy",
                    tool_version=tool_version,
                    source={"check_id": misconf.get("ID"), "status": misconf.get("Status")},
                )
            )
        for secret in result.get("Secrets", []) or []:
            counter += 1
            # Never copy the secret value into the finding. Trivy records match
            # metadata; we keep the rule and location only.
            out.append(
                Finding(
                    id=f"TRIVY-{counter:04d}",
                    title=f"Possible secret: {_text(secret.get('Title') or secret.get('RuleID'))}",
                    application=application,
                    component=target,
                    category="secret_exposure",
                    severity=normalize_severity(secret.get("Severity")),
                    status="likely",
                    description="A secret-scanner rule matched. Value withheld deliberately.",
                    file=_text(secret.get("Target") or target),
                    line=secret.get("StartLine"),
                    tool="trivy",
                    tool_version=tool_version,
                    source={"rule_id": secret.get("RuleID"), "redacted": True},
                )
            )
    return out


def from_nuclei(path: Path, application: str, tool_version: str | None = None) -> list[Finding]:
    out: list[Finding] = []
    for idx, item in enumerate(_iter_jsonl(path), 1):
        info = item.get("info", {}) or {}
        classification = info.get("classification", {}) or {}
        out.append(
            Finding(
                id=f"NUCLEI-{idx:04d}",
                title=_text(info.get("name") or item.get("template-id")),
                application=application,
                component=_text(item.get("host") or item.get("matched-at")),
                endpoint=_text(item.get("matched-at") or item.get("host")),
                category="configuration",
                severity=normalize_severity(info.get("severity")),
                status="likely",
                confidence="medium",
                description=_text(info.get("description")),
                tool="nuclei",
                tool_version=tool_version,
                cve=[_text(c) for c in classification.get("cve-id", []) or []],
                cwe=[_text(c) for c in classification.get("cwe-id", []) or []],
                standard_refs=[_text(r) for r in info.get("reference", []) or []][:3],
                source={"template_id": item.get("template-id"), "matcher": item.get("matcher-name")},
            )
        )
    return out


def from_zap(path: Path, application: str, tool_version: str | None = None) -> list[Finding]:
    data = _read_json(path)
    # ZAP JSON reports put alerts either at top level (report) or in site[].
    alerts = []
    if isinstance(data, dict):
        if isinstance(data.get("alerts"), list):
            alerts = data["alerts"]
        for site in _list_of(data.get("site"), path, "site"):
            if not isinstance(site, dict):
                raise UsageError(f"{path}: site entry is not an object")
            alerts.extend(_list_of(site.get("alerts"), path, "site.alerts"))
    out: list[Finding] = []
    for idx, alert in enumerate(alerts, 1):
        risk = _text(alert.get("riskdesc") or alert.get("risk"))
        instances = alert.get("instances", []) or []
        location = _text(alert.get("url")) or _text(
            (instances[0] or {}).get("uri") if instances else ""
        ) or "<alert has no URL in report>"
        out.append(
            Finding(
                id=f"ZAP-{idx:04d}",
                title=_text(alert.get("name") or alert.get("alert")),
                application=application,
                component=location,
                endpoint=location,
                category="configuration",
                severity=normalize_severity(risk),
                status="likely",
                confidence=normalize_confidence(alert.get("confidence"), "low"),
                description=_text(alert.get("desc")),
                remediation=_text(alert.get("solution")),
                tool="zap",
                tool_version=tool_version,
                standard_refs=[_text(alert.get("reference"))][:1],
                cwe=[_text(alert.get("cweid"))] if alert.get("cweid") else [],
                source={"plugin_id": alert.get("pluginid"), "instances": len(alert.get("instances", []) or [])},
            )
        )
    return out


def from_gitleaks(path: Path, application: str, tool_version: str | None = None) -> list[Finding]:
    data = _read_json(path)
    items = data if isinstance(data, list) else _list_of(
        data.get("findings") if isinstance(data, dict) else None, path, "findings")
    out: list[Finding] = []
    for idx, item in enumerate(items or [], 1):
        out.append(
            Finding(
                id=f"GITLEAKS-{idx:04d}",
                title=f"Possible secret: {_text(item.get('RuleID'))}",
                application=application,
                component=_text(item.get("File")),
                category="secret_exposure",
                severity="high",
                status="likely",
                confidence="high",
                description="A secret-scanner rule matched. Value withheld deliberately.",
                file=_text(item.get("File")),
                line=item.get("StartLine"),
                tool="gitleaks",
                tool_version=tool_version,
                source={"rule_id": item.get("RuleID"), "commit": item.get("Commit"), "redacted": True},
            )
        )
    return out


NORMALIZERS = {
    "semgrep": from_semgrep,
    "trivy": from_trivy,
    "nuclei": from_nuclei,
    "zap": from_zap,
    "gitleaks": from_gitleaks,
}


def normalise(tool: str, path: str | Path, application: str, tool_version: str | None = None) -> list[Finding]:
    if tool not in NORMALIZERS:
        raise UsageError(f"no normaliser for tool {tool!r}; known: {sorted(NORMALIZERS)}")
    target = Path(path)
    if not target.is_file():
        raise UsageError(f"tool output not found: {target}")
    return NORMALIZERS[tool](target, application, tool_version)


def dedupe(findings: list[Finding]) -> tuple[list[Finding], int]:
    """Collapse duplicate fingerprints, keeping the highest severity/status rank."""
    severity_rank = {s: i for i, s in enumerate(reversed(SEVERITIES))}
    status_rank = {"confirmed": 5, "likely": 4, "accepted_risk": 3, "informational": 2,
                   "unable_to_verify": 1, "not_tested": 0, "false_positive": -1}
    kept: dict[str, Finding] = {}
    for finding in findings:
        existing = kept.get(finding.fingerprint)
        if existing is None:
            kept[finding.fingerprint] = finding
            continue
        if severity_rank.get(finding.severity, 0) > severity_rank.get(existing.severity, 0) or (
            severity_rank.get(finding.severity, 0) == severity_rank.get(existing.severity, 0)
            and status_rank.get(finding.status, 0) > status_rank.get(existing.status, 0)
        ):
            kept[finding.fingerprint] = finding
    return list(kept.values()), len(findings) - len(kept)


def gate(findings: list[Finding], threshold: str = "high") -> tuple[bool, list[Finding]]:
    """Return (passed, blocking findings). Excludes non-actionable statuses."""
    if threshold not in SEVERITIES:
        raise UsageError(f"gate threshold must be one of {SEVERITIES}")
    order = {s: i for i, s in enumerate(SEVERITIES)}
    limit = order[threshold]
    ignored = {"false_positive", "accepted_risk", "not_tested", "informational"}
    blocking = [
        f for f in findings
        if f.status not in ignored and order[f.severity] <= limit
    ]
    return (not blocking), blocking


def load_findings(path: str | Path) -> list[dict]:
    target = Path(path)
    if not target.is_file():
        raise UsageError(f"findings file not found: {target}")
    data = _read_json(target)
    if isinstance(data, dict):
        data = data.get("findings", [])
    if not isinstance(data, list):
        raise UsageError("findings file must contain a list or {'findings': [...]}")
    return data
