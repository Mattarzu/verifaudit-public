# Contributing to VerifAudit

A useful report starts with the smallest invented sequence of events that produces a surprising verdict.

1. Replace all project and suite names with generic labels such as `unit` and `integration`.
2. Include the expected verdict, the observed verdict and the Python version.
3. Keep transcripts, production logs, credentials, customer data and private links out of issues, patches and examples.
4. For a code change, add a regression test and run `python3 -B -m unittest -v test_verifaudit`.

Before submitting, review every file in the diff. Generated caches and local configuration do not belong in this project.
