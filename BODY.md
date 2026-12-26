Under a freeze exception: main's instrument self-test job was cut at its 150 minute limit (CI job 160470236138). The mutants of `tools/audit/seat/round_metrics_selftest.py` ran one after another; they now run one per forked worker, a worker per CPU. The pool is the one `fold()` in `tools/ci/selftest_scope.py` already used, shared as `fork_map`, with the same mutants, the same verdict lines in the same order and the same time limits. `fork_map` uses `ProcessPoolExecutor`, so a worker that dies raises `BrokenProcessPool`; the former `multiprocessing.Pool` would have waited for its result.

The trace-rule mutants (`tools/ci/selftest_scope_mutants.sh`) are unchanged: that script already starts its mutants in parallel batches, and it is shell, so it cannot use this pool.

The round-metrics step now reads `tools/ci/selftest_scope.py`; `tools/ci/selftest_closures.json` gains that one read (`record --step round-metrics`, then `absorb`). Review is a delta on 7d86524ff1.

## Head

7eb934e19387a2cb25c039326af0b62ceb658aa3 (base 7d86524ff12e01a0638d0a2e7656a60f1308acfa). The timings and planted runs below were taken at 839ab04177, whose only difference from this head is that table line.

## Mutation proof

- A planted surviving mutant (an identity substitution added to `MUTANTS`): last line `round_metrics self-test: FAIL mutant planted survivor`, exit 1.
- A crashed worker (`os._exit(1)` inside the worker for one mutant): `concurrent.futures.process.BrokenProcessPool`, exit 1.
- `selftest_scope.py --self-test` holds `fork_map`'s item order and both crash kinds (a raise, a died worker): 188 checks, 0 failed.

## Null control

One 4 CPU box, `python3 -I tools/audit/seat/round_metrics.py --self-test`, alternating, base 7d86524ff1 against the change:

| run | before (s) | after (s) |
|---|---|---|
| 1 | 255.9 | 78.4 |
| 2 | 284.1 | 76.3 |
| 3 | 250.8 | 78.1 |

All six exit 0, and the outputs of run 1 before and after are identical (`diff`, 190 lines).

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
