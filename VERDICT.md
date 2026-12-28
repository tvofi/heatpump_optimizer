Fix review: blocked 21c033c7f2bee6c3894b23543dc502eec4aaa3b3

bus-nonce: 931e0106
Job: r12-post1500-w3-rev-and-ci-batch-i2-r7
Target: handoff/r12-batch-i2-r7 @ 21c033c7f2bee6c3894b23543dc502eec4aaa3b3

## Summary
- `tests/structure.py`: PASS (rc=0, `STRUCTURE RATCHET PASSED`)
- `tests/closure.py no-copies`: PASS (rc=0)
- `VERSION` / `manifest.json` / `RELEASE_NOTES.md` diff check: PASS (rc=0, untouched)
- `git merge-tree --write-tree origin/main HEAD`: FAIL (rc=1, content conflict in `tests/features_inputs.py`; `LEDGER-MERGE` resolved `tests/closures.json`)
- `tests/guard_pins.py`: FAIL (rc=1, `ImportError: cannot import name 'util' from 'homeassistant'` in `<venv-ci>`)

## Findings
- Note: Merge conflict against `origin/main` in `tests/features_inputs.py` must be resolved before landing. Carry: batch-i2-r8
- Note: `tests/guard_pins.py` failed to import `homeassistant.util` in the cloud CI venv; re-run in a clean environment with working HA stubs/deps. Carry: ci-env
- Note: Slow full test suites were deferred to stay within scoped review timeout. Carry: full-ci
