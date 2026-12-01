Fix review: merge f6eecc337308bef6937e5569bb07f83818bbce9b

bus-nonce: a209dee5fc4ed0346106e0063285580b
pending-ci: gate

## Scope

Round 2 over reviewed head d83fb66a5c, but the packet's `## Review scope` reads `full` (no verdict on `verdict/3994` names d83fb66a), so this is a full review at f6eecc3373. The diff is tests-only: `tests/guard_pins.py` (block `R11-D3-PINS-fabric`), 28 new and 40 re-pointed `tests/mutation_ledger/killed_by/` rows, the proof specs and `run.sh` under `dev/audit/rounds/round11/D3/pins-fabric/`, the autofix's `tests/closures.json` recording, and the delivery row. No file under `custom_components/`, no `VERSION`, `RELEASE_NOTES.md`, golden fixture, claim file or `*_budgets.json` is touched (`git diff --name-only <merge-base>...HEAD` over those paths is empty).

## Evidence

- RESULT guard_pins: `env PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at the head prints `ALL 285 GUARD PIN CHECKS PASSED`, 34 of them `R11-D3-PINS-fabric` (ev/guard_pins_run.txt).
- RESULT mutation proof (step 1), `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh` re-run at the head, copy-tree, every spec, rc=0 (ev/run_sh_all.txt): guard_pins NULL SURVIVED, 34/34 KILLED; features_surface NULL SURVIVED, 12/13 KILLED, 74dbcc2e SURVIVED, CTRL_eqconst and CTRL_comment SURVIVED; ledger_guard_pins 38 sites, 34 KILLED, SURVIVED 8a040c32.CMP_BOUND.1, 13bad77a.CMP_BOUND.2, ff55e496.CMP_BOUND.1, e00915fb.CMP_BOUND.2 (the four anchors the body leaves without a row); ledger_features_surface 41 sites, 40 KILLED, SURVIVED learned_zone_temperature.3e72e988.GUARD_OFF (the held row); ledger_features_plan 2/2 KILLED. Every `## Figures` line re-derives at this head.
- RESULT reviewer's own mutants (shapes not in the fixer's specs; ev/own_mutants_spec.json, ev/own_mutants.txt): NULL SURVIVED; KILLED `COP_LEARNING_MAX_STEP = 0.06`, `delta_t < HOUSE_LOSS_MIN_DELTA - 0.2`, `0.0 < spacing <= 0.3`, spread `< 0.16`, duty floor `0.3 * interval_s`. The pins discriminate beyond their own boundary flips.
- RESULT ledger rows vs inventory (reviewer-built, ev/ledger_anchor_check.py): for each of the 68 `killed_by` rows the diff adds or changes, every `mutation_table.inventory()` site of its anchor appears in the ledger spec of the script the row names with the identical old->new edit, and the row's `old` matches a site: `rows 68 {guard_pins 28, features_surface 38, features_plan 2} flagged 0`. With the run above every site of every row's anchor reads KILLED, so each row's claim holds.
- Pins read: each drives the coordinator entry point on a live `HeatPumpOptimizerCoordinator(FakeHass, FakeEntry)`, asserts measured literals plus a null input in the same function; `_money_safe` turns an exception into False, so a raising mutant fails a pin. No production expression restated.
- `tests/closures.json` delta (bot commit f1c1d06df6): `tests/guard_pins.py` closure gains `process_worker.py` (the 425a9196 pin runs `_run_system_identification` through the inline `_await_off_loop`), its seconds 7.7 -> 22.7, and `harness_headers.py`'s `inert_reads` gains the new `run.sh`. Each is earned by this diff (step 14).
- Merge with main: `git merge-tree --write-tree origin/main f6eecc3373` exit 0, tree 47f3747a2c (ev/merge_tree.txt).
- Head: the body names f6eecc3373; measured there (ev/HEAD.txt). Delta from d83fb66a5c is a main merge (c037279) plus the bot closures re-record; no fixer code moved.
- Red checks: the body's `## Red checks` names and answers `tests / fast (3.14, 3/3)` (cheaper detector `tests/doc_claims.py` named), `tests / closures` and `closures-autofix` (INERT READS, autofix-owned per ci-autofix.md), the inherited code-scanning alert, and the `gate`/`pr-contract` aggregates.
- carry_audit at the head (packet): 16 finding items, 16 routed, 0 unrouted.
- CI: `merge_train.py classify f6eecc3373 --pr 3994` polled 05:10-05:40Z, last line `WAIT f6eecc337308bef6937e5569bb07f83818bbce9b pending: gate red: none` (rc 3; ev/classify_log.txt); no red at this head. Head re-read at 05:40Z: unchanged.
