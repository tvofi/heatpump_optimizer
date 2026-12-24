VERDICT: PASS

# ciproxy-batchb-139858e6-typing

Head: 139858e66b6d99e83b0952e17694190f6b140898 (refs/heads/handoff-wip/r12-batch-b-lm, detached, no merge)
Main: dc1c212439389e7d4ab7e29e49026b847fb2b64c (full history fetched)
Interpreter: Python 3.14.7; PYTHONPATH=tests/hastub; homeassistant never installed.

Planned commands, with rc:
1. pip install --require-hashes --no-deps -r tests/requirements-typing.txt (typing venv) -- rc 0
2. tests/typing_ruler.py --mypy -- rc 0 (mypy 2.4.1, homeassistant-stubs 2026.9.3; ALL 9 typing-ruler checks PASSED)
3. tests/features_surface.py -- rc 0 (ALL 963 FEATURE CHECKS (surface) PASSED)
4. tests/features_inputs.py -- rc 0 (ALL 244 FEATURE CHECKS (inputs) PASSED)

Note on steps 3 and 4: the first run used the typing venv, which lacks scipy, and both scripts stopped at import with ModuleNotFoundError: scipy (rc 1, no checks run). They were re-run with the CI venv (scipy 1.18.1, numpy 2.5.5, no homeassistant), where both passed. The first-run rc 1 is recorded here; the logs of the CI-venv run are the result.

Red checks: none in typing_ruler, features_surface or features_inputs.

Note on the stop-hook lint seen on this box: policy_lint reported six [citations] errors at tools/audit/README.md lines 292-299 (wave-1b-groups.json, wave-2-groups.json, wave-3-groups.json, web-phase0.js, triage-quiet-judges.json, round2/HARNESSES.md not in the tree). Not part of this brief's commands; recorded, not changed, on this read-only seat.

Publication note: the logs are published in full, with one change. Box path prefixes in the tracebacks and the pip notice are rewritten to repository-relative form (./ prefix). No other text is altered.
