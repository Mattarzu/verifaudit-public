# Changelog

## Evidence details and interactive example

- Run `python3 verifaudit.py --explain` to locate the latest code change and each test attempt by event number. The default JSON and exit codes stay unchanged.
- Convert a completed Python `unittest` result to a suite event with `unittest_event`. Empty runs, skips and incomplete counts cannot support a passing claim.
- Try the English or Spanish [interactive example](docs/index.html). The browser uses fictional events. A separate [Python example](examples/unittest_demo.py) runs real assertions.

## Initial public version

- Check a single final claim against ordered JSON evidence.
- Include three example records and a dependency-free Python test suite.
