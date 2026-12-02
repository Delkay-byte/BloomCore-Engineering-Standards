"""Validation suite for the toolkit. Standard library unittest only.

Run:  python -m unittest discover -s toolkit/tests -v
or:   python toolkit/validate.py

These tests use synthetic fixtures and a loopback scope record. They do not
connect to any application and do not execute any security tool.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))

from bloomcore_sec import findings as F  # noqa: E402
from bloomcore_sec import preflight as P  # noqa: E402
from bloomcore_sec import report as R  # noqa: E402
from bloomcore_sec import scope as S  # noqa: E402
from bloomcore_sec.errors import SafetyRefusal, UsageError  # noqa: E402

FIXTURES = HERE.parent / "fixtures"


def _base_record(**overrides) -> dict:
    now = datetime.now(timezone.utc)
    data = {
        "schema": "bloomcore-scope/v1",
        "assessment_id": "BC-SAT-TEST-001",
        "application": "SyntheticFixture",
        "profile": "local",
        "environments": [
            {
                "id": "lab",
                "profile": "local",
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
        "authoriser": "Test Authoriser",
        "operator": "Test Operator",
        "expires": (now + timedelta(days=1)).replace(microsecond=0).isoformat(),
        "rate_limits": {"requests_per_second": 5, "concurrency": 2},
    }
    data.update(overrides)
    return data


class ScopeTests(unittest.TestCase):
    def write(self, data: dict) -> Path:
        tmp = Path(tempfile.mkdtemp()) / "scope.json"
        tmp.write_text(json.dumps(data), encoding="utf-8")
        return tmp

    def test_valid_record_loads(self):
        rec = S.ScopeRecord(_base_record(), "<test>")
        self.assertEqual(rec.profile, "local")
        self.assertTrue(rec.granted("passive"))
        self.assertFalse(rec.granted("destructive"))

    def test_missing_field_rejected(self):
        data = _base_record()
        del data["authoriser"]
        with self.assertRaises(UsageError):
            S.ScopeRecord(data)

    def test_unknown_field_rejected(self):
        data = _base_record()
        data["authroised_actions"] = {}  # typo
        with self.assertRaises(UsageError):
            S.ScopeRecord(data)

    def test_wrong_schema_rejected(self):
        with self.assertRaises(UsageError):
            S.ScopeRecord(_base_record(schema="something-else"))

    def test_expired_record_fails_validation(self):
        past = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
        path = self.write(_base_record(expires=past))
        ok, problems = S.validate_file(path)
        self.assertFalse(ok)
        self.assertTrue(any("expired" in p for p in problems))

    def test_accepts_trailing_z(self):
        stamp = (datetime.now(timezone.utc) + timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
        rec = S.ScopeRecord(_base_record(expires=stamp))
        self.assertIsNotNone(rec.expires_at)


class PreflightTests(unittest.TestCase):
    def rec(self, **overrides) -> S.ScopeRecord:
        return S.ScopeRecord(_base_record(**overrides), "<test>")

    def test_passive_local_allowed(self):
        decision = P.preflight(self.rec(), "passive", ["http://127.0.0.1:8080"])
        self.assertTrue(decision.allowed, decision.explain())

    def test_out_of_scope_host_refused(self):
        decision = P.preflight(self.rec(), "passive", ["https://not-in-scope.example"])
        self.assertFalse(decision.allowed)
        self.assertTrue(any("not listed" in c.detail for c in decision.failures))

    def test_ungranted_action_refused(self):
        decision = P.preflight(self.rec(), "destructive", ["http://127.0.0.1:8080"])
        self.assertFalse(decision.allowed)

    def test_destructive_blocked_outside_local(self):
        rec = self.rec(profile="staging")
        rec.data["environments"] = [{"id": "stg", "profile": "staging", "hosts": ["127.0.0.1"]}]
        rec.data["authorised_actions"]["destructive"] = True
        rec.refresh()
        decision = P.preflight(rec, "destructive", ["http://127.0.0.1:8080"])
        self.assertFalse(decision.allowed)
        self.assertTrue(any(c.name == "aggressive_tests_local_only" for c in decision.failures))

    def test_production_readonly_by_default(self):
        rec = self.rec(profile="production")
        rec.data["environments"] = [{"id": "prod", "profile": "production", "hosts": ["127.0.0.1"]}]
        rec.data["rate_limits"] = {"requests_per_second": 2, "concurrency": 1}
        # A production record that grants active testing without the explicit
        # approval flag is itself invalid, so start from passive-only.
        rec.data["authorised_actions"]["active_nondestructive"] = False
        rec.refresh()
        decision = P.preflight(rec, "passive", ["https://127.0.0.1"])
        self.assertTrue(decision.allowed, decision.explain())

        rec.data["authorised_actions"]["active_nondestructive"] = True
        rec.refresh()
        decision = P.preflight(rec, "active_nondestructive", ["https://127.0.0.1"])
        self.assertFalse(decision.allowed)
        self.assertTrue(any("production" in c.detail.lower() for c in decision.failures))

        # Even with the approval flag, the per-run override is mandatory.
        rec.data["production_active_approved"] = True
        rec.refresh()
        decision = P.preflight(rec, "active_nondestructive", ["https://127.0.0.1"])
        self.assertFalse(decision.allowed)
        decision = P.preflight(
            rec, "active_nondestructive", ["https://127.0.0.1"], production_override=True
        )
        self.assertTrue(decision.allowed, decision.explain())

    def test_production_rate_ceiling(self):
        rec = self.rec(profile="production")
        rec.data["environments"] = [{"id": "prod", "profile": "production", "hosts": ["127.0.0.1"]}]
        rec.data["rate_limits"] = {"requests_per_second": 10, "concurrency": 4}
        rec.refresh()
        decision = P.preflight(rec, "passive", ["https://127.0.0.1"])
        self.assertFalse(decision.allowed)
        self.assertTrue(any(c.name == "rate_within_profile" for c in decision.failures))

    def test_public_target_without_scope_refused(self):
        decision = P.preflight(self.rec(), "passive", ["https://example.com"])
        self.assertFalse(decision.allowed)

    def test_require_allowed_raises(self):
        decision = P.preflight(self.rec(), "passive", ["https://example.com"])
        with self.assertRaises(SafetyRefusal):
            decision.require_allowed()

    def test_bad_scheme_refused(self):
        with self.assertRaises(SafetyRefusal):
            P.parse_target("file:///etc/passwd")

    def test_dry_run_style_tool_probe_is_nonblocking(self):
        decision = P.preflight(self.rec(), "passive", ["http://127.0.0.1:8080"], tool="definitely-not-installed-xyz")
        self.assertTrue(decision.allowed)
        self.assertTrue(any(c.name.startswith("tool_present") and not c.blocking for c in decision.checks))


class FindingTests(unittest.TestCase):
    def test_every_normaliser_produces_valid_schema(self):
        cases = {
            "semgrep": "semgrep.json",
            "trivy": "trivy.json",
            "nuclei": "nuclei.jsonl",
            "zap": "zap.json",
            "gitleaks": "gitleaks.json",
        }
        for tool, name in cases.items():
            with self.subTest(tool=tool):
                items = F.normalise(tool, FIXTURES / name, "SyntheticFixture", "test")
                self.assertTrue(items, f"{tool} produced no findings")
                for item in items:
                    payload = item.to_dict()
                    self.assertEqual(payload["schema"], "bloomcore-finding/v1")
                    self.assertEqual(F.validate(payload), [], f"{tool}: {payload}")
                    self.assertNotEqual(payload["status"], "confirmed")

    def test_secrets_are_not_copied(self):
        trivy = F.normalise("trivy", FIXTURES / "trivy.json", "SyntheticFixture")
        gitleaks = F.normalise("gitleaks", FIXTURES / "gitleaks.json", "SyntheticFixture")
        for item in trivy + gitleaks:
            blob = json.dumps(item.to_dict())
            self.assertNotIn("SYNTHETIC_PLACEHOLDER_VALUE", blob)
            self.assertNotIn("REDACTED_FIXTURE_VALUE", blob)

    def test_severity_mapping(self):
        self.assertEqual(F.normalize_severity("ERROR"), "high")
        self.assertEqual(F.normalize_severity("WARNING"), "medium")
        self.assertEqual(F.normalize_severity("Medium (High)"), "medium")
        self.assertEqual(F.normalize_severity("weird"), "info")

    def test_dedupe_collapses_identical(self):
        items = F.normalise("zap", FIXTURES / "zap.json", "SyntheticFixture")
        duplicated = items + items
        kept, dropped = F.dedupe(duplicated)
        self.assertEqual(len(kept), len(items))
        self.assertEqual(dropped, len(items))

    def test_gate_high_threshold(self):
        items = F.normalise("semgrep", FIXTURES / "semgrep.json", "SyntheticFixture")
        passed, blocking = F.gate(items, "high")
        self.assertFalse(passed)
        self.assertEqual(len(blocking), 1)

    def test_gate_ignores_false_positive_and_accepted(self):
        item = F.Finding(
            id="T-1", title="t", application="a", component="c", category="other",
            severity="critical", status="false_positive", confidence="high", description="d",
        )
        passed, blocking = F.gate([item], "high")
        self.assertTrue(passed)
        self.assertEqual(blocking, [])

    def test_confirmed_requires_reproduction(self):
        payload = {
            "id": "T-2", "title": "t", "application": "a", "component": "c",
            "category": "other", "severity": "high", "status": "confirmed",
            "confidence": "high", "description": "d", "reproduction": [],
        }
        self.assertTrue(any("reproduction" in p for p in F.validate(payload)))

    def test_accepted_risk_needs_expiry(self):
        payload = {
            "id": "T-3", "title": "t", "application": "a", "component": "c",
            "category": "other", "severity": "medium", "status": "accepted_risk",
            "confidence": "medium", "description": "d",
        }
        self.assertTrue(any("expiry" in p for p in F.validate(payload)))


class ReportTests(unittest.TestCase):
    def build(self, items):
        return R.build(
            application="SyntheticFixture",
            assessment_id="BC-SAT-TEST-001",
            record_path="tests/fixtures/scope-local.json",
            environment="local",
            tools=[{"name": "semgrep", "version": "1.187.0", "action": "passive", "result": "2 findings"}],
            findings=items,
        )

    def items(self):
        out = []
        for tool, name in (("semgrep", "semgrep.json"), ("trivy", "trivy.json")):
            out += [f.to_dict() for f in F.normalise(tool, FIXTURES / name, "SyntheticFixture")]
        return out

    def test_report_counts_are_derived_not_invented(self):
        items = self.items()
        built = self.build(items)
        self.assertEqual(built["summary"]["total"], len(items))
        self.assertEqual(sum(built["summary"]["by_severity"].values()), len(items))

    def test_report_has_mandatory_disclaimer(self):
        built = self.build(self.items())
        md = R.to_markdown(built)
        self.assertIn("not an independent professional penetration test", md)
        self.assertIn("not a certification", md)

    def test_report_states_unmeasured_coverage(self):
        md = R.to_markdown(self.build(self.items()))
        self.assertIn("Coverage was not measured", md)

    def test_report_escapes_markup(self):
        nasty = F.Finding(
            id="X-1", title="<script>alert(1)</script>", application="A", component="<b>c</b>",
            category="other", severity="low", status="likely", confidence="low", description="<img onerror=x>",
        )
        md = R.to_markdown(self.build([nasty.to_dict()]))
        self.assertNotIn("<script>", md)
        self.assertIn("&lt;script&gt;", md)

    def test_html_escapes_and_renders_tables(self):
        nasty = F.Finding(
            id="X-2", title="<script>alert(2)</script>", application="A", component="<i>c</i>",
            category="other", severity="low", status="likely", confidence="low", description="<b>d</b>",
        )
        built = self.build([nasty.to_dict()])
        built["tools"] = [{"name": "semgrep", "version": "1", "action": "passive", "result": "ok"}]
        document = R.to_html(built)
        self.assertNotIn("<script>", document)
        self.assertIn("&lt;script&gt;", document)
        self.assertNotIn("<i>c</i>", document)
        self.assertIn("<table>", document)
        self.assertIn("</table>", document)
        # Table rows must live inside a table, not leak as bare <tr>.
        self.assertTrue(document.index("<table>") < document.index("<tr>"))
        self.assertTrue(document.count("<table>") == document.count("</table>"))

    def test_report_writes_three_formats(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = R.write(self.build(self.items()), tmp)
            self.assertEqual({p.suffix for p in paths}, {".json", ".md", ".html"})
            for path in paths:
                self.assertTrue(path.read_text(encoding="utf-8"))

    def test_empty_findings_report_is_honest(self):
        built = self.build([])
        md = R.to_markdown(built)
        self.assertIn("No findings were recorded", md)
        self.assertIn("does not imply full coverage", md)

    def test_invalid_finding_rejected(self):
        with self.assertRaises(UsageError):
            self.build([{"id": "bad"}])


class CliTests(unittest.TestCase):
    """Argument-level checks that do not execute an external tool."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.record = FIXTURES / "scope-local.json"
        self.out = Path(self._tmp.name) / "out.json"

    def tearDown(self):
        self._tmp.cleanup()

    def parse(self, argv):
        from bloomcore_sec import cli

        return cli.build_parser().parse_args(argv)

    def _fake_run(self, captured):
        from bloomcore_sec.runner import ToolResult

        def fake(tool, args_list, **kwargs):
            captured["args"] = list(args_list)
            return ToolResult(
                tool=tool, version=None, command=[tool, *args_list], exit_code=0,
                started="t", finished="t", stdout_path=None, stderr_path=None, dry_run=True,
            )

        return fake

    def test_scan_source_gate_passes_error_flag(self):
        """Semgrep only exits 1 with --error; --gate must request it."""
        from bloomcore_sec import cli

        captured = {}
        real_run = cli.runner.run
        cli.runner.run = self._fake_run(captured)
        try:
            args = self.parse([
                "scan-source", "--record", str(self.record), "--out", str(self.out),
                "--path", ".", "--evidence-dir", self._tmp.name, "--dry-run", "--gate",
            ])
            cli.cmd_scan_source(args)
        finally:
            cli.runner.run = real_run
        self.assertIn("--error", captured["args"])
        self.assertIn("--metrics", captured["args"])
        self.assertIn("off", captured["args"])

    def test_scan_source_without_gate_omits_error_flag(self):
        from bloomcore_sec import cli

        captured = {}
        real_run = cli.runner.run
        cli.runner.run = self._fake_run(captured)
        try:
            args = self.parse([
                "scan-source", "--record", str(self.record), "--out", str(self.out),
                "--path", ".", "--evidence-dir", self._tmp.name, "--dry-run",
            ])
            cli.cmd_scan_source(args)
        finally:
            cli.runner.run = real_run
        self.assertNotIn("--error", captured["args"])

    def test_wrappers_without_out_artefact(self):
        """scan-web, scan-api and strix write their own files; --out is optional."""
        for command, extra in (
            ("scan-web", ["--target", "http://127.0.0.1:8080"]),
            ("scan-api", ["--definition", "o.yaml"]),
            ("strix", ["--target", "http://127.0.0.1:8080"]),
        ):
            with self.subTest(command=command):
                args = self.parse([command, "--record", str(self.record), *extra, "--dry-run"])
                self.assertIsNone(args.out)

    def test_artifact_wrappers_require_out(self):
        for command, extra in (
            ("scan-source", ["--path", "."]),
            ("scan-deps", ["--path", "."]),
            ("scan-image", ["--image", "i:1"]),
            ("scan-secrets", ["--path", "."]),
            ("scan-nuclei", ["--target", "http://127.0.0.1:8080"]),
        ):
            with self.subTest(command=command):
                with self.assertRaises(SystemExit):
                    self.parse([command, "--record", str(self.record), *extra, "--dry-run"])


class FixtureTests(unittest.TestCase):
    def test_all_fixture_files_parse(self):
        for path in FIXTURES.glob("*"):
            if path.suffix == ".json":
                json.loads(path.read_text(encoding="utf-8"))
            elif path.suffix == ".jsonl":
                for line in path.read_text(encoding="utf-8").splitlines():
                    if line.strip():
                        json.loads(line)

    def test_fixtures_contain_no_real_looking_secrets(self):
        text = "\n".join(p.read_text(encoding="utf-8") for p in FIXTURES.glob("*"))
        self.assertNotIn("sk-", text)
        self.assertNotIn("ghp_", text)
        self.assertNotIn("AKIA", text)

    def test_committed_scope_fixture_stays_valid(self):
        """The fixture is committed, so it must not expire and break CI later."""
        ok, problems = S.validate_file(FIXTURES / "scope-local.json")
        self.assertTrue(ok, problems)
        record = S.load(FIXTURES / "scope-local.json")
        self.assertGreater(record.expires_at.year, 2098)
        self.assertNotIn("TODO", json.dumps(record.data))
        self.assertEqual(record.allowed_hosts(), {"127.0.0.1"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
