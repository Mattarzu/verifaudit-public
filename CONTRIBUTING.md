# Contributing to VerifAudit

A useful report starts with the smallest invented sequence of events that produces a surprising verdict.

1. Replace all project and suite names with generic labels such as `unit` and `integration`.
2. Include the expected verdict, the observed verdict and the Python version.
3. Keep transcripts, production logs, credentials, customer data and private links out of issues, patches and examples.
4. For a code change, add a regression test and run `python3 -B -m unittest -v`. When changing demo behavior, also run `node demo_parity.cjs`.

## Try it with your own tests

To report a real trial, include the public revision tested, the runner version and whether the rerun list matched what you needed. Give one example of a useful result or a confusing message. If the integration helped in another public project, you can link the public change with its maintainer's permission. A local experiment is welcome even without a link. Use invented events for any reproduction.

Before submitting, review every file in the diff. Generated caches and local configuration do not belong in this project.
