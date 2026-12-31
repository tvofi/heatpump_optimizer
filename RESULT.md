COMPLETE: all eight jobs' commands run once on one 4-vCPU box; the set's wall time is about 229 minutes, so a test machine is not justified by this measurement. Red results are recorded, not judged.

# time-full-set: round-12 measurement

Base: origin/main at dfbf802919299ce411797f86236c64797bddbb83 (detached, full history fetched).

## 1. Machine

- CPU: Intel Xeon Processor, 2.10 GHz, 4 vCPU
- Memory: 15 GiB, no swap
- Load before start: 0.18 (1 min)
- Python 3.14.7; numpy 2.5.5; node 22.24; strace present
- Browser: Chromium preinstalled (Playwright), not the CI `pwlane` install

## 2. The eight jobs in .github/workflows/tests.yml and their commands

| job (tests.yml) | command run here | runs outside GitHub? |
|---|---|---|
| fast (4 shards in CI) | `RUN_PART=fast GATE_SCOPE=full ./tests/run.sh`, unsharded | yes; sharding not exercised |
| closures | `GOLDEN_REF=HEAD^1 ./tests/derive_closures.sh --out-dir <dir> --record-only` (full arm) | yes (Linux + strace) |
| coverage | `tools/coverage/coverage_tree.sh fast` with `W5P_WORK` set | yes, needs the tracer venv (`tests/requirements-coverage.txt`) |
| coverage-ratchet | `python3 -I -S tests/coverage_ratchet.py --coverage <out>/coverage.json` | yes, after coverage |
| mutation | `python3 tests/mutation_table.py --scope changed --base origin/main --max 10 --jobs 3 --budget-minutes 120` | yes |
| typing | `.venv-typing` from `tests/requirements-typing.txt` (hash-pinned), then `tests/typing_ruler.py --mypy --emit <file>` | yes |
| browser (card/browser lane) | `node tests/card_browser.mjs` | yes |
| ci-ratchet | `python3 -I tests/ci_ratchet.py --self-test` | self-test only; `--gather` and grading read GitHub run artifacts and the Actions API, so they cannot run outside GitHub |

## 3. Run

The first pass ran `fast` and `closures` alone, then coverage, mutation and typing side by side, then browser and the ci-ratchet self-test side by side. `coverage` failed at once: the tracer (`coverage`) was not installed on this box. It was re-run in its own venv built from `tests/requirements-ci.txt` and `tests/requirements-coverage.txt`, then coverage-ratchet was run on its output. The `coverage` and `coverage-ratchet` rows below are the first attempt; the retry rows follow.

| command | start (UTC) | end (UTC) | minutes | rc |
|---|---|---|---|---|
| fast (`run.sh`, incl. stress alone) | 2026-12-30 20:47:07 | 2026-12-30 22:46:36 | 119.5 | 1 |
| closures (`derive_closures.sh`) | 2026-12-30 22:46:36 | 2026-12-30 23:53:30 | 66.9 | 0 |
| coverage (first attempt, tracer missing) | 2026-12-30 23:53:30 | 2026-12-30 23:53:30 | 0.0 | 2 |
| coverage-ratchet (first attempt, no coverage.json) | 2026-12-30 23:53:30 | 2026-12-30 23:53:30 | 0.0 | 1 |
| mutation (empty scope) | 2026-12-30 23:53:30 | 2026-12-30 23:53:34 | 0.1 | 0 |
| typing (install + ruler) | 2026-12-30 23:53:30 | 2026-12-30 23:54:16 | 0.8 | 0 |
| ci-ratchet self-test | 2026-12-30 23:54:16 | 2026-12-30 23:54:16 | <0.1 | 0 |
| browser (`card_browser.mjs`) | 2026-12-30 23:54:16 | 2026-12-30 23:59:48 | 5.5 | 0 |
| coverage venv (install) | 2026-12-31 00:00:02 | 2026-12-31 00:00:08 | 0.1 | 0 |
| coverage (retry) | 2026-12-31 00:00:08 | 2026-12-31 00:36:20 | 36.2 | 0 |
| coverage-ratchet (retry) | 2026-12-31 00:36:20 | 2026-12-31 00:36:20 | <1 | 0 |

- Sum of the command minutes (retry included, first-attempt rows at zero): about 229 minutes.
- Wall time of the whole set, including the venv install and the coverage retry: 2026-12-30 20:47:07 to 2026-12-31 00:36:20, about 229 minutes (3 h 49 min).
- Wall time of the first pass alone, excluding the coverage retry: 20:47:07 to 23:59:48, about 193 minutes.
- Which command decides the wall time: `fast`, at 119.5 minutes, run alone because `run.sh` runs `tests/stress.py` alone inside it. `closures` (66.9 minutes, also alone) is second. Together they are about 186 minutes of the sum.
- The side-by-side group did not run in parallel in practice: coverage failed at once, so the three commands in that group were short. The sum therefore is close to the wall time.

## 4. Red results (recorded, not judged)

- `fast`: 2 scripts failed, `tests/golden.py` (rc 1) and `tests/stress.py` (rc 1). The run log names both.
- Coverage retry, which ran the suite under the tracer: `tests/plan_view.py`, `tests/golden.py` and `tests/entities.py` exited 1 inside the measurement. Coverage's own rc was 0 and it wrote `coverage.json`; coverage-ratchet then passed ("COVERAGE RATCHET PASSED").
- `typing`: all 9 typing-ruler checks passed.
- `browser`: all browser checks passed.
- `ci-ratchet --self-test`: 90 checks, 0 failed.
- `mutation`: "MUTATION TABLE PASSED (empty scope)". The diff against origin/main is empty, so no mutant ran; this is not a measure of mutation time.

## 5. What was not run, and what the numbers do not show

- The four CI shards of `fast` were not run separately; the run was unsharded. The CI wall time for `fast` will be shorter than 119.5 minutes, but this run did not measure by how much.
- `mutation-pins` (the shard matrix that follows `mutation`) was not run.
- `ci-ratchet --gather` and the grading step were not run; they need GitHub run artifacts.
- The `browser` job's `pwlane` install was replaced by the preinstalled Chromium.
- The other `tests.yml` jobs (arch-instrument, briefs, nightly-ha, replay, setup-outcomes, closures-autofix, and the rest) were not in the eight and were not run.
- No mutation was run, so the mutation time is not measured.

## 6. Decision

The test machine is worthwhile for round 13 only if a full set takes under about 90 minutes. On this 4-vCPU box the set took about 229 minutes, and `fast` alone takes 119.5 minutes. That does not meet the bar. A sharded `fast` and a non-empty mutation scope would change the numbers, and neither was measured here, so a second measurement is needed before a machine is built.
