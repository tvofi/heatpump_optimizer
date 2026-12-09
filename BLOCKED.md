Question: R11-HOTFIX-CODESCAN-CARRIED-P2's carry is already closed at its merge base 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab by #4199 (merge b41ca1724e, commit e2b49cb85b). May the orchestrator close this group as done with no pull request? There is nothing to build, and an empty handoff would open an empty pull request.

Refusing condition: the brief says "Re-measure at your merge base". The re-measure finds no defect, so step 2 (failing test first) has no test that can fail.

Measurement (the probe is out of tree; it imports tools/ci/codescan_wait.py from each tree and calls `settled(rows, run_started)` on the three codeql legs of run 48272629671 attempt 3, completed success with `steps: []`):
- at b41ca1724e^1 (before #4199): carried over (started_at before run_started_at 2026-12-09T11:06:14Z), `steps: []`: settled=False  <- the carried defect
- at 84b68dc994 (base): same input: settled=True
- null control at both ends: the same legs read against their own attempt's run_started_at 2026-12-09T09:39:25Z (mid-write): settled=False
- `PYTHONPATH=tests/hastub python3 tools/ci/codescan_wait.py --self-test` at base: `codescan_wait self-test: 28 checks, 0 failed`. Checks 25 to 27 pin the real `steps: []` listings and their nulls.

Not pushed: handoff/r11-hotfix-codescan-carried-p2 (there is no code beyond the base) and handoff-body (no body without a head).
