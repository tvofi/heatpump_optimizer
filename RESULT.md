# ciproxy-4921-00b4f850-equal-time: #4921, bit-equal figures and timing

before=2d61546575832f24fb19e2de2c0628cff9830853
after=00b4f85047b6733d99947789b49ff6c120d43c80
equal: yes (decompressed JSON of both dumps is byte-identical; the gzip bytes differ only in the gzip header)
first difference: none

## Planned commands and rc

| step | command | rc |
|---|---|---|
| a | dump live_vectors(4) and vector.measure(calibrate.REPO) as sorted JSON, before | 0 |
| a | same dump, after | 0 |
| a | cmp of decompressed dumps | equal |
| b | python3 tests/arch_score.py, before | 0 (ALL 602 PASSED) |
| b | python3 -m coverage run tests/arch_score.py, before | 0 (ALL 602 PASSED) |
| b | python3 tests/arch_score.py, after | 0 (ALL 603 PASSED) |
| b | python3 -m coverage run tests/arch_score.py, after | 0 (ALL 603 PASSED) |

## Times (wall clock, this box; CPU not captured)

| checkout | leg | wall |
|---|---|---|
| before | arch_score.py | not recorded (the run's start time was not captured; /usr/bin/time is absent on this box) |
| before | arch_score.py under coverage | 2341 s |
| after | arch_score.py | 1866 s |
| after | arch_score.py under coverage | 1869 s |
| before/after | dump (live_vectors + measure) | not timed separately; both finished within roughly 2 h of wall clock, including a first failed attempt |

Targets on GitHub's machine: arch-instrument under 40 min, coverage under 75 min. This box is not GitHub's machine, so these numbers are not a pass or fail against those targets.

## Check counts and FAIL lines

- before: 602 checks, 0 FAIL lines, 0 tracebacks
- after: 603 checks, 0 FAIL lines, 0 tracebacks
- The one extra check in after is: "the flat walk yields ast.walk's nodes, in its order, over every module".
- No FAIL line in any log, so no FAIL line is inherited or new.

## Deviations from the brief (stated, not hidden)

1. The coverage leg is not the coverage job's own invocation. The CI `coverage` job (.github/workflows/tests.yml, "Measure the tree") runs `tools/coverage/coverage_tree.sh fast` (or the w5-partition variant) and never runs tests/arch_score.py under coverage. The arch pair runs in `arch-instrument` via `RUN_PART=arch ./tests/run.sh` without coverage. This job ran `python3 -m coverage run tests/arch_score.py` with tests/requirements-coverage.txt installed (cov-install rc=0), with PYTHONPATH=tests/hastub, as the brief's literal command asks.
2. The arch legs ran `python3 tests/arch_score.py` as the brief says, not through tests/run.sh with RUN_PART=arch.
3. The first dump attempt failed (a multiprocessing spawn re-import of the script without a __main__ guard). It was fixed and rerun; the published dumps are from the rerun.
4. The coverage package was installed in the gap after the before-arch leg ended, so the timed before-arch leg was not disturbed by it.
5. Run order was before-arch, before-cov, after-arch, after-cov, one at a time.

## Verdict

Equal, no FAIL in any log, after has one more check than before. Per the verdict rule (equal and no new FAIL): PASS, subject to deviation 1 for the coverage leg.

VERDICT: PASS
