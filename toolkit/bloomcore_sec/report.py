"""Report generation from findings plus a coverage record.

Two hard rules from the task:

* never fabricate results, coverage percentages or scores;
* an AI-assisted internal assessment is never described as an independent
  penetration test or certification.

Therefore this module only renders what the caller supplies. A coverage figure
is computed only from counts that were actually recorded, and the template says
"not measured" rather than guessing. Every report carries the same disclaimer
block, which is not configurable.
"""

from __future__ import annotations

import html
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .errors import UsageError
from .findings import SEVERITIES, gate, validate

DISCLAIMER = (
    "This report records an AI-assisted internal security assessment performed by "
    "BloomCore. It is not an independent professional penetration test, not a "
    "certification, and not evidence of compliance with any external standard. "
    "Findings marked 'likely' have not been reproduced. Absence of a finding is not "
    "evidence of absence of a vulnerability."
)

LIMITATIONS = (
    "Coverage reflects only what the recorded steps actually exercised. Checks not "
    "listed as tested were not performed. Tool output can contain false positives "
    "and false negatives. No live application was connected to while producing the "
    "shared toolkit."
)


def _counts(findings: list[dict]) -> dict:
    by_sev = Counter(f.get("severity") for f in findings)
    by_status = Counter(f.get("status") for f in findings)
    return {
        "total": len(findings),
        "by_severity": {s: by_sev.get(s, 0) for s in SEVERITIES},
        "by_status": dict(by_status),
    }


def summarise(findings: list[dict], threshold: str = "high") -> dict:
    for finding in findings:
        problems = validate(finding)
        if problems:
            raise UsageError(
                f"finding {finding.get('id', '<no id>')} is invalid: {'; '.join(problems)}"
            )
    passed, blocking = gate(_as_objects(findings), threshold)
    counts = _counts(findings)
    return {
        **counts,
        "gate": {"threshold": threshold, "passed": passed, "blocking": len(blocking)},
        "open_findings": sum(
            1 for f in findings if f.get("status") in ("confirmed", "likely")
        ),
        "unverified": sum(1 for f in findings if f.get("status") in ("unable_to_verify", "not_tested")),
    }


class _Simple:
    """Adapter so findings.gate() can take plain dicts."""

    def __init__(self, data: dict):
        self.severity = data.get("severity", "info")
        self.status = data.get("status", "likely")


def _as_objects(findings: list[dict]) -> list[_Simple]:
    return [_Simple(f) for f in findings]


def build(
    *,
    application: str,
    assessment_id: str,
    record_path: str | None,
    environment: str,
    tools: list[dict],
    findings: list[dict],
    coverage: dict | None = None,
    not_tested: list[str] | None = None,
    remediation: list[dict] | None = None,
    threshold: str = "high",
) -> dict:
    return {
        "schema": "bloomcore-report/v1",
        "toolkit_version": __version__,
        "generated": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "application": application,
        "assessment_id": assessment_id,
        "scope_record": record_path,
        "environment": environment,
        "tools": tools,
        "summary": summarise(findings, threshold),
        "coverage": coverage or {"note": "not measured"},
        "findings": findings,
        "not_tested": not_tested or [],
        "remediation_plan": remediation or [],
        "disclaimer": DISCLAIMER,
        "limitations": LIMITATIONS,
    }


def _escape(value) -> str:
    if value is None:
        return ""
    text = str(value)
    # Defensive: never let a scanner payload break the report markup.
    return html.escape(text, quote=True)


def to_markdown(report: dict) -> str:
    s = report["summary"]
    lines: list[str] = []
    add = lines.append

    add(f"# Security assessment report — {report['application']}")
    add("")
    add(f"**Assessment ID:** {report['assessment_id']}  ")
    add(f"**Generated:** {report['generated']}  ")
    add(f"**Environment:** {report['environment']}  ")
    add(f"**Scope record:** {report.get('scope_record') or 'not recorded'}  ")
    add(f"**Toolkit version:** {report['toolkit_version']}")
    add("")
    add(f"> {report['disclaimer']}")
    add("")
    add("## Summary")
    add("")
    add(f"- Total findings: **{s['total']}**")
    for sev in SEVERITIES:
        add(f"- {sev.capitalize()}: {s['by_severity'][sev]}")
    add(f"- Open (confirmed + likely): {s['open_findings']}")
    add(f"- Unable to verify / not tested: {s['unverified']}")
    gate_info = s["gate"]
    add(
        f"- Quality gate ({gate_info['threshold']}): "
        f"**{'passed' if gate_info['passed'] else 'failed'}** "
        f"({gate_info['blocking']} blocking finding(s))"
    )
    add("")
    add("## Tool execution")
    add("")
    if report["tools"]:
        add("| Tool | Version | Action | Result |")
        add("|---|---|---|---|")
        for tool in report["tools"]:
            add(
                f"| {_escape(tool.get('name'))} | {_escape(tool.get('version'))} | "
                f"{_escape(tool.get('action'))} | {_escape(tool.get('result'))} |"
            )
    else:
        add("No tool executions were recorded.")
    add("")
    add("## Coverage")
    add("")
    coverage = report.get("coverage") or {}
    if not coverage or coverage.get("note") == "not measured":
        add("Coverage was not measured for this report.")
    else:
        for key, value in coverage.items():
            add(f"- {key}: {value}")
    add("")
    add("## Findings")
    add("")
    if not report["findings"]:
        add("No findings were recorded.")
    for finding in report["findings"]:
        add(f"### {finding['id']} — {_escape(finding['title'])}")
        add("")
        add(f"- **Severity:** {finding['severity']}")
        add(f"- **Status:** {finding['status']}")
        add(f"- **Confidence:** {finding['confidence']}")
        add(f"- **Category:** {finding['category']}")
        add(f"- **Component:** {_escape(finding.get('component'))}")
        if finding.get("endpoint"):
            add(f"- **Endpoint:** {_escape(finding['endpoint'])}")
        if finding.get("file"):
            line = f":{finding['line']}" if finding.get("line") else ""
            add(f"- **Location:** {_escape(finding['file'])}{line}")
        if finding.get("tool"):
            add(f"- **Tool:** {finding['tool']} {finding.get('tool_version') or ''}".rstrip())
        if finding.get("standard_refs"):
            add(f"- **Standard references:** {', '.join(finding['standard_refs'])}")
        if finding.get("cve"):
            add(f"- **CVE:** {', '.join(finding['cve'])}")
        if finding.get("cwe"):
            add(f"- **CWE:** {', '.join(finding['cwe'])}")
        add("")
        if finding.get("description"):
            add(_escape(finding["description"]))
            add("")
        if finding.get("reproduction"):
            add("**Reproduction steps**")
            add("")
            for step in finding["reproduction"]:
                add(f"1. {_escape(step)}")
            add("")
        if finding.get("remediation"):
            add(f"**Recommended remediation:** {_escape(finding['remediation'])}")
            add("")
        if finding.get("retest_result"):
            add(f"**Retest:** {_escape(finding['retest_result'])}")
            add("")
    add("## Not tested")
    add("")
    if report["not_tested"]:
        for item in report["not_tested"]:
            add(f"- {_escape(item)}")
    else:
        add("No explicit not-tested items were recorded. This does not imply full coverage.")
    add("")
    add("## Remediation plan")
    add("")
    if report["remediation_plan"]:
        add("| Finding | Action | Owner | Due | Status |")
        add("|---|---|---|---|---|")
        for item in report["remediation_plan"]:
            add(
                f"| {_escape(item.get('finding'))} | {_escape(item.get('action'))} | "
                f"{_escape(item.get('owner'))} | {_escape(item.get('due'))} | "
                f"{_escape(item.get('status'))} |"
            )
    else:
        add("No remediation actions were recorded.")
    add("")
    add("## Limitations")
    add("")
    add(report["limitations"])
    add("")
    return "\n".join(lines)


def to_json(report: dict) -> str:
    return json.dumps(report, indent=2, sort_keys=False)


def to_html(report: dict) -> str:
    """Render from the report structure, not from the escaped Markdown.

    Rendering from Markdown would escape twice (Markdown escapes for safety, then
    HTML escapes again), which corrupts text containing angle brackets.
    """
    s = report["summary"]
    out: list[str] = []

    def h(level: int, text: str) -> None:
        out.append(f"<h{level}>{_escape(text)}</h{level}>")

    def p(text: str) -> None:
        out.append(f"<p>{_escape(text)}</p>")

    h(1, f"Security assessment report — {report['application']}")
    out.append("<dl>")
    for label, value in (
        ("Assessment ID", report["assessment_id"]),
        ("Generated", report["generated"]),
        ("Environment", report["environment"]),
        ("Scope record", report.get("scope_record") or "not recorded"),
        ("Toolkit version", report["toolkit_version"]),
    ):
        out.append(f"<dt>{_escape(label)}</dt><dd>{_escape(value)}</dd>")
    out.append("</dl>")
    out.append(f"<blockquote>{_escape(report['disclaimer'])}</blockquote>")

    h(2, "Summary")
    out.append("<ul>")
    out.append(f"<li>Total findings: <strong>{s['total']}</strong></li>")
    for sev in SEVERITIES:
        out.append(f"<li>{_escape(sev.capitalize())}: {s['by_severity'][sev]}</li>")
    out.append(f"<li>Open (confirmed + likely): {s['open_findings']}</li>")
    out.append(f"<li>Unable to verify / not tested: {s['unverified']}</li>")
    gate_info = s["gate"]
    out.append(
        f"<li>Quality gate ({_escape(gate_info['threshold'])}): "
        f"<strong>{'passed' if gate_info['passed'] else 'failed'}</strong> "
        f"({gate_info['blocking']} blocking finding(s))</li>"
    )
    out.append("</ul>")

    h(2, "Tool execution")
    if report["tools"]:
        out.append("<table>")
        out.append(
            "<tr><td>Tool</td><td>Version</td><td>Action</td><td>Result</td></tr>"
        )
        for tool in report["tools"]:
            out.append(
                "<tr>"
                f"<td>{_escape(tool.get('name'))}</td>"
                f"<td>{_escape(tool.get('version'))}</td>"
                f"<td>{_escape(tool.get('action'))}</td>"
                f"<td>{_escape(tool.get('result'))}</td>"
                "</tr>"
            )
        out.append("</table>")
    else:
        p("No tool executions were recorded.")

    h(2, "Coverage")
    coverage = report.get("coverage") or {}
    if not coverage or coverage.get("note") == "not measured":
        p("Coverage was not measured for this report.")
    else:
        out.append("<ul>")
        for key, value in coverage.items():
            out.append(f"<li>{_escape(key)}: {_escape(value)}</li>")
        out.append("</ul>")

    h(2, "Findings")
    if not report["findings"]:
        p("No findings were recorded.")
    for finding in report["findings"]:
        h(3, f"{finding['id']} — {finding['title']}")
        out.append("<ul>")
        for label, value in (
            ("Severity", finding["severity"]),
            ("Status", finding["status"]),
            ("Confidence", finding["confidence"]),
            ("Category", finding["category"]),
            ("Component", finding.get("component")),
            ("Endpoint", finding.get("endpoint")),
        ):
            if value:
                out.append(f"<li><strong>{_escape(label)}:</strong> {_escape(value)}</li>")
        if finding.get("file"):
            line = f":{finding['line']}" if finding.get("line") else ""
            out.append(
                f"<li><strong>Location:</strong> {_escape(finding['file'])}{_escape(line)}</li>"
            )
        if finding.get("tool"):
            out.append(
                f"<li><strong>Tool:</strong> {_escape(finding['tool'])} "
                f"{_escape(finding.get('tool_version') or '')}</li>"
            )
        if finding.get("standard_refs"):
            out.append(
                f"<li><strong>Standard references:</strong> "
                f"{_escape(', '.join(finding['standard_refs']))}</li>"
            )
        if finding.get("cve"):
            out.append(f"<li><strong>CVE:</strong> {_escape(', '.join(finding['cve']))}</li>")
        if finding.get("cwe"):
            out.append(f"<li><strong>CWE:</strong> {_escape(', '.join(finding['cwe']))}</li>")
        out.append("</ul>")
        if finding.get("description"):
            p(finding["description"])
        if finding.get("reproduction"):
            out.append("<p><strong>Reproduction steps</strong></p><ol>")
            for step in finding["reproduction"]:
                out.append(f"<li>{_escape(step)}</li>")
            out.append("</ol>")
        if finding.get("remediation"):
            out.append(
                f"<p><strong>Recommended remediation:</strong> "
                f"{_escape(finding['remediation'])}</p>"
            )
        if finding.get("retest_result"):
            out.append(f"<p><strong>Retest:</strong> {_escape(finding['retest_result'])}</p>")

    h(2, "Not tested")
    if report["not_tested"]:
        out.append("<ul>")
        for item in report["not_tested"]:
            out.append(f"<li>{_escape(item)}</li>")
        out.append("</ul>")
    else:
        p("No explicit not-tested items were recorded. This does not imply full coverage.")

    h(2, "Remediation plan")
    if report["remediation_plan"]:
        out.append("<table>")
        out.append("<tr><td>Finding</td><td>Action</td><td>Owner</td><td>Due</td><td>Status</td></tr>")
        for item in report["remediation_plan"]:
            out.append(
                "<tr>"
                f"<td>{_escape(item.get('finding'))}</td>"
                f"<td>{_escape(item.get('action'))}</td>"
                f"<td>{_escape(item.get('owner'))}</td>"
                f"<td>{_escape(item.get('due'))}</td>"
                f"<td>{_escape(item.get('status'))}</td>"
                "</tr>"
            )
        out.append("</table>")
    else:
        p("No remediation actions were recorded.")

    h(2, "Limitations")
    p(report["limitations"])

    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f"<title>Security assessment — {_escape(report['application'])}</title>"
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        "<style>body{font:16px/1.6 system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem}"
        "table{border-collapse:collapse;width:100%;margin:1rem 0}"
        "td,th{border:1px solid #cbd5e1;padding:.4rem;text-align:left}"
        "dt{font-weight:600}dd{margin:0 0 .4rem 0}"
        "blockquote{border-left:4px solid #94a3b8;margin:1rem 0;padding:.5rem 1rem;background:#f8fafc}</style>"
        "</head><body>" + "\n".join(out) + "</body></html>"
    )


def write(report: dict, out_dir: str | Path, stem: str | None = None) -> list[Path]:
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    stem = stem or f"{report['assessment_id']}-{report['generated'][:10]}"
    written = []
    for suffix, renderer in ((".json", to_json), (".md", to_markdown), (".html", to_html)):
        path = target / f"{stem}{suffix}"
        path.write_text(renderer(report), encoding="utf-8")
        written.append(path)
    return written
