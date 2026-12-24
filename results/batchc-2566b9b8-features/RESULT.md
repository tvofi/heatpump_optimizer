VERDICT: PASS

# Batch C code-final: features scripts (ciproxy-batchc-2566b9b8-features)

- Head: 2566b9b875c265c57adfe1d76c4a1964a90e7d49 (refs/heads/handoff-wip/r12-batch-c-work), detached
- Base of comparison: main dc1c212439389e7d4ab7e29e49026b847fb2b64c
- Environment: PYTHONPATH=tests/hastub; homeassistant not installed. Python 3.14.7.
- Read-only: no pull request, no branch push other than this result ref.

## Planned commands (all run, all rc 0)

- `tests/features.py` rc=0 — ALL 6488 FEATURE CHECKS PASSED
- `tests/features_plan.py` rc=0 — ALL 448 FEATURE CHECKS (PLAN SEAM) PASSED
- `tests/features_actuation.py` rc=0 — ALL 325 FEATURE CHECKS (ACTUATION SEAM) PASSED
- `tests/features_cycle.py` rc=0 — ALL 28 FEATURE CHECKS (CYCLE SEAM) PASSED
- `tests/features_dhw.py` rc=0 — ALL 60 FEATURE CHECKS (DHW SEAM) PASSED
- `tests/features_inputs.py` rc=0 — ALL 254 FEATURE CHECKS (inputs) PASSED
- `tests/features_model.py` rc=0 — ALL 617 FEATURE CHECKS (MODEL SEAM) PASSED
- `tests/features_surface.py` rc=0 — ALL 1122 FEATURE CHECKS (surface) PASSED

Scripts run: tests/features.py, tests/features_plan.py, then every other tests/features_*.py in the tree (actuation, cycle, dhw, inputs, model, surface). Total: 6488 + 448 + 325 + 28 + 60 + 254 + 617 + 1122 checks, all passing.

## Red checks

None. No FAIL lines in any log.

## Notes

- Scripts were run in one detached pass, not pushed after each script; this record is the first publish.
- Logs are published in full. The only change: the checkout-root prefix of the traceback paths is rewritten to `./`, so no box path is published. Line counts are otherwise unchanged.
- The red-history lint: boxlint in place, skip UNCHECKED; not a pass or finding here.

## Files

- `scripts.tsv`: script, rc
- `logs/<script>.log`: full output of each script
