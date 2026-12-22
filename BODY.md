Replaces fragile `file:line` keys in `operation.tsv` with refactor-stable `(module, qualname, state)` symbol records and adds an automated state-machine hold/release runner across `{idle, partial, boost, dhw_only, post_upgrade, error_exit}`, preserving `dev/audit/rounds/round11/product-reads/operation.tsv` intact as the round-11 baseline.

- Adds `tools/audit/operation_runner.py` (reusing `tools/audit/enumerate.py` for AST traversal and `READ_ONLY_DOMAINS`): JSON Schema (`schema`), AST discovery (`scan`), 6-state BFS hold/release verification (`run`), legacy `file:line` migration shim (`migrate`), seed generator (`write-seed`), and ledger validator (`verify`). Self-check controls run inside `tools/audit/product_reads.py --self-test` (already wired in `.github/workflows/governance.yml`), so `.github/workflows/*` is untouched and `selftest_wiring.py --check` stays clean.
- Updates `tools/audit/product_reads.py`: records `(module, qualname)` symbols alongside `file:line` sites, passes `_launch` specs via a temp JSON file (avoiding `E2BIG` on the full-repo symbol map), accepts symbol-keyed TSV rows (`<kind> <module>::<qualname>[ domain=<d>] | <state>\t<script>::<check>`) beside legacy rows, and runs `operation_runner.self_test()` plus symbol-mode refactor-invariance arms.
- Generates `dev/audit/rounds/round12/product-reads/operation-symbols.json` (all discovered symbols x 6 lifecycle states, migrating all 12 rows and legacy metadata from `dev/audit/rounds/round11/product-reads/operation.tsv`).
- Places `tools/audit/operation_runner.py` in `tests/layout.json`, indexes it in `tools/audit/seat/INSTRUMENTS.md` with `tools/audit/seat/instruments/operation_runner.py.md` (and notes symbol-mode in `product_reads.py.md`), and adds `tools/audit/operation_runner.py` to `tests/closures.json` `inert_reads.tests/class_ratchet.py` via `ci_predict.py --apply-inert`.
- Alternatives considered: renaming or hiding a standalone self-test flag inside `operation_runner.py` to evade `selftest_wiring.py` was rejected; wiring `operation_runner.self_test()` into `product_reads.py --self-test` keeps CI executing every control without editing `.github/workflows/*`. Modifying round-11's `operation.tsv` in place was rejected because `dev/audit/yardstick/` records cite it verbatim.

## Head

`89d888cd58968093f1e511b1122d735bca63fa8d` (merge base `d7de0b05fb22349f9b7c58a4119450266cc92116`, measured 2026-12-22 UTC).

## Mutation proof

`python3 -I tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'tools/audit/product_reads.py:116 LINE_REVERT' --cmd 'python3 -I tools/audit/product_reads.py --self-test'`

```
PROOF tools/audit/product_reads.py:116 LINE_REVERT: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
```

`operation_runner.self_test()` also runs 7 injected unreleased-hold perturbations in temporary copies (unregistered `async_arm` key, missing `async_cycle` retry in `error_exit`, missing `async_unload`, `stale=False` behind direct and `self.<method>()` `_space_let_go` guards, bare unowned write, and self-owned `owned.append` hold without release) plus direct `HoldSpec` perturbations for missing `error_exit` retry and `post_upgrade` recovery; every perturbation flags the failing `(module, qualname, state)` cell.

## Null control

- Clean paired synthetic repository (`_plant_clean_repo` in `operation_runner.self_test()`): zero findings across all 6 lifecycle states, every actuator record verdict `pass`.
- Refactor invariance (`operation_runner.self_test()` and `product_reads.py --self-test`): shifting all lines by +50 (runner) and +40 (`FAKE_ARBITER`) keeps symbol-keyed `(module, qualname, state)` keys and `moved` verdicts identical, while the legacy `file:line` row exits 2 (`REFUSE`).
- Live legacy vs migrated ledger comparison:
  - `python3 -I tools/audit/product_reads.py operation --ledger dev/audit/rounds/round11/product-reads/operation.tsv --repo . --jobs 1` -> exit 2 (`REFUSE: dev/audit/rounds/round11/product-reads/operation.tsv:3: ... is no item of this universe as printed`).
  - `python3 -I tools/audit/operation_runner.py migrate --legacy dev/audit/rounds/round11/product-reads/operation.tsv --repo . --format tsv --out "$TMP/migrated.tsv" && python3 -I tools/audit/product_reads.py operation --ledger "$TMP/migrated.tsv" --repo . --jobs 2` -> exit 0 (`RESULT read=operation universe=204 examined=2 moved=4 reached=1`).

## Figures

- `python3 -I tools/audit/product_reads.py --self-test`: `SELF-TEST passed (115 arms)` (rc=0)
- `python3 -I tools/audit/operation_runner.py scan --repo .`: `SCAN sites=34 call_sites=49 holds=9 self_owned=1` (matches `python3 -I tools/audit/enumerate.py d16-writes | wc -l` = 49)
- `python3 -I tools/audit/operation_runner.py write-seed --repo . --legacy dev/audit/rounds/round11/product-reads/operation.tsv --out dev/audit/rounds/round12/product-reads/operation-symbols.json`: `WROTE dev/audit/rounds/round12/product-reads/operation-symbols.json records=204 migrated_legacy_rows=12`
- `python3 -I tools/audit/operation_runner.py verify --ledger dev/audit/rounds/round12/product-reads/operation-symbols.json --repo .`: `VERIFIED dev/audit/rounds/round12/product-reads/operation-symbols.json sites=34` (rc=0)
- `python3 -I tools/audit/operation_runner.py run --repo . --ledger dev/audit/rounds/round12/product-reads/operation-symbols.json`: `RESULT runner=operation sites=34 call_sites=49 cells=204 gaps=20` (rc=1; live stale-plan findings recorded under `## Forward-carry`)
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `selftest_wiring: 174 self-testing, 174 wired, 0 unwired` and `selftest_wiring: 0 index gap(s)` (rc=0)
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD` (rc=0)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (rc=0)
- `python3 -I tests/layout.py --guard --base d7de0b05fb22349f9b7c58a4119450266cc92116`: `layout: GUARD: 0 refusal(s) against d7de0b05fb22` (rc=0)
- `python3 tests/closure.py select --diff d7de0b05fb22349f9b7c58a4119450266cc92116`: `MODE: SCOPED -- 3 script(s) run, 41 scoped out.` (`tests/doc_claims.py`, `tests/entities.py`, `tests/layout.py`)
- `python3 -I tools/pr/ci_predict.py --base d7de0b05fb22349f9b7c58a4119450266cc92116`: `CI PREDICT: no closures, fast, governance or instrument red predicted against d7de0b05fb22` (rc=0)
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0` (rc=0)

## Red checks

none

## Forward-carry

- `custom_components/heatpump_optimizer/heat_curve.py` (`CONSUMER` `"heat_curve_displace"` and `MQTT_CONSUMER` `"heat_curve_mqtt"`) register with default `stale=False`, while `coordinator.py` `async_publish_current_action` returns early on `_space_let_go(self)` (`_plan_let_go` or cooling), so `off_restore.async_cycle` skips releasing both on a stale plan (flagged by `operation_runner.py run --repo .` as `stale_unreleased_hold` for `heat_curve::publish`, `heat_curve::write_displace`, and `heat_curve::_write_persistent_target`). Carry: dismissed: live owner `R12-SEAM-actuation-release` (lists #3749) exists on `handoff/audit-r12-roster` (`cb35fa51d019`), not yet in `wave-r11-groups.json` on `origin/main` (all r11 groups are `done`); routed there without mutating production in this PR.
- `custom_components/heatpump_optimizer/pump_arbiter.py` registers `CONSUMER` (`pump_arbiter_space`) and `ROW` (`pump_arbiter_row`) with `stale=False`, and `desired` reads `result = inp.plan` rather than `None if inp.plan_stale else inp.plan` before calling `_space_target` (flagged by `operation_runner.py run --repo .` as `stale_unreleased_hold` via `_lead_mode`; `_arbitrate` emits the baseline row on `duty=None`, though `desired` leaves `inp.plan` ungated for `_space_target`). Carry: dismissed: live owner `R12-SEAM-actuation-release` (lists #3749) exists on `handoff/audit-r12-roster` (`cb35fa51d019`), not yet in `wave-r11-groups.json` on `origin/main`; routed there without mutating production in this PR.
- `custom_components/heatpump_optimizer/assistant_flow.py` `async_answer_from_ai_task` calls `ai_task.generate_data` with `return_response=True` (no actuator write) but is emitted by `tools/audit/enumerate.py d16-writes` as `write ... domain=?` because `AI_TASK_DOMAIN` is a module constant rather than a literal in `READ_ONLY_DOMAINS`; `operation_runner.py` classifies it `non_actuator`. Carry: dismissed: live owner `R12-EVAL-D16` exists on `handoff/audit-r12-roster` (`cb35fa51d019`), not yet in `wave-r11-groups.json` on `origin/main`.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
