# VerifAudit

**Did every required test suite pass after the last code change?** VerifAudit checks that claim against an ordered JSON record. It reports the latest result for each required suite and explains which evidence is missing or out of date.

A developer runs the unit and integration tests. Both pass. Then they edit the code and rerun only the unit tests. The old integration result still exists, but it cannot support the new claim. Try that case in a terminal with Python 3.11 or newer. No installation or network connection is required.

```sh
python3 verifaudit.py < examples/after-edit.json
```

```json
{"suites": {"integration": "stale", "unit": "pass"}, "verdict": "insufficient"}
```

## Try the three examples

| Input | What happened | Verdict | Exit |
| --- | --- | --- | --- |
| [After an edit](examples/after-edit.json) | Only one suite ran again | `insufficient` | 2 |
| [Current failure](examples/contradicted.json) | Integration failed | `contradicted` | 1 |
| [Successful rerun](examples/supported.json) | Both suites passed after the fix | `supported` | 0 |

## Write an evidence record

Use one JSON object per invocation. Declare the required suites before recording any results.

```json
{
  "required": ["unit"],
  "events": [
    {"suite": "unit", "result": "pass"},
    {"claim": "all_passed"}
  ]
}
```

- List between 1 and 100 distinct suite names. Use short, non-sensitive labels of up to 64 characters. Start with an ASCII letter or digit. Subsequent characters may also include dots, underscores and hyphens.
- Record events in chronological order. The most recent attempt for a suite replaces earlier results. Use `incomplete` for a skipped, interrupted or otherwise inconclusive run.
- Add `{"change": "code"}` after each code change. All previous results become stale. Suites with no evidence stay missing.
- End with exactly one `{"claim": "all_passed"}`. A current failure takes precedence over missing evidence. Only current passes for every required suite support the claim.
- Malformed input returns `invalid` with exit code 2. Input is limited to 1 MiB of UTF-8 and 10,000 events including the claim. Duplicate JSON keys, unknown fields and undeclared suites are rejected.

## Trust boundary

The checker accepts normalized results supplied by the caller. It cannot establish whether a test actually ran, detect omitted changes, or decide which suites a project needs. It does not parse raw agent transcripts, execute commands from the input, or contact external services. Output includes the suite labels you supply.

## Run the tests

```sh
python3 -B -m unittest -v test_verifaudit
```

## Guía breve en español

Ejecutá `python3 verifaudit.py < examples/after-edit.json`. El resultado indica que falta repetir las pruebas de integración después del último cambio. Para usar tu propio ejemplo, declarás las pruebas requeridas, registrás los resultados en orden y cerrás con la afirmación de que todas pasaron. Solo el código de salida 0 respalda esa afirmación con la evidencia recibida.

[How to contribute](CONTRIBUTING.md) · [MIT license](LICENSE)
