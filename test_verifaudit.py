import io
import json
import unittest
from pathlib import Path

import verifaudit as va


class EvidenceTests(unittest.TestCase):
    def check_raw(self, raw, code, verdict):
        out = io.StringIO()
        self.assertEqual(va.main(io.BytesIO(raw), out), code)
        result = json.loads(out.getvalue())
        self.assertEqual(result["verdict"], verdict)
        return result

    def check_events(self, events, code, verdict, required=("unit",)):
        raw = json.dumps(
            {"required": required, "events": [*events, {"claim": "all_passed"}]}
        )
        return self.check_raw(raw.encode(), code, verdict)

    def test_examples(self):
        folder = Path(__file__).parent / "examples"
        for name, code, verdict in [
            ("after-edit", 2, "insufficient"),
            ("contradicted", 1, "contradicted"),
            ("supported", 0, "supported"),
        ]:
            with self.subTest(name=name):
                self.check_raw((folder / (name + ".json")).read_bytes(), code, verdict)

    def test_one_current_failure_is_enough(self):
        self.check_events(
            [{"suite": "unit", "result": "fail"}], 1, "contradicted", ("unit", "api")
        )

    def test_edited_failure_is_outdated(self):
        report = self.check_events(
            [{"suite": "unit", "result": "fail"}, {"change": "code"}], 2, "insufficient"
        )
        self.assertEqual(report["suites"]["unit"], "stale")

    def test_latest_attempt_wins(self):
        for last, code, verdict in [
            ("incomplete", 2, "insufficient"),
            ("fail", 1, "contradicted"),
            ("pass", 0, "supported"),
        ]:
            with self.subTest(last=last):
                self.check_events(
                    [
                        {"suite": "unit", "result": value}
                        for value in ["pass", "fail", last]
                    ],
                    code,
                    verdict,
                )

    def test_missing_evidence(self):
        self.check_events([], 2, "insufficient")

    def test_invalid_suite_list(self):
        for required in [[], ["unit", "unit"], ["a/b"], ["bad\nname"], [False], "unit"]:
            with self.subTest(required=required):
                self.check_events([], 2, "invalid", required)

    def test_unrecognized_events(self):
        for event in [
            None,
            [],
            {"claim": "all_passed"},
            {"change": "unspecified"},
            {"suite": "other", "result": "pass"},
            {"suite": "unit", "result": True},
            {"suite": "unit", "result": "pass", "text": "unused"},
        ]:
            with self.subTest(event=event):
                self.check_events([event], 2, "invalid")

    def test_malformed_and_duplicate_input(self):
        for raw in [
            b"",
            b"\xff",
            b'{"required":["unit"],"events":[]}',
            b'{"required":["unit"],"events":[{"suite":"unit","result":"pass"}]}',
            (
                b'{"required":["unit"],"events":[{"suite":"unit","result":"fail",'
                b'"result":"pass"},{"claim":"all_passed"}]}'
            ),
        ]:
            with self.subTest(raw=raw):
                self.assertEqual(
                    self.check_raw(raw, 2, "invalid"), {"verdict": "invalid"}
                )

    def test_oversized_valid_document(self):
        raw = (Path(__file__).parent / "examples/supported.json").read_bytes()
        self.check_raw(raw + b" " * va.MAX_BYTES, 2, "invalid")


if __name__ == "__main__":
    unittest.main()
