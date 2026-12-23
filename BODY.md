Closes the orphan `survivors.txt` consumer gap recorded in `R11-RCA-CLASS-I1` (`B3.5`) without automating survivor triage (`ci-autofix.md`).

- Adds `tools/audit/seat/mutant_router.py` (reusing `tests/mutation_table.py`'s `survivor_sites`, `anchor_sites`, `candidates`, `LISTED` and `tools/audit/seat/survivor_list.py`'s `TRIAGED`): parses `survivors.txt`, `mutation_table.py` text/JSON (`survived.json`, `tests/mutation_survivors.json`), and `mutant_run.py --diff`; excludes `survivor_triage` equivalents, `killed_by` pins, and stale file/line/anchor records; deduplicates txt+JSON twins; optionally filters with `--changed-files FILE`; ranks guards and branches before boundaries/clamps, control-flow deletions, and constants (`GUARD_OFF` > `EXCEPT_OFF` > `WHILE_OFF` > `BOOLOP` > `CMP_BOUND` > `CLAMP_DROP` > `RAISE_DEL` > `RETURN_DEL` > `CALL_DEL` > `CONST`); emits compact Markdown (`--format md`) or JSON (`--format json`) briefs capped at `--top` (default 5) per owning module; and fails closed (exit 2) on malformed lines or JSON shapes unless `--warn-malformed` is passed.
- Adds companion doc `tools/audit/seat/instruments/mutant_router.py.md` and registers it in `tools/audit/seat/INSTRUMENTS.md`.
- Adds the minimal `mutant-router` step to `.github/workflows/governance.yml` under `instrument-self-tests` (matching the existing `survivor-list` step). This workflow edit is required by `tools/audit/seat/selftest_wiring.py --check` (`SELF_TEST_RE`) so `ci_predict.py` and `body_push.sh` pass, and requires owner review at merge.
- Applies the two `INERT READS` entries predicted by `tools/pr/ci_predict.py --apply-inert` in `tests/closures.json` (`tests/class_ratchet.py`, `tests/entities.py`).

## Head

`a9b8ce732b1f9323bd6e7685f388617d143d2411` is this PR's head: the PR head `59e91e8a955884ec05f00e94a78e2fbad30bfe39` plus one commit, `a9b8ce73` (`ci: re-record the mutant-router self-test step`), which adds only the `mutant-router` entry to `tools/ci/selftest_closures.json`. Main merges cleanly (`git merge-tree --write-tree origin/main HEAD` exit 0).

4b5f50bf6e28155d44f687c855b600ed95b9356e

Base: `d7de0b05fb22349f9b7c58a4119450266cc92116` (`origin/main`).

## Mutation proof

Each single-line mutant applied to a temporary copy of `tools/audit/seat/mutant_router.py` and driven with `python3 -I <copy> --self-test` fails:

- `rank-reversed` (`-r.risk,` -> `r.risk,`): rc=1, 2 failed (`FAIL multi-module alpha keeps top-5 ranked guard/branch/boundary/clamp first`).
- `filter-disabled` (`if norm_changed is not None and rec.module not in norm_changed:` -> `if False and ...`): rc=1, 2 failed (`FAIL --changed-files filters cleanly to beta only`).
- `malformed-swallowed` (`if malformed and not args.warn_malformed:` -> `if False and ...`): rc=1, 2 failed (`FAIL malformed text line fails closed (rc=2, no silent zero)`).
- `equiv-ignored` (`if rec.equivalent:` -> `if False:`): rc=1, 1 failed (`FAIL dedups twin txt+json, drops ledger killed_by/equivalent and stale entries`).

## Null control

- Empty/comment-only input (`empty.txt`) and killed/triaged-equivalent-only driver log (`clean.txt`) emit 0 briefs with exit 0 in both JSON and Markdown formats (`mutant_router.py --self-test`).
- Empty `--changed-files` list filters out all 10 multi-module rows and emits 0 briefs (`filtered_out=10`, exit 0).
- At base `d7de0b05fb22349f9b7c58a4119450266cc92116`, `tools/audit/seat/mutant_router.py` did not exist and `selftest_wiring.py --check` reported `174 self-testing, 174 wired, 0 unwired`; with `mutant_router.py` added and before the `governance.yml` step, `selftest_wiring.py --check` exited 1 (`175 self-testing, 174 wired, 1 unwired`, `UNWIRED tools/audit/seat/mutant_router.py`).

## Figures

- `python3 -I tools/audit/seat/mutant_router.py --self-test` -> `mutant_router self-test: 15 checks, 0 failed` (rc=0)
- `python3 -I tools/audit/seat/mutant_router.py tests/mutation_survivors.json --format md` -> `# Mutant Survivor Briefs (40 module(s), 148/457 survivor(s) shown)` (rc=0)
- `python3 -I tools/audit/seat/selftest_wiring.py --check` -> `selftest_wiring: 175 self-testing, 175 wired, 0 unwired`, `selftest_wiring: 0 index gap(s)` (rc=0)
- `python3 -I tools/ci/selftest_scope.py --self-test` -> `selftest_scope self-test: 185 checks, 0 failed` (rc=0; `145 steps`)
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD` (rc=0)
- `PYTHONPATH=tests/hastub python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (rc=0)
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against d7de0b05fb22` (rc=0)
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` -> `MODE: SCOPED -- 3 script(s) run, 41 scoped out` (`tests/doc_claims.py`, `tests/entities.py`, `tests/harness_headers.py`)
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` -> `ALL 476 checks PASSED` (rc=0)

## Red checks

- `governance / instrument-self-tests`, step "Show the self-test scope refusing its own fixtures": `STALE tools/ci/selftest_closures.json: its steps differ from the workflow's: missing ['mutant-router'], extra []`. Cause: the `mutant-router` step was added to `.github/workflows/governance.yml` without its entry in `tools/ci/selftest_closures.json`. Repaired by `python3 tools/ci/selftest_scope.py record --step mutant-router` on Linux with `strace` (recorded 1 step, 0 failed, 0 broken trace), committed as `a9b8ce73`, which changes only that file (+23 lines). Cheaper detector, run locally before this handoff: `python3 -I tools/audit/seat/mutant_router.py --self-test` -> `mutant_router self-test: 15 checks, 0 failed` (rc=0; the step's own grep for `^mutant_router self-test: [1-9][0-9]* checks, 0 failed$` matches); `python3 tools/ci/selftest_scope.py --self-test` -> `185 checks, 0 failed` (rc=0), now with the `mutant-router` entry in place. The `_fold_worker` tracebacks in the red log are the mutant run refusing its mutants, not failures, as the brief says.
- `tests/harness_headers.py` (local run at `4b5f50bf6e28155d44f687c855b600ed95b9356e`): 111 of 112 passed; 1 unrelated CPU-headroom failure `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` (`cpu=286.3s against 240s (50% of its 480s bound)`). No production or harness file is modified in this diff; CI grades the canonical runner.
- `tests/entities.py` (local run while running concurrently with `tests/harness_headers.py` at `fa002adb15`): hit the local 10-minute command limit before printing a summary (no failure output printed); CI runs it cleanly on Linux runners.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.

