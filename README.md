# VerifAudit

**Did every required test suite pass after the last code change?** VerifAudit checks that claim against an ordered JSON record. It reports the latest result for each required suite and explains which evidence is missing or out of date.

[Interactive demo · English / Español](https://mattarzu.github.io/verifaudit-public/) · [Offline HTML](docs/index.html) · [Real unittest example](examples/unittest_demo.py) · [Changelog](CHANGELOG.md)

A developer runs the unit and integration tests. Both pass. Then they edit the code and rerun only the unit tests. The old integration result still exists, but it cannot support the new claim. Try that case in a terminal with Python 3.11 or newer. No installation or network connection is required.

```sh
python3 verifaudit.py < examples/after-edit.json
```

```json
{"suites": {"integration": "stale", "unit": "pass"}, "verdict": "insufficient"}
```

## Find the missing run

Try **Integration passes** in the demo, then **Edit code**. Both passes are now outdated. To reproduce a scenario locally, expand the JSON panel and save the input. You can also download [the HTML file](docs/index.html) with GitHub's download button and open it offline. The demo uses fictional events and has no upload form.

```sh
python3 verifaudit.py --explain < examples/after-edit.json
```

```json
{
  "verdict": "insufficient",
  "suites": {"integration": "stale", "unit": "pass"},
  "evidence": {
    "last_change": 3,
    "last_run": {"integration": 2, "unit": 4},
    "needs_run": ["integration"]
  }
}
```

The last integration result is event 2, before edit 3. Run integration again. If you edit the code to fix a failure, rerun every required suite. Event numbers start at 1 and `null` means there is no recorded event. The `needs_run` list follows the declared order and includes every suite without a current pass. Without `--explain`, the command keeps its original output. Invalid records never return evidence details.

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

## Use Python's unittest

Run `python3 -B examples/unittest_demo.py`. The example makes a deliberately failing assertion, records a simulated edit, then runs a corrected assertion. The three verdicts are `contradicted`, `insufficient` and `supported`. The example exits normally after printing all three. Use the checker CLI for exit codes.

In your own Python runner, create a fresh result object for each suite and count the tests before running them.

```python
import unittest
from verifaudit import unittest_event

def collect(suite):
    expected = suite.countTestCases()
    result = unittest.TestResult()
    suite.run(result)
    return unittest_event("unit", result, expected=expected)
```

Append the returned event to your record. Call the helper only after the suite returns normally. For an interrupted run, supply `incomplete` yourself. A failure, error or unexpected success yields `fail`. A skip, expected failure, stop request, empty suite or count mismatch yields `incomplete` unless a failure takes precedence. Only the label and status leave the helper. Keep the original result object and any tracebacks local.

## Trust boundary

The checker accepts normalized results supplied by the caller. It cannot establish whether a test actually ran, detect omitted changes, or decide which suites a project needs. It does not parse raw agent transcripts, execute commands from the input, or contact external services. Output includes the suite labels you supply.

## Run the tests

```sh
python3 -B -m unittest -v
```

Optionally run `node demo_parity.cjs` with Node.js 18+ and Python on your path. It checks the example controls with a simulated document and compares the browser logic with Python over all 1,365 sequences of zero through five button events. It does not check visual layout.

## Guía breve en español

Abrí la [demo interactiva](https://mattarzu.github.io/verifaudit-public/) y elegí «Integración pasa». Después tocá «Editar código». Verás por qué hay que repetir ambas pruebas. Para probarlo sin conexión, descargá [el archivo HTML](docs/index.html). La demo usa datos ficticios. Para ejecutar pruebas reales, usá `python3 -B examples/unittest_demo.py`.

Ejecutá `python3 verifaudit.py --explain < examples/after-edit.json`. El campo `needs_run` indica que falta repetir las pruebas de integración después del último cambio. Para usar tu propio ejemplo, declarás las pruebas requeridas, registrás los resultados en orden y cerrás con la afirmación de que todas pasaron. Solo el código de salida 0 respalda esa afirmación con la evidencia recibida.

[How to contribute](CONTRIBUTING.md) · [Apache-2.0 license](LICENSE)

## License

Este proyecto se distribuye bajo la [Apache License 2.0](LICENSE). Los nombres y logotipos no están incluidos en esa licencia; ver [marcas](TRADEMARKS.md).

Las versiones anteriores conservan su licencia previa (MIT). Desde este cambio, el proyecto se publica bajo Apache-2.0. / Earlier versions remain under their previous license (MIT); from this change onward, the project is licensed under Apache-2.0.
