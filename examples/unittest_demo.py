"""Demonstrate how a real unittest run supports a claim or exposes a failure."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verifaudit import audit, unittest_event


def record(actual):
    def check_total():
        unittest.TestCase().assertEqual(actual, 4)

    tests = unittest.TestSuite([unittest.FunctionTestCase(check_total)])
    expected = tests.countTestCases()
    result = unittest.TestResult()
    tests.run(result)
    return unittest_event("unit", result, expected=expected)


if __name__ == "__main__":
    claim = {"claim": "all_passed"}
    # The edit event is supplied explicitly. The assertions run for real.
    events = [record(3)]
    for step in ["before_fix", "after_change", "after_rerun"]:
        if step == "after_change":
            events.append({"change": "code"})
        if step == "after_rerun":
            events.append(record(2 + 2))
        report = audit({"required": ["unit"], "events": [*events, claim]}, explain=True)
        print(json.dumps({"step": step, **report}, sort_keys=True))
