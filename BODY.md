Implements P849 (`R12-PROP-OVERSIZED-CLOSURE-HINT`, `dev/audit/rca/R12-FRICTION-gate-scoping.md`, #4792): route closure-remedy hints for scripts whose recorded duration exceeds `gate_lock.LEASE_SECONDS` (`1800 s`) to CI `closures-autofix` instead of local `tests/derive_closures.sh --single <script>`.

- `tools/pr/ci_predict.py`: adds `_script_seconds`, `_partition_closure_scripts` (reusing `closure.recorded_table` and `gate_lock.LEASE_SECONDS`), `closure_remedy` (reusing `closure.stale_scripts`), and CLI `--closure-remedy`. Updates `repairs()` to split local (`<= LEASE_SECONDS`) and oversized (`> LEASE_SECONDS`) scripts, count `many = len(local) > 3` against local scripts only, and switch `UNDER-SCOPED INERT` / `SELF-TEST READS INERT` references to `CI \`closures-autofix\` above` when no local `--single` line is emitted.
- `tools/pr/prepr.sh`: `closures_verdict` delegates its one-line remedy to `python3 tools/pr/ci_predict.py --closure-remedy` on stdin.
- Alternatives considered: duplicating the duration check in bash inside `prepr.sh` lost (violates single owner, adds parallel parsing of `tests/closures_recorded/`); touching `tests/closure.py` generic `<script>` templates or `tests/mutation_table.py` pool-cost remedies lost (outside P849 binding; `closure.py` would trigger `MODE: FULL` and alter pinned `_AF8_*` logs).

## Head

`bf85050d32ee851e5e23a13827e915ef8bf4cca6` (base `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2`, stamped `2026-12-27T14:23:48Z`).

## Mutation proof

Failing-first before production edits (`recorded_repair_self_test` on unedited `repairs()` exited `1` with `rc= 6`):

- `FAIL boundary: seconds == LEASE_SECONDS + 0.1 (1800.1) gets closures-autofix only` (printed `--single tests/over.py`)
- `FAIL mixed set splits fast (--single) and oversized (closures-autofix) into separate lines`
- `FAIL oversized script with INERT warnings names closures-autofix and never --single`
- `FAIL malformed seconds (bool/str/null) fall back safely to 0 s (--single)` (summed `10000 s`)
- `FAIL 3 local + 1 oversized does not trigger >3 local orchestrator warning`
- `FAIL live control: tests/entities.py (> LEASE_SECONDS) names closures-autofix only` (printed `--single tests/entities.py`)

Failing-first `closures_verdict` on unedited `tools/pr/prepr.sh` printed generic `./tests/derive_closures.sh --single <script>` for `tests/entities.py`, `tests/features_plan.py`, and mixed.

Post-fix `mutant_run.py --probe --diff 5058e9d1086f...HEAD --spec <p849-mutants.json> --cmd "bash <p849_check.sh> tools/pr/ci_predict.py tools/pr/prepr.sh"` (exited `0`, baseline `2.9s`, timeout `60s`; `p849_check.sh` drives `recorded_repair_self_test`, CLI `--closure-remedy`, and `closures_verdict` loaded from the two tracked argv files):

```text
PROOF script_seconds-guard-off: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
PROOF partition-cmp-bound: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
PROOF partition-guard-off: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
PROOF remedy-empty-guard-off: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
PROOF remedy-local-guard-off: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
PROOF remedy-oversized-guard-off: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
PROOF repairs-local-guard-off: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
PROOF repairs-many-cmp-bound: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
PROOF repairs-many-const-swap: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
PROOF repairs-oversized-guard-off: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
PROOF repairs-via-flip: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
PROOF cli-closure-remedy-guard-off: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
PROOF prepr-closures-verdict-revert: killed by tools/pr/ci_predict.py, tools/pr/prepr.sh, which the diff changed; green on the head and on an inert edit
ADVISORY prepr-closures-verdict-revert rule C: the mutant edits no line the diff added, so its kill pins a neighbour
```

Note on `rule C`: `mutant_run.py` tracks added Python lines, so the shell revert of `tools/pr/prepr.sh` `closures_verdict` emits the advisory while still proving the kill against the tracked `tools/pr/prepr.sh`.

## Null control

Unmodified tree at `5058e9d1086f91df5e33afec140ce3120f1197e2` printed `tests/derive_closures.sh --single tests/entities.py` (`4065 s`) in `ci_predict.repairs()` and generic `./tests/derive_closures.sh --single <script>` in `prepr.sh` `closures_verdict`.

At `bf85050d32ee851e5e23a13827e915ef8bf4cca6`:

- `ci_predict.repairs()` on `tests/entities.py` (`4064.8 s`): `an UNDER-SCOPED closure above the 1800 s gate lease is left to CI \`closures-autofix\`: tests/entities.py (4065 s)` (no `--single`, no `derive_closures.sh`).
- `ci_predict.repairs()` on `tests/features_plan.py` (`769.7 s`, null control): `an UNDER-SCOPED closure is re-recorded in the diff, one script at a time: tests/derive_closures.sh --single tests/features_plan.py (CI's last recordings of the 1 took 770 s in all)` (no `closures-autofix`).
- `ci_predict.repairs()` on `tests/wood_advisor.py` (M3 anchor): `an UNDER-SCOPED closure is re-recorded in the diff, one script at a time: tests/derive_closures.sh --single tests/wood_advisor.py (CI's last recordings of the 1 took 1 s in all)`.
- `prepr.sh` `closures_verdict` on `tests/entities.py`: `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: -- wait for CI \`closures-autofix\` for tests/entities.py (4065 s) (exceeds 1800 s gate lease)`.
- `prepr.sh` `closures_verdict` on `tests/features_plan.py` (null control): `UNDER-SCOPED: tests/features_plan.py really reads 1 file(s) the committed closure does not list: -- run \`./tests/derive_closures.sh --single tests/features_plan.py\` and commit tests/closures.json, the commit closures-autofix would push`.
- `prepr.sh` `closures_verdict` on mixed (`tests/entities.py` + `tests/features_plan.py`): `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: -- run \`./tests/derive_closures.sh --single tests/features_plan.py\` and commit tests/closures.json, the commit closures-autofix would push; wait for CI \`closures-autofix\` for tests/entities.py (4065 s) (exceeds 1800 s gate lease)`.

## Figures

- Recorded scripts exceeding `gate_lock.LEASE_SECONDS`: `python3 -c 'import pathlib, sys; sys.path.insert(0, "tests"); import closure, gate_lock; rec = closure.recorded_table(pathlib.Path("tests/closures.json")); lease = gate_lock.LEASE_SECONDS; over = [(k, v.get("seconds")) for k, v in sorted(rec.items()) if isinstance(v.get("seconds"), (int, float)) and not isinstance(v.get("seconds"), bool) and v["seconds"] > lease]; print(f"lease={lease} total={len(rec)} over_lease={len(over)}: {over}")'` -> `lease=1800 total=45 over_lease=1: [('tests/entities.py', 4064.8)]`
- Predicate domain verified in `ci_predict.recorded_repair_self_test` (`elapsed=0.11s`, `rc=0`): missing recording (`0 s`), `seconds=12.0`, `30.0`, `769.7`, exact boundary `1800.0` (`--single`), `1800.1` (`closures-autofix`), `4064.8` (`closures-autofix`), malformed `true`/`"9999"`/`null` (`0 s`, `--single`), mixed `{local, oversized}`, `3 local + 1 oversized` (`many` false), `4 local` (`many` true), `INERT READS` heading, `NOT A FILE` fallback.
- Seam enumeration: `git grep -n "derive_closures\.sh.*--single" -- ':!tools/policy/fixtures/**' ':!dev/**'` (31 lines at HEAD):
  - `tools/pr/ci_predict.py` `repairs()` and `closure_remedy()` (delegated by `tools/pr/prepr.sh` `closures_verdict`): closed in this diff.
  - `tools/pr/ci_predict.py` `UNCLASSIFIED` message: names literal `<script>` (no script name available to price).
  - `tools/pr/ci_predict.py` `recorded_repair_self_test` and `tools/pr/prepr.sh` self-test assertions: test pins.
  - `tests/closure.py` generic `<script>` templates, `tests/entities.py` `_AF8_*` / runner pins, `tests/mutation_table.py` pool-cost timeout remedies, `tests/README.md`, `tests/derive_closures.sh` header comments: outside P849 binding (no specific closure-refusal script hint).
- `git diff --stat 5058e9d1086f...HEAD`: `2 files changed, 212 insertions(+), 33 deletions(-)` (`tools/pr/ci_predict.py`, `tools/pr/prepr.sh`).
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 0 script(s) run, 44 scoped out.`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (no budget moved).
- `python3 -I tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 5058e9d1086f (a data-file read is not seen)`.
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `ref_privacy --check at HEAD: 38 file(s) with a push site, 14 guarded, 191 line(s) added since 5058e9d1086f judged, 0 refused`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 5058e9d1086f`.
- `python3 tests/mutation_table.py --scope changed --max 0`: `MUTATION TABLE PASSED (empty scope)`.
- `bash -n tools/pr/prepr.sh`: `bash -n ok`.
- `tools/pr/ci_predict.py` self-test helpers (monolithic `ci_predict.py --self-test` hit the 10-minute command timeout under shared host CPU load; running each helper in `self_test()` separately passed `rc=0`): `recorded_repair_self_test` (`0.11s`), `import_arm_self_test` (`0.30s`), `null_control_self_test` (`0.42s`), `gated_arms_self_test` (`0.00s`), `selftest_scope_self_test` (`0.02s`), `rekey_self_test` (`0.10s`), `plant_self_test` (`488.65s`), `self_test_reads_self_test` (`0.02s`), `wiring_self_test` (`0.46s`), `mutant_self_test` (`0.06s`), `graders_self_test` (`3.16s`), `step_replay_self_test` (`1.60s`), `roundref_self_test` (`0.91s`), `stackbase_self_test` (`0.15s`), `class_ratchet_self_test` (`75.01s`), plus `JOB`/`gate.REQUIRED` check (`ok`). Full `tools/pr/prepr.sh --self-test` also hit the 10-minute timeout under shared host load; targeted `closures_verdict` checks (`over`, `fast`, `mixed`) and M3 `repairs()` assertion passed.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
