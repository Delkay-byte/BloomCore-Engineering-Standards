"""Command-line interface for the BloomCore security toolkit.

    python -m bloomcore_sec <command> [options]

Every command that reaches a target goes through `preflight`. Commands are
grouped so a specialist agent only needs one or two of them.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__, findings as findings_mod, preflight as preflight_mod, report as report_mod, runner, scope
from .errors import GateFailed, SafetyRefusal, ToolkitError, ToolUnavailable, UsageError

TOOL_LIST = ["semgrep", "trivy", "nuclei", "zap", "gitleaks", "strix", "docker", "osv-scanner", "checkov", "syft", "grype"]


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------


def cmd_doctor(args) -> int:
    inv = runner.inventory(TOOL_LIST)
    runner.emit(json.dumps(inv, indent=2))
    missing = [row["tool"] for row in inv["tools"] if not row["present"]]
    if missing:
        runner.emit(
            "\nOptional tools not installed: "
            + ", ".join(missing)
            + "\nThe toolkit runs without them; install only the modules you need."
        )
    return 0


def cmd_scope_validate(args) -> int:
    ok, problems = scope.validate_file(args.record)
    if ok:
        record = scope.load(args.record)
        runner.emit(f"scope record valid: {record.assessment_id} ({record.profile})")
        return 0
    runner.emit("scope record is NOT usable:")
    for problem in problems:
        runner.emit(f"  - {problem}")
    return 2


def cmd_scope_show(args) -> int:
    record = scope.load(args.record)
    runner.emit(json.dumps(record.data, indent=2))
    return 0


def cmd_scope_new(args) -> int:
    out = Path(args.out)
    if out.exists() and not args.force:
        runner.emit(f"refusing to overwrite {out}; pass --force to replace")
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(scope.blank_record(args.application, args.profile), indent=2), encoding="utf-8")
    runner.emit(f"wrote starter scope record to {out}\nEdit it before use: it is not authorisation yet.")
    return 0


def _print_decision(decision) -> None:
    runner.emit(decision.explain())


def cmd_preflight(args) -> int:
    record = scope.load(args.record)
    decision = preflight_mod.preflight(
        record,
        action=args.action,
        targets=args.target,
        tool=args.tool,
        require_tool=args.require_tool,
        production_override=args.i_understand_production_risk,
    )
    _print_decision(decision)
    if args.json:
        runner.emit(json.dumps(decision.to_dict(), indent=2))
    return 0 if decision.allowed else 3


def _record(args):
    return scope.load(args.record)


def cmd_scan_source(args) -> int:
    record = _record(args)
    decision = preflight_mod.preflight(record, "passive", tool="semgrep", require_tool=not args.dry_run)
    _print_decision(decision)
    decision.require_allowed()

    target = Path(args.path)
    if not target.exists():
        raise UsageError(f"scan path does not exist: {target}")

    config = args.config
    out_json = Path(args.out)
    args_list = [
        "scan",
        "--config",
        config,
        "--json",
        "--metrics",
        "off",
        "--exclude",
        ".git",
        "--exclude",
        "node_modules",
        "--exclude",
        "vendor",
    ]
    # Semgrep exits 0 even when it reports findings unless --error is passed.
    # Without this, --gate would never fire, which is a silent false negative.
    if args.gate:
        args_list.append("--error")
    args_list.append(str(target))
    result = runner.run("semgrep", args_list, dry_run=args.dry_run, workdir=args.evidence_dir, label="semgrep", timeout=args.timeout)

    if args.dry_run:
        runner.emit("command: " + " ".join(result.command))
        return 0

    # Semgrep writes JSON to stdout; copy it to the requested path.
    if result.stdout_path:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(Path(result.stdout_path).read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
    runner.emit(f"semgrep exit={result.exit_code} output={out_json}")
    if args.gate and result.exit_code == 1:
        raise GateFailed(
            "semgrep reported findings (--gate --error). Inspect the JSON and triage "
            "severity; exit code 1 means 'findings exist', not 'high severity found'."
        )
    return 0


def cmd_scan_deps(args) -> int:
    record = _record(args)
    decision = preflight_mod.preflight(record, "passive", tool="trivy", require_tool=not args.dry_run)
    _print_decision(decision)
    decision.require_allowed()

    args_list = [
        "filesystem",
        "--scanners",
        args.scanners,
        "--severity",
        args.severity,
        "--format",
        "json",
        "--output",
        str(Path(args.out)),
        "--ignorefile",
        args.ignorefile,
        "--skip-dirs",
        ".git",
        "--skip-dirs",
        "node_modules",
        str(Path(args.path)),
    ]
    result = runner.run("trivy", args_list, dry_run=args.dry_run, workdir=args.evidence_dir, label="trivy-fs", timeout=args.timeout)
    runner.emit(("command: " + " ".join(result.command)) if args.dry_run else f"trivy exit={result.exit_code} output={args.out}")
    return 0


def cmd_scan_image(args) -> int:
    record = _record(args)
    decision = preflight_mod.preflight(record, "passive", tool="trivy", require_tool=not args.dry_run)
    _print_decision(decision)
    decision.require_allowed()

    args_list = [
        "image",
        "--scanners",
        args.scanners,
        "--severity",
        args.severity,
        "--format",
        "json",
        "--output",
        str(Path(args.out)),
        "--ignorefile",
        args.ignorefile,
        args.image,
    ]
    result = runner.run("trivy", args_list, dry_run=args.dry_run, workdir=args.evidence_dir, label="trivy-image", timeout=args.timeout)
    runner.emit(("command: " + " ".join(result.command)) if args.dry_run else f"trivy exit={result.exit_code} output={args.out}")
    return 0


def cmd_scan_iac(args) -> int:
    record = _record(args)
    decision = preflight_mod.preflight(record, "passive", tool="trivy", require_tool=not args.dry_run)
    _print_decision(decision)
    decision.require_allowed()

    args_list = [
        "config",
        "--format",
        "json",
        "--output",
        str(Path(args.out)),
        "--severity",
        args.severity,
        str(Path(args.path)),
    ]
    result = runner.run("trivy", args_list, dry_run=args.dry_run, workdir=args.evidence_dir, label="trivy-config", timeout=args.timeout)
    runner.emit(("command: " + " ".join(result.command)) if args.dry_run else f"trivy exit={result.exit_code} output={args.out}")
    return 0


def cmd_scan_sbom(args) -> int:
    record = _record(args)
    decision = preflight_mod.preflight(record, "passive", tool="trivy", require_tool=not args.dry_run)
    _print_decision(decision)
    decision.require_allowed()
    args_list = [
        "filesystem",
        "--format",
        args.format,
        "--output",
        str(Path(args.out)),
        str(Path(args.path)),
    ]
    result = runner.run("trivy", args_list, dry_run=args.dry_run, workdir=args.evidence_dir, label="trivy-sbom", timeout=args.timeout)
    runner.emit(("command: " + " ".join(result.command)) if args.dry_run else f"trivy exit={result.exit_code} sbom={args.out}")
    return 0


def cmd_scan_secrets(args) -> int:
    record = _record(args)
    decision = preflight_mod.preflight(record, "passive", tool="gitleaks", require_tool=not args.dry_run)
    _print_decision(decision)
    decision.require_allowed()
    args_list = [
        "dir" if args.mode == "dir" else "git",
        "--report-format",
        "json",
        "--report-path",
        str(Path(args.out)),
        "--no-banner",
        str(Path(args.path)),
    ]
    result = runner.run("gitleaks", args_list, dry_run=args.dry_run, workdir=args.evidence_dir, label="gitleaks", timeout=args.timeout)
    runner.emit(("command: " + " ".join(result.command)) if args.dry_run else f"gitleaks exit={result.exit_code} output={args.out}")
    return 0


def _web_preflight(args, action: str, tool: str, extra_targets: list[str] | None = None):
    record = _record(args)
    targets = list(args.target or [])
    for item in extra_targets or []:
        if item and item not in targets:
            targets.append(item)
    decision = preflight_mod.preflight(
        record,
        action,
        targets=targets,
        tool=tool,
        require_tool=not args.dry_run,
        production_override=args.i_understand_production_risk,
    )
    _print_decision(decision)
    decision.require_allowed()
    return record, decision


def cmd_scan_web(args) -> int:
    record, decision = _web_preflight(args, args.action, "docker")
    target = decision.targets[0]
    common = [
        "run",
        "--rm",
        "-v",
        f"{Path(args.evidence_dir).resolve()}:/zap/wrk/:rw",
        "-t",
        args.image,
    ]
    if args.action == "passive":
        script = "zap-baseline.py"
        extra = ["-t", target.raw, "-J", "zap-report.json", "-r", "zap-report.html", "-m", str(args.spider_minutes), "-I"]
    else:
        script = "zap-full-scan.py"
        extra = ["-t", target.raw, "-J", "zap-report.json", "-r", "zap-report.html", "-I"]
    if args.context:
        extra += ["-n", args.context]
    if args.username:
        extra += ["-U", args.username]
    if args.config:
        extra += ["-c", args.config]
    for rule in args.zap_config or []:
        extra += ["-z", f"-config {rule}"]

    result = runner.run("docker", [*common, script, *extra], dry_run=args.dry_run, workdir=args.evidence_dir, label=f"zap-{args.action}", timeout=args.timeout, authorization=decision.authorization())
    runner.emit(("command: " + " ".join(result.command)) if args.dry_run else f"zap exit={result.exit_code} report={Path(args.evidence_dir) / 'zap-report.json'}")
    return 0


def cmd_scan_api(args) -> int:
    definition = args.definition
    # A remote definition is fetched by ZAP, so its host is a target too and must
    # be inside the scope record like any other host.
    extra = [definition] if definition.startswith("http") else []
    record, decision = _web_preflight(args, args.action, "docker", extra_targets=extra)
    target_arg = definition
    args_list = [
        "run",
        "--rm",
        "-v",
        f"{Path(args.evidence_dir).resolve()}:/zap/wrk/:rw",
        "-t",
        args.image,
        "zap-api-scan.py",
        "-t",
        target_arg,
        "-f",
        args.format,
        "-J",
        "zap-api-report.json",
        "-r",
        "zap-api-report.html",
    ]
    if args.target:
        # API scan targets the definition; add the base URL via context/options.
        for item in args.target:
            args_list += ["-z", f"-config replacer.full_list(0).matchstr={item}"]
    if args.context:
        args_list += ["-n", args.context]
    if args.config:
        args_list += ["-c", args.config]
    if args.safe:
        args_list += ["-S"]
    result = runner.run("docker", args_list, dry_run=args.dry_run, workdir=args.evidence_dir, label="zap-api", timeout=args.timeout, authorization=decision.authorization())
    runner.emit(("command: " + " ".join(result.command)) if args.dry_run else f"zap-api exit={result.exit_code}")
    return 0


def cmd_scan_nuclei(args) -> int:
    record, decision = _web_preflight(args, args.action, "nuclei")
    targets_file = Path(args.evidence_dir) / "nuclei-targets.txt"
    targets_file.parent.mkdir(parents=True, exist_ok=True)
    targets_file.write_text("\n".join(t.raw for t in decision.targets) + "\n", encoding="utf-8")

    args_list = ["-l", str(targets_file)]
    for directory in args.templates or []:
        args_list += ["-t", directory]
    if args.tags:
        args_list += ["-tags", args.tags]
    if args.exclude_tags:
        args_list += ["-etags", args.exclude_tags]
    args_list += ["-severity", args.severity]
    args_list += ["-rl", str(record.rps), "-c", str(record.concurrency), "-bs", str(record.concurrency)]
    args_list += ["-jsonl-export", str(Path(args.out)), "-silent", "-duc"]
    if args.list_templates:
        args_list = [a for a in args_list if a not in ("-jsonl-export", str(Path(args.out)))]
        args_list.append("-tl")

    result = runner.run("nuclei", args_list, dry_run=args.dry_run, workdir=args.evidence_dir, label="nuclei", timeout=args.timeout, authorization=decision.authorization())
    runner.emit(("command: " + " ".join(result.command)) if args.dry_run else f"nuclei exit={result.exit_code} output={args.out}")
    return 0


def cmd_strix(args) -> int:
    record, decision = _web_preflight(args, args.action, "strix")
    args_list = ["--non-interactive"] if args.non_interactive else []
    for target in args.target:
        args_list += ["--target", target]
    if args.instruction:
        args_list += ["--instruction", args.instruction]
    if args.scan_mode:
        args_list += ["--scan-mode", args.scan_mode]
    result = runner.run("strix", args_list, dry_run=args.dry_run, workdir=args.evidence_dir, label="strix", timeout=args.timeout, authorization=decision.authorization())
    runner.emit(("command: " + " ".join(result.command)) if args.dry_run else f"strix exit={result.exit_code}")
    return 0


def cmd_normalise(args) -> int:
    items = findings_mod.normalise(args.tool, args.input, args.application, args.tool_version)
    if args.dedupe:
        items, dropped = findings_mod.dedupe(items)
    else:
        dropped = 0
    payload = {"schema": "bloomcore-findings/v1", "application": args.application, "findings": [f.to_dict() for f in items]}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    runner.emit(f"normalised {len(items)} finding(s); {dropped} duplicate(s) collapsed -> {out}")
    return 0


def cmd_report(args) -> int:
    raw = json.loads(Path(args.findings).read_text(encoding="utf-8"))
    items = raw.get("findings", raw) if isinstance(raw, dict) else raw
    application = args.application or (raw.get("application") if isinstance(raw, dict) else None)
    if not application:
        raise UsageError("--application is required when the findings file has no application")
    tools = json.loads(Path(args.tools).read_text(encoding="utf-8")) if args.tools else []
    if isinstance(tools, dict):
        tools = tools.get("tools", tools.get("executions", []))
    coverage = json.loads(Path(args.coverage).read_text(encoding="utf-8")) if args.coverage else None
    remediation = json.loads(Path(args.remediation).read_text(encoding="utf-8")) if args.remediation else None
    not_tested = Path(args.not_tested).read_text(encoding="utf-8").splitlines() if args.not_tested else []
    not_tested = [line.strip("- ").strip() for line in not_tested if line.strip()]

    built = report_mod.build(
        application=application,
        assessment_id=args.assessment_id or "BC-SAT-UNSET",
        record_path=args.record,
        environment=args.environment,
        tools=tools,
        findings=items,
        coverage=coverage,
        not_tested=not_tested,
        remediation=remediation,
        threshold=args.threshold,
    )
    paths = report_mod.write(built, args.out)
    runner.emit("wrote:\n" + "\n".join(str(p) for p in paths))
    summary = built["summary"]
    runner.emit(
        f"total={summary['total']} gate={summary['gate']['threshold']} "
        f"passed={summary['gate']['passed']} blocking={summary['gate']['blocking']}"
    )
    if args.enforce_gate and not summary["gate"]["passed"]:
        raise GateFailed("report gate failed")
    return 0


def cmd_gate(args) -> int:
    items = findings_mod.load_findings(args.findings)
    parsed = []
    for item in items:
        problems = findings_mod.validate(item)
        if problems:
            raise UsageError(f"{item.get('id', '<no id>')}: {'; '.join(problems)}")
        parsed.append(
            findings_mod.Finding(
                id=item["id"], title=item["title"], application=item["application"],
                component=item["component"], category=item["category"],
                severity=item["severity"], status=item["status"],
                confidence=item["confidence"], description=item.get("description", ""),
            )
        )
    passed, blocking = findings_mod.gate(parsed, args.threshold)
    runner.emit(json.dumps({
        "threshold": args.threshold,
        "passed": passed,
        "blocking": [{"id": f.id, "severity": f.severity, "status": f.status, "title": f.title} for f in blocking],
    }, indent=2))
    return 0 if passed else 1


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bloomcore-sec",
        description="BloomCore security testing and assurance toolkit.",
        epilog="Every target-reaching command requires --record (a scope record) and passes preflight.",
    )
    parser.add_argument("--version", action="version", version=f"bloomcore-sec {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("doctor", help="report installed tool versions and paths")
    p.set_defaults(func=cmd_doctor)

    # scope
    p = sub.add_parser("scope", help="create, validate or show a scope record")
    ssub = p.add_subparsers(dest="scope_command", required=True)
    v = ssub.add_parser("validate", help="validate a scope record")
    v.add_argument("--record", required=True)
    v.set_defaults(func=cmd_scope_validate)
    sh = ssub.add_parser("show", help="print a scope record")
    sh.add_argument("--record", required=True)
    sh.set_defaults(func=cmd_scope_show)
    n = ssub.add_parser("new", help="write a starter scope record")
    n.add_argument("--out", required=True)
    n.add_argument("--application", default="ExampleApp")
    n.add_argument("--profile", default="local", choices=scope.PROFILES)
    n.add_argument("--force", action="store_true")
    n.set_defaults(func=cmd_scope_new)

    # preflight
    p = sub.add_parser("preflight", help="evaluate scope and safety without running anything")
    p.add_argument("--record", required=True)
    p.add_argument("--action", required=True, choices=scope.ACTIONS)
    p.add_argument("--target", action="append", default=[])
    p.add_argument("--tool")
    p.add_argument("--require-tool", action="store_true")
    p.add_argument("--i-understand-production-risk", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_preflight)

    def common(parser_obj, need_out=True):
        parser_obj.add_argument("--record", required=True)
        parser_obj.add_argument(
            "--out", required=need_out, default=None, help="output artefact path"
        )
        parser_obj.add_argument("--evidence-dir", default="evidence")
        parser_obj.add_argument("--dry-run", action="store_true")
        parser_obj.add_argument("--timeout", type=int, default=3600)

    # source
    p = sub.add_parser("scan-source", help="Semgrep static analysis")
    common(p)
    p.add_argument("--path", default=".")
    p.add_argument("--config", default="auto")
    p.add_argument("--gate", action="store_true", help="fail when Semgrep exits 1 (findings)")
    p.set_defaults(func=cmd_scan_source)

    # dependencies
    p = sub.add_parser("scan-deps", help="Trivy filesystem/dependency scan")
    common(p)
    p.add_argument("--path", default=".")
    p.add_argument("--scanners", default="vuln,secret")
    p.add_argument("--severity", default="CRITICAL,HIGH,MEDIUM")
    p.add_argument("--ignorefile", default=".trivyignore")
    p.set_defaults(func=cmd_scan_deps)

    p = sub.add_parser("scan-image", help="Trivy container image scan")
    common(p)
    p.add_argument("--image", required=True)
    p.add_argument("--scanners", default="vuln")
    p.add_argument("--severity", default="CRITICAL,HIGH")
    p.add_argument("--ignorefile", default=".trivyignore")
    p.set_defaults(func=cmd_scan_image)

    p = sub.add_parser("scan-iac", help="Trivy configuration/IaC scan")
    common(p)
    p.add_argument("--path", default=".")
    p.add_argument("--severity", default="CRITICAL,HIGH,MEDIUM")
    p.set_defaults(func=cmd_scan_iac)

    p = sub.add_parser("scan-sbom", help="Trivy SBOM generation")
    common(p)
    p.add_argument("--path", default=".")
    p.add_argument("--format", default="cyclonedx")
    p.set_defaults(func=cmd_scan_sbom)

    p = sub.add_parser("scan-secrets", help="gitleaks secret scan")
    common(p)
    p.add_argument("--path", default=".")
    p.add_argument("--mode", default="dir", choices=("dir", "git"))
    p.set_defaults(func=cmd_scan_secrets)

    # web
    p = sub.add_parser("scan-web", help="OWASP ZAP passive (baseline) or active full scan")
    common(p, need_out=False)
    p.add_argument("--target", action="append", required=True)
    p.add_argument("--action", default="passive", choices=("passive", "active_nondestructive", "active_intrusive"))
    p.add_argument("--image", default="ghcr.io/zaproxy/zaproxy:stable")
    p.add_argument("--context")
    p.add_argument("--username")
    p.add_argument("--config")
    p.add_argument("--zap-config", action="append")
    p.add_argument("--spider-minutes", type=int, default=1)
    p.add_argument("--i-understand-production-risk", action="store_true")
    p.set_defaults(func=cmd_scan_web)

    p = sub.add_parser("scan-api", help="OWASP ZAP API scan from an OpenAPI/SOAP/GraphQL definition")
    common(p, need_out=False)
    p.add_argument("--definition", required=True)
    p.add_argument("--format", default="openapi", choices=("openapi", "soap", "graphql"))
    p.add_argument("--target", action="append", default=[])
    p.add_argument("--action", default="passive", choices=("passive", "active_nondestructive"))
    p.add_argument("--image", default="ghcr.io/zaproxy/zaproxy:stable")
    p.add_argument("--context")
    p.add_argument("--config")
    p.add_argument("--safe", action="store_true")
    p.add_argument("--i-understand-production-risk", action="store_true")
    p.set_defaults(func=cmd_scan_api)

    p = sub.add_parser("scan-nuclei", help="ProjectDiscovery Nuclei template scan")
    common(p)
    p.add_argument("--target", action="append", required=True)
    p.add_argument("--action", default="passive", choices=("passive", "active_nondestructive"))
    p.add_argument("--templates", action="append")
    p.add_argument("--tags")
    p.add_argument("--exclude-tags", default="dos,fuzz,brute-force,credential-stuffing,intrusive")
    p.add_argument("--severity", default="critical,high")
    p.add_argument("--list-templates", action="store_true", help="show templates that would run (nuclei -tl)")
    p.add_argument("--i-understand-production-risk", action="store_true")
    p.set_defaults(func=cmd_scan_nuclei)

    p = sub.add_parser("strix", help="Strix AI-assisted assessment (needs Docker + LLM key)")
    common(p, need_out=False)
    p.add_argument("--target", action="append", required=True)
    p.add_argument("--action", default="passive", choices=("passive", "active_nondestructive"))
    p.add_argument("--instruction")
    p.add_argument("--scan-mode")
    p.add_argument("--non-interactive", action="store_true")
    p.add_argument("--i-understand-production-risk", action="store_true")
    p.set_defaults(func=cmd_strix)

    # findings
    p = sub.add_parser("normalise", help="convert tool output into the common finding format")
    p.add_argument("--tool", required=True, choices=sorted(findings_mod.NORMALIZERS))
    p.add_argument("--input", required=True)
    p.add_argument("--application", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--tool-version")
    p.add_argument("--dedupe", action="store_true")
    p.set_defaults(func=cmd_normalise)

    p = sub.add_parser("gate", help="evaluate a findings file against a severity gate")
    p.add_argument("--findings", required=True)
    p.add_argument("--threshold", default="high", choices=findings_mod.SEVERITIES)
    p.set_defaults(func=cmd_gate)

    p = sub.add_parser("report", help="render a report from normalised findings")
    p.add_argument("--findings", required=True)
    p.add_argument("--out", default="reports")
    p.add_argument("--application")
    p.add_argument("--assessment-id")
    p.add_argument("--record")
    p.add_argument("--environment", default="local")
    p.add_argument("--tools", help="JSON file of tool executions")
    p.add_argument("--coverage", help="JSON file of measured coverage")
    p.add_argument("--remediation", help="JSON file of remediation rows")
    p.add_argument("--not-tested", help="text file, one item per line")
    p.add_argument("--threshold", default="high", choices=findings_mod.SEVERITIES)
    p.add_argument("--enforce-gate", action="store_true")
    p.set_defaults(func=cmd_report)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except ToolUnavailable as exc:
        sys.stderr.write(f"[tool-missing] {exc}\n")
        return exc.exit_code
    except SafetyRefusal as exc:
        sys.stderr.write(f"[refused] {exc}\n")
        return exc.exit_code
    except UsageError as exc:
        sys.stderr.write(f"[invalid] {exc}\n")
        return exc.exit_code
    except GateFailed as exc:
        sys.stderr.write(f"[gate-failed] {exc}\n")
        return exc.exit_code
    except ToolkitError as exc:  # pragma: no cover - defensive
        sys.stderr.write(f"[error] {exc}\n")
        return exc.exit_code
    except KeyboardInterrupt:  # pragma: no cover
        sys.stderr.write(f"\n[stopped] emergency stop: {args.command}\n")
        return 130


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
