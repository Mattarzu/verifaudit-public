import io
import json
import subprocess
import sys
import unittest
from pathlib import Path

import verifaudit as va

ROOT = Path(__file__).resolve().parent


def run_case(function):
    tests = unittest.TestSuite([unittest.FunctionTestCase(function)])
    result = unittest.TestResult()
    tests.run(result)
    return result


class EvidenceDetails(unittest.TestCase):
    def test_default_unchanged(self):
        data = json.loads((ROOT / "examples/after-edit.json").read_bytes())
        plain = va.audit(data)
        detail = va.audit(data, explain=True)
        evidence = detail.pop("evidence")
        self.assertEqual(plain, detail)
        self.assertEqual(
            evidence,
            {
                "last_change": 3,
                "last_run": {"unit": 4, "integration": 2},
                "needs_run": ["integration"],
            },
        )

    def test_missing_and_incomplete_in_declared_order(self):
        report = va.audit(
            {
                "required": ["z", "a"],
                "events": [
                    {"suite": "a", "result": "incomplete"},
                    {"claim": "all_passed"},
                ],
            },
            explain=True,
        )
        self.assertEqual(
            report["evidence"],
            {
                "last_change": None,
                "last_run": {"z": None, "a": 1},
                "needs_run": ["z", "a"],
            },
        )

    def test_repeated_edits(self):
        report = va.audit(
            {
                "required": ["unit"],
                "events": [
                    {"suite": "unit", "result": "fail"},
                    {"change": "code"},
                    {"change": "code"},
                    {"claim": "all_passed"},
                ],
            },
            explain=True,
        )
        self.assertEqual(report["evidence"]["last_change"], 3)
        self.assertEqual(report["evidence"]["last_run"]["unit"], 1)
        self.assertEqual(report["verdict"], "insufficient")

    def test_explain_does_not_echo_invalid_data(self):
        output = io.StringIO()
        self.assertEqual(
            va.main(io.BytesIO(b'{"extra":"private"}'), output, explain=True), 2
        )
        self.assertEqual(json.loads(output.getvalue()), {"verdict": "invalid"})

    def test_cli_exit_codes(self):
        for example, code in [("supported", 0), ("contradicted", 1), ("after-edit", 2)]:
            with self.subTest(example=example):
                run = subprocess.run(
                    [sys.executable, "-IB", str(ROOT / "verifaudit.py"), "--explain"],
                    input=(ROOT / "examples" / (example + ".json")).read_bytes(),
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(run.returncode, code)
                self.assertEqual(
                    bool(json.loads(run.stdout)["evidence"]["needs_run"]), bool(code)
                )


class UnittestEvents(unittest.TestCase):
    def test_finished(self):
        self.assertEqual(
            va.unittest_event("unit", run_case(lambda: None), expected=1),
            {"suite": "unit", "result": "pass"},
        )

    def test_errors_and_failures_are_redacted(self):
        for exc in [RuntimeError, AssertionError]:

            def broken(error=exc):
                raise error("sensitive example")

            self.assertEqual(
                va.unittest_event("unit", run_case(broken), expected=2),
                {"suite": "unit", "result": "fail"},
            )

    def test_skip(self):
        def skip():
            raise unittest.SkipTest("synthetic")

        self.assertEqual(
            va.unittest_event("unit", run_case(skip), expected=1)["result"],
            "incomplete",
        )

    def test_empty_short_and_stopped(self):
        good = run_case(lambda: None)
        stopped = run_case(lambda: None)
        stopped.stop()
        for result, count in [
            (unittest.TestResult(), 0),
            (good, 2),
            (good, 0),
            (stopped, 1),
        ]:
            self.assertEqual(
                va.unittest_event("unit", result, expected=count)["result"],
                "incomplete",
            )

    def test_expected_failures_are_not_passes(self):
        result = run_case(lambda: None)
        result.expectedFailures.append((None, "synthetic"))
        self.assertEqual(
            va.unittest_event("unit", result, expected=1)["result"], "incomplete"
        )

    def test_unexpected_success_invalidates_run(self):
        result = run_case(lambda: None)
        result.unexpectedSuccesses.append(None)
        self.assertEqual(
            va.unittest_event("unit", result, expected=1)["result"], "fail"
        )

    def test_rejects_bad_inputs(self):
        result = run_case(lambda: None)
        for name, source, count in [
            ("unit", result, True),
            ("../logs", result, 1),
            ("a", {}, 1),
            ("a", result, -1),
        ]:
            with self.assertRaises(ValueError):
                va.unittest_event(name, source, expected=count)

    def test_real_example(self):
        raw = subprocess.check_output(
            [sys.executable, "-IB", str(ROOT / "examples/unittest_demo.py")]
        )
        self.assertEqual(
            [json.loads(line)["verdict"] for line in raw.splitlines()],
            ["contradicted", "insufficient", "supported"],
        )
