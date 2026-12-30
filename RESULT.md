VERDICT: PASS (all seven scripts and the mutation table exit 0; the mutation table ran an empty pool)

# m2-suite-d result

Head: 9e0e1697e44ccbc84a8b5af4095840bd53213c43 (refs/heads/handoff-wip/r12-m2-three-reds), checked out in a clean detached worktree.
GOLDEN_MODE=drift, GOLDEN_REF=e6494df9f1ae41f006d10eac922fbf4f9bd0d47b (merge-base with origin/main).
Interpreter /opt/hpo/venv-ci/bin/python (Python 3.14.7), PYTHONPATH=tests/hastub, PYTHONDONTWRITEBYTECODE=1, one BLAS thread per script.
Scripts ran four at a time, each with its own output file, exit code taken directly (no pipe).

| script | rc | seconds | checks (count of `ok` lines) | last line |
|---|---|---|---|---|
| tests/features_surface.py | 0 | 157 | 1460 | ALL 1460 FEATURE CHECKS (surface) PASSED |
| tests/config_flow_steps.py | 0 | 74 | 1389 | ALL 1389 checks PASSED |
| tests/features_model.py | 0 | 402 | 1205 (script prints 1167) | ALL 1167 FEATURE CHECKS (MODEL SEAM) PASSED |
| tests/features_dhw.py | 0 | 376 | 253 | ALL 253 FEATURE CHECKS (DHW SEAM) PASSED |
| tests/features_actuation.py | 0 | 252 | 739 | ALL 739 FEATURE CHECKS (ACTUATION SEAM) PASSED |
| tests/features_inputs.py | 0 | 97 | 400 | ALL 400 FEATURE CHECKS (inputs) PASSED |
| tests/optimality.py | 0 | 219 | 116 | ALL 116 OPTIMALITY CHECKS PASSED |
| tests/mutation_table.py --scope changed --base origin/main --max 0 | 0 | 6 | 0 | MUTATION TABLE PASSED (empty pool) |

The "checks" column counts `  ok` lines. features_model prints a total of 1167 but 1205 `ok` lines; the printed total is the script's own figure and was not reconciled.

## FAIL lines

None. No script printed a FAIL line and none was red, so no red script was re-run alone and none was run at origin/main dfbf802919 for comparison.

## Tracebacks inside passing runs

features_surface.py (1 traceback block) and features_actuation.py (about 50 traceback blocks) print Python tracebacks while exiting 0. They come from checks that inject a disk-full OSError into the store save path and from the solve pipeline. These are not counted as failures, and I did not verify each block against the test that produced it.

## Mutation table: the pool was empty

`tests/mutation_table.py --scope changed --base origin/main --max 0` reported 20 production files changed by the diff, 13548 candidate sites, and "no mutant is both generatable and drivable". It therefore ran zero mutants and passed vacuously. It gives no mutation evidence for this head.

## Not run

- The scripts' full-suite counterparts and any other test script beyond the eight named in the brief.
- Intermediate 15-minute checkpoints: the whole run took about 10 minutes, so this result was published once, at the end.
- The comms heartbeat and inbox (ADDENDUM at d2e58d5787efa01e760eb13a35a5adafc7827c7f): not run. The brief does not depend on it, and the inbox is a remote command channel that I did not wire up in this run.
- The review evidence file (ev/HEAD.txt) and the carry lines: this is a test job, not a review.
- No push to any ref but probe/pre-t-m2-suite-d. No pull request, no repair.

## Decision

On this evidence, nothing in the seven scripts reds at 9e0e1697e44ccbc84a8b5af4095840bd53213c43, so these results do not block the late-repairs merge. The mutation gate is the exception: it has no evidence here.
