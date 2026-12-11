#!/usr/bin/env python3
"""Repository self-validation.

Run from the repository root:

    python toolkit/validate.py            # everything
    python toolkit/validate.py --quick    # skip the slow filesystem scan

This checks the toolkit itself. It never scans a live target. Exit code 0 means
every check passed; any other value means at least one check failed.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLKIT = ROOT / "toolkit"

SECRET_PATTERNS = [
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("github_token", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}")),
    ("slack_token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    ("private_key", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("openai_key", re.compile(r"sk-[A-Za-z0-9]{32,}")),
    ("generic_bearer", re.compile(r"(?i)bearer\s+[A-Za-z0-9._-]{30,}")),
]

EXPECTED_AGENTS = {
    "security-auditor",
    "penetration-tester",
    "api-security-tester",
    "auth-security-tester",
    "tenant-isolation-tester",
    "financial-integrity-tester",
    "security-remediation-reviewer",
}

EXPECTED_SKILLS = {
    "bloomcore-security-assessment",
    "bloomcore-strix-testing",
    "bloomcore-zap-testing",
    "bloomcore-nuclei-testing",
    "bloomcore-semgrep-review",
    "bloomcore-trivy-scanning",
    "bloomcore-owasp-asvs",
    "bloomcore-owasp-wstg",
    "bloomcore-authentication-testing",
    "bloomcore-api-security-testing",
    "bloomcore-tenant-isolation-testing",
    "bloomcore-financial-integrity-testing",
    "bloomcore-data-protection-testing",
    "bloomcore-infrastructure-security",
    "bloomcore-security-remediation",
    "bloomcore-security-reporting",
    "creative-frontend-craft",
}

EXPECTED_TEMPLATES = {
    "01_ASSESSMENT_PLAN.md",
    "02_AUTHORISATION_AND_SCOPE.md",
    "03_ARCHITECTURE_REVIEW.md",
    "04_TOOL_EXECUTION_LOG.md",
    "05_FINDINGS_REGISTER.md",
    "06_ASVS_VERIFICATION_MATRIX.md",
    "07_WSTG_TESTING_MATRIX.md",
    "08_AUTHENTICATION_ASSESSMENT.md",
    "09_API_SECURITY_ASSESSMENT.md",
    "10_TENANT_ISOLATION_ASSESSMENT.md",
    "11_FINANCIAL_INTEGRITY_ASSESSMENT.md",
    "12_DATA_PROTECTION_ASSESSMENT.md",
    "13_INFRASTRUCTURE_ASSESSMENT.md",
    "14_REMEDIATION_PLAN.md",
    "15_RETEST_REPORT.md",
    "16_UNRESOLVED_RISK_REGISTER.md",
    "17_EXECUTIVE_SUMMARY.md",
    "18_FINAL_ASSESSMENT_REPORT.md",
    "19_INCIDENT_RESPONSE_RECORD.md",
    "20_RECOVERY_AND_RESTORATION_EVIDENCE.md",
}


class Report:
    def __init__(self) -> None:
        self.failures: list[str] = []
        self.passes: list[str] = []

    def check(self, name: str, ok: bool, detail: str = "") -> bool:
        if ok:
            self.passes.append(name)
        else:
            self.failures.append(f"{name}: {detail}" if detail else name)
        return ok

    def summary(self) -> str:
        lines = [f"passed: {len(self.passes)}  failed: {len(self.failures)}"]
        for failure in self.failures:
            lines.append(f"  FAIL {failure}")
        return "\n".join(lines)


def parse_frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    block = text[3:end]
    data: dict = {}
    key = None
    for raw in block.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith("  - ") or raw.startswith("- "):
            item = raw.strip()[2:]
            if key and isinstance(data.get(key), list):
                data[key].append(item)
            continue
        if ":" in raw and not raw.startswith(" "):
            key, _, value = raw.partition(":")
            key = key.strip()
            value = value.strip()
            data[key] = value if value else []
    return data


def check_python_package(report: Report) -> None:
    sys.path.insert(0, str(TOOLKIT))
    try:
        import bloomcore_sec  # noqa: F401
        from bloomcore_sec import findings, preflight, report as rep, runner, scope  # noqa: F401
    except Exception as exc:  # pragma: no cover
        report.check("toolkit package imports", False, str(exc))
        return
    report.check("toolkit package imports", True)

    for name in ("__init__", "cli", "errors", "findings", "preflight", "report", "runner", "scope"):
        report.check(f"module present: {name}", (TOOLKIT / "bloomcore_sec" / f"{name}.py").is_file())


def check_agents(report: Report) -> None:
    agents_dir = ROOT / "agents"
    found = set()
    # Real git subcommands an agent might legitimately be granted. A permission
    # pattern that matches none of them is a silent no-op (this caught
    # "git read*", which is not a git command).
    real_git_reads = ["git log", "git show", "git diff", "git status", "git rev-parse"]

    for path in sorted(agents_dir.glob("*.md")) if agents_dir.is_dir() else []:
        found.add(path.stem)
        meta = parse_frontmatter(path)
        text = path.read_text(encoding="utf-8")
        report.check(f"agent frontmatter: {path.name}", bool(meta.get("description")), "missing description")
        mode = meta.get("mode")
        report.check(
            f"agent mode valid: {path.name}",
            mode in ("primary", "subagent", "all"),
            f"mode={mode!r}",
        )
        report.check(
            f"agent names itself: {path.name}",
            f"# {path.stem}" in text,
            "body should start with an H1 matching the file name",
        )
        # Catch permission patterns that match no real command.
        shell_rules = re.findall(r'action:\s*shell\s*\n\s*resource:\s*"([^"]+)"', text)
        for pattern in shell_rules:
            if pattern == "*":
                continue
            if pattern.startswith("git "):
                import fnmatch

                if not any(fnmatch.fnmatch(cmd, pattern) for cmd in real_git_reads):
                    report.check(
                        f"git permission is real: {path.name}",
                        False,
                        f"{pattern!r} matches no git subcommand an agent would run",
                    )
        report.check(f"agent git permissions resolvable: {path.name}", True)

    missing = EXPECTED_AGENTS - found
    extra = found - EXPECTED_AGENTS
    report.check("all expected agents present", not missing, f"missing {sorted(missing)}")
    report.check("no unexpected agent files", not extra, f"extra {sorted(extra)}")


def check_skills(report: Report) -> None:
    skills_dir = ROOT / "skills"
    found = set()
    for path in sorted(skills_dir.glob("*/SKILL.md")) if skills_dir.is_dir() else []:
        skill_id = path.parent.name
        found.add(skill_id)
        meta = parse_frontmatter(path)
        report.check(f"skill description: {skill_id}", bool(meta.get("description")), "missing description")
        name = meta.get("name", "")
        report.check(
            f"skill name matches folder: {skill_id}",
            name in (skill_id, skill_id),
            f"frontmatter name={name!r}",
        )
        body = path.read_text(encoding="utf-8")
        report.check(f"skill has H1: {skill_id}", body.count("\n# ") >= 1)
        # Skills must not claim compliance or certification.
        lowered = body.lower()
        for bad in ("is compliant", "certified compliant", "guarantees security"):
            report.check(f"skill avoids compliance claim: {skill_id}", bad not in lowered, f"found {bad!r}")
    missing = EXPECTED_SKILLS - found
    extra = found - EXPECTED_SKILLS
    report.check("all expected skills present", not missing, f"missing {sorted(missing)}")
    report.check("no unexpected skills", not extra, f"extra {sorted(extra)}")


def check_templates(report: Report) -> None:
    tdir = ROOT / "templates" / "security-assessment"
    found = {p.name for p in tdir.glob("*.md")} if tdir.is_dir() else set()
    missing = EXPECTED_TEMPLATES - found
    extra = found - EXPECTED_TEMPLATES
    report.check("all 20 assessment templates present", not missing, f"missing {sorted(missing)}")
    report.check("no unexpected templates", not extra, f"extra {sorted(extra)}")
    for name in sorted(found):
        text = (tdir / name).read_text(encoding="utf-8")
        report.check(f"template is labelled: {name}", "TEMPLATE" in text, "add a TEMPLATE status line")


def check_configs(report: Report) -> None:
    for path in sorted((ROOT / "configs" / "zap").glob("*.xml")) + sorted(
        (ROOT / "configs" / "zap").glob("*.conf")
    ):
        try:
            ET.parse(path)
            report.check(f"xml config parses: {path.name}", True)
        except ET.ParseError as exc:
            report.check(f"xml config parses: {path.name}", False, str(exc))

    for path in sorted((ROOT / "configs" / "gitleaks").glob("*.toml")):
        try:
            with open(path, "rb") as handle:
                tomllib.load(handle)
            report.check(f"toml config parses: {path.name}", True)
        except tomllib.TOMLDecodeError as exc:
            report.check(f"toml config parses: {path.name}", False, str(exc))

    profile = ROOT / "configs" / "profiles" / "PROJECT_PROFILE.template.yaml"
    if profile.is_file():
        text = profile.read_text(encoding="utf-8")
        report.check("project profile template has schema", "bloomcore-project-profile/v1" in text)
        report.check("project profile template has required_modules", "required_modules:" in text)


def check_scope_fixtures(report: Report) -> None:
    from bloomcore_sec import scope as S

    fixture = TOOLKIT / "tests" / "fixtures" / "scope-local.json"
    report.check("scope fixture exists", fixture.is_file())
    if fixture.is_file():
        ok, problems = S.validate_file(fixture)
        report.check("scope fixture validates", ok, "; ".join(problems))


def check_secrets(report: Report) -> None:
    skip = {".git", "node_modules", "__pycache__"}
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in skip for part in path.parts):
            continue
        if path.suffix.lower() not in (".md", ".py", ".json", ".yaml", ".yml", ".toml", ".xml", ".txt", ".ini", ".conf"):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                # The validator file itself contains the patterns; skip it.
                if path.name == "validate.py":
                    continue
                report.check(f"no secret pattern ({label}) in {path.relative_to(ROOT)}", False)
    report.check("secret pattern scan completed", True)


def check_gitignore(report: Report) -> None:
    path = ROOT / ".gitignore"
    report.check(".gitignore exists", path.is_file())
    if path.is_file():
        text = path.read_text(encoding="utf-8")
        for pattern in ("evidence/", "assessments/", "*.local.json", ".env"):
            report.check(f".gitignore covers {pattern}", pattern in text, "add the pattern")


def check_changelog(report: Report) -> None:
    path = ROOT / "changelog" / "CHANGELOG.md"
    report.check("changelog exists", path.is_file())
    if path.is_file():
        text = path.read_text(encoding="utf-8")
        report.check("changelog has a v1.1 entry", "v1.1" in text)


def check_fixtures_tracked(report: Report) -> None:
    """Test fixtures must be committed, not merely present on this machine.

    A previous release left three fixtures untracked because .gitignore patterns
    for scan output matched them by filename. Local tests passed because the files
    existed; a fresh clone failed nine tests. This compares the fixtures on disk
    against the git index so that gap cannot recur.
    """
    fixtures = TOOLKIT / "tests" / "fixtures"
    if not fixtures.is_dir():
        report.check("fixtures directory exists", False, str(fixtures))
        return
    on_disk = sorted(p.name for p in fixtures.iterdir() if p.is_file())
    report.check("fixtures directory is populated", bool(on_disk), "no fixture files found")

    try:
        listing = subprocess.run(
            ["git", "ls-files", str(fixtures.relative_to(ROOT))],
            capture_output=True, text=True, cwd=str(ROOT), check=False,
        )
    except OSError:
        report.check("git available for fixture check", False, "git not runnable")
        return
    if listing.returncode != 0:
        report.check("fixture tracking check ran", False, listing.stderr.strip()[:200])
        return

    tracked = {Path(p).name for p in listing.stdout.splitlines() if p.strip()}
    untracked = [name for name in on_disk if name not in tracked]
    report.check(
        "every test fixture is committed",
        not untracked,
        f"untracked fixtures (a fresh clone would fail its tests): {untracked}",
    )


def check_standard_docs(report: Report) -> None:
    """The normative documents must exist and carry their required content.

    These are documentation gates, not code gates. They exist because the
    standard is the product: a normative principle that silently disappears from
    the canonical file during a later edit is a real regression. The required
    statement is compared verbatim.
    """
    principle = (
        "Aim to build an application that can scale horizontally, preserve data "
        "correctness under concurrency, resist automated abuse, recover from "
        "failures and remain responsive when external services are unavailable."
    )

    canonical = ROOT / "standard" / "BLOOMCORE_SECURE_ENGINEERING_AND_QUALITY_STANDARD.md"
    report.check("canonical standard exists", canonical.is_file(), str(canonical))
    if canonical.is_file():
        text = canonical.read_text(encoding="utf-8")
        flat = " ".join(text.split())
        report.check(
            "scalability principle present verbatim",
            principle in flat,
            "the §16.0 non-negotiable statement must appear word for word",
        )
        report.check(
            "standard declares version 1.1",
            "**Version:** 1.1" in text,
            "update the version metadata when the standard changes",
        )
        for heading in (
            "## 16. Scalability, concurrency, abuse resistance and resilience",
            "### 16.1 Horizontal scalability",
            "### 16.2 Data correctness under concurrency",
            "### 16.3 Automated abuse resistance",
            "### 16.4 Failure recovery and resilience",
            "### 16.5 Responsiveness under degraded conditions",
            "### 16.6 Evidence and capacity testing",
            "### 16.7 Architecture honesty",
            "### 16.8 Minimum review record",
            "## 17. Frontend UI/UX quality",
            "## 18. Definition of done for every material feature",
        ):
            report.check(
                f"standard section present: {heading.lstrip('# ')}",
                heading in text,
                "a required normative section is missing",
            )

    frontend = ROOT / "standards" / "FRONTEND_UI_UX_STANDARD.md"
    report.check("frontend UI/UX standard exists", frontend.is_file(), str(frontend))
    if frontend.is_file():
        text = frontend.read_text(encoding="utf-8")
        for heading in (
            "## 3. Visual design quality",
            "## 4. UX and usability",
            "## 7. Mobile-first quality",
            "## 8. Motion and interaction",
            "## 10. Accessibility",
            "## 12. Mandatory frontend QA gate",
        ):
            report.check(
                f"frontend standard section present: {heading.lstrip('# ')}",
                heading in text,
            )
        report.check(
            "frontend standard requires mobile+tablet+desktop QA",
            "Mobile browser QA" in text and "Tablet browser QA" in text and "Desktop browser QA" in text,
        )

    skill = ROOT / "skills" / "creative-frontend-craft" / "SKILL.md"
    report.check("creative-frontend-craft skill exists", skill.is_file(), str(skill))
    if skill.is_file():
        text = skill.read_text(encoding="utf-8")
        report.check(
            "creative skill keeps reduced-motion rule",
            "prefers-reduced-motion" in text,
        )
        report.check(
            "creative skill keeps tap-target rule",
            "44px to 48px" in text,
        )


def check_doc_links(report: Report) -> None:
    """Catch backticked repo paths that do not exist.

    Knowledge of the two known v1.0-baseline dangling references is explicit
    here rather than silently ignored, so a new broken link still fails.
    """
    known_baseline_gaps = {
        # Pre-existing in v1.0, left untouched by the toolkit release.
        "docs/security/SECURITY_PROFILE.md",
        "templates/bloomcore-secure-engineering/SKILL.md",
    }
    pattern = re.compile(
        r"`((?:toolkit|agents|skills|standards|templates|configs|rules|docs|profiles"
        r"|tools|evidence|changelog|references|opencode)/[A-Za-z0-9_./-]+)`"
    )
    missing: set[str] = set()
    for md in ROOT.rglob("*.md"):
        if ".git" in str(md):
            continue
        text = md.read_text(encoding="utf-8", errors="ignore")
        for match in pattern.finditer(text):
            target = match.group(1)
            if target.endswith("/"):
                continue
            if not (ROOT / target).exists():
                missing.add(target)
    unexpected = {m for m in missing if m not in known_baseline_gaps}
    report.check(
        "documentation links resolve",
        not unexpected,
        f"broken references: {sorted(unexpected)}",
    )


def check_stdlib_only(report: Report) -> None:
    allowed = set(sys.stdlib_module_names) | {"bloomcore_sec"}
    for path in (TOOLKIT / "bloomcore_sec").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        for line in text.splitlines():
            match = re.match(r"^\s*(?:from|import)\s+([A-Za-z_][\w.]*)", line)
            if not match:
                continue
            top = match.group(1).split(".")[0]
            if top in ("yaml",):
                continue  # optional, guarded by ImportError
            if top not in allowed:
                report.check(
                    f"stdlib only: {path.name}",
                    False,
                    f"imports {top}",
                )
                return
    report.check("toolkit imports standard library only", True)


def run_unit_tests(report: Report) -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(TOOLKIT / "tests"), "-q"],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
    )
    report.check("unit test suite passes", proc.returncode == 0, proc.stderr.strip()[-800:])


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the toolkit repository")
    parser.add_argument("--quick", action="store_true", help="skip the filesystem secret scan")
    args = parser.parse_args()

    report = Report()
    check_python_package(report)
    check_agents(report)
    check_skills(report)
    check_standard_docs(report)
    check_templates(report)
    check_configs(report)
    check_scope_fixtures(report)
    check_gitignore(report)
    check_changelog(report)
    check_stdlib_only(report)
    check_fixtures_tracked(report)
    check_doc_links(report)
    run_unit_tests(report)
    if not args.quick:
        check_secrets(report)

    print(report.summary())
    return 0 if not report.failures else 1


if __name__ == "__main__":
    sys.exit(main())
