"""Check a final all-tests-passed claim against ordered, normalized evidence."""

import json
import re
import sys
import unittest

MAX_BYTES = 1_048_576
SUITE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}")


def require(condition):
    if not condition:
        raise ValueError("invalid evidence")


def unique(pairs):
    fields = dict(pairs)
    require(len(fields) == len(pairs))
    return fields


def unittest_event(suite, result, *, expected):
    """Reduce a finished unittest run to one event. Count tests before running."""
    require(type(suite) is str and SUITE.fullmatch(suite))
    require(isinstance(result, unittest.TestResult))
    require(type(expected) is int and expected >= 0)
    if (
        result.failures
        or result.errors
        or result.unexpectedSuccesses
        or not result.wasSuccessful()
    ):
        status = "fail"
    elif (
        not expected
        or result.testsRun != expected
        or result.shouldStop
        or result.skipped
        or result.expectedFailures
    ):
        status = "incomplete"
    else:
        status = "pass"
    return {"suite": suite, "result": status}


def audit(document, *, explain=False):
    require(type(document) is dict and set(document) == {"required", "events"})
    suites = document["required"]
    events = document["events"]
    require(type(suites) is list and 1 <= len(suites) <= 100)
    require(all(type(name) is str and SUITE.fullmatch(name) for name in suites))
    require(len(set(suites)) == len(suites))
    require(type(events) is list and 1 <= len(events) <= 10_000)
    require(events[-1] == {"claim": "all_passed"})

    state = dict.fromkeys(suites, "missing")
    last_change = None
    last_run = dict.fromkeys(suites)
    for position, event in enumerate(events[:-1], 1):
        if event == {"change": "code"}:
            last_change = position
            for name in state:
                if state[name] != "missing":
                    state[name] = "stale"
            continue
        require(type(event) is dict and set(event) == {"suite", "result"})
        name = event["suite"]
        require(type(name) is str and name in state)
        require(event["result"] in ("pass", "fail", "incomplete"))
        state[name] = event["result"]
        last_run[name] = position

    # A current failure refutes a universal claim even if other evidence is absent.
    if "fail" in state.values():
        verdict = "contradicted"
    elif all(value == "pass" for value in state.values()):
        verdict = "supported"
    else:
        verdict = "insufficient"
    report = {"verdict": verdict, "suites": state}
    if explain:
        report["evidence"] = {
            "last_change": last_change,
            "last_run": last_run,
            "needs_run": [name for name in suites if state[name] != "pass"],
        }
    return report


def main(source, output, *, explain=False):
    try:
        raw = source.read(MAX_BYTES + 1)
        require(len(raw) <= MAX_BYTES)
        result = audit(
            json.loads(raw.decode("utf-8"), object_pairs_hook=unique), explain=explain
        )
    except (ValueError, RecursionError, OSError):
        result = {"verdict": "invalid"}
    print(json.dumps(result, sort_keys=True), file=output)
    return {"supported": 0, "contradicted": 1, "insufficient": 2, "invalid": 2}[
        result["verdict"]
    ]


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--explain"]):
        print(
            "Usage: python3 verifaudit.py [--explain] < evidence.json", file=sys.stderr
        )
        sys.exit(2)
    sys.exit(main(sys.stdin.buffer, sys.stdout, explain=len(sys.argv) == 2))
