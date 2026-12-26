Fix review: merge 90ed9826294678bea798a2ae6ac5cd5795a2cb22
pending-ci: gate

Round 2 (adversarial delta fix-review). Old reviewed head: `6b75d3c366d0ee9e184fd24ca472318bad797254` (blocked verdict `e762cc57`). New head: `90ed9826294678bea798a2ae6ac5cd5795a2cb22` (`refs/heads/handoff/r12-simplify-p04`). Body: `df700d2c39b8d1ae0ddca4028b4df1e50fbd7844` (`refs/heads/handoff-body/r12-simplify-p04`). Merge base with `refs/remotes/origin/main` (`0bba75592750000e6ef6c349aba9be5db8cb853a`): `b747001e5b770c427128ad3aca2a1ecdce9a1e5d`.

## Blocking finding resolution

**B1 (cleared): `_adopt` clears `held.space_before` when unsettled or switched on strictly after the recorded space write.**
Delta `6b75d3c3..90ed9826` (`0ff0ffc7ea`, `90ed982629`) touches only 5 files (`pump_arbiter.py` +10/-10 net 0, `tests/features_actuation.py` +116, and 3 `_adopt` ledger pins). In `pump_arbiter.py`, `_adopt` now imports `switch_age` from `.runs`, evaluates `not _settled(inp, now) or (record is not None and age is not None and utc_elapsed_seconds(now, record[1]) > age.total_seconds())`, clears `held.space_before = None`, and returns early before reading `_observed` / `_edited`.

- Reviewer's exact `wake_probe.py` at `90ed982629`: **15 of 15 `ok`, 0 `LOST`** (`writes=[(60, plan)]` on every cut row, `writes=[]` on `gap=none`).
- Extracted B1 checks from `tests/features_actuation.py`: **3/3 pass at `90ed982629`** and **3/3 fail at `6b75d3c366`** (verified with asserted overlay path on `heatpump_optimizer.pump_arbiter.__file__`).
- Adversarial probes on `_adopt` at `90ed982629`:
  - `lag=44, 45, 46` across `unavailable`, `unknown`, `unseen`: `0` extra lost.
  - Sub-microsecond write vs switch-on boundary: `t_eq - 1 us` clears `space_before` and keeps `40.0`; `t_eq + 1 us` adopts `47.0`.
  - Unsettled with no prior `written["space_setpoint"]` record: `space_before` cleared to `None`.
  - Unstamped `on` switch (`age=None`): adopts `47.0` (consistent with `supply_settled`).
  - Future-stamped `written["space_setpoint"]`: keeps `40.0` (blocked by `_edited`'s `ECHO_GRACE_S`).
  - `climate.*` switch (`unavailable` -> `heat`, `own=45`, `user=40`): keeps `40.0`.
  - Plan write during unsettled wake while pump ignores writes until 60 s: keeps `40.0`, writes `55.0`, sets `space_before=45.0`.
  - `own == plan` after an unseen cut: `90ed982629` now matches `gap=off` (`sb@120=None`, `kept@180=40.0`, `water@180=55`), whereas `fe7e676c` and `6b75d3c3` leaked stale `sb@120=40.0` on `gap=unseen` and adopted `47.0`.

## Mutation pins and budgets

Every `_adopt` ledger pin in `tests/mutation_ledger/killed_by/pump_arbiter.py/` matches its line's `raw_sha1` verbatim, and no other file under `tests/mutation_ledger/` references `pump_arbiter.py:_adopt`:

- `_adopt.CMP_BOUND.110dca38.json` (line 1597, `>` -> `>=`): **killed** (`B1 edges` fails, `OK=4 FAIL=1`).
- `_adopt.GUARD_OFF.110dca38.json` (line 1597, `if False:`): **killed** (`OK=1 FAIL=4`, all 3 B1 checks + unsettled-no-record).
- `_adopt.GUARD_OFF.daba623d.json` (line 1600, `if False:`): raw text substitution crashes with `NameError: name 'edit' is not defined` because it removes the walrus binding; keeping `edit` bound (`edit = _observed(...); if False:`) and dropping `or not _edited(...)` both still **fail** 2 of 3 B1 checks (`OK=1 FAIL=2`).
- `_adopt.GUARD_OFF.d82bbc77.json` (line 1604, unchanged): `old_in_head=True`, `killed_by=tests/features.py`.
- Dropped replaced-line pin `_adopt.GUARD_OFF.7cbbc0e0.json`: confirmed `raw_sha1=7cbbc0e0` matched `6b75d3c3:pump_arbiter.py:1598`, which is no longer present in `90ed982629`.
- Additional sub-clause / line-revert mutants against the extracted B1 checks: `DROP_NOT_SETTLED` **killed** (`OK=3 FAIL=2`), `DROP_AGE_CLAUSE` **killed** (`OK=4 FAIL=1`), `DROP_CLEAR_SPACE_BEFORE` **killed** (`OK=2 FAIL=1` on B1 checks alone), `NULL_COMMENT_CONTROL` **survived** (`OK=5 FAIL=0`).

Structure and comment ratchets at `90ed982629`:
- `structure.measure()`: **25 of 25** budgeted metrics in `tests/structure_budgets.json` pass (`over_budget=[]`, `dynamic_problems=[]`, `module_excess_loc=19725<=19725`, `class_excess_loc=15415<=15415`, `max_class_loc=6626<=6626`, `seam_cut_total=400<=400`, `functions_cc_over_15=24`, `functions_cc_over_25=6`, `max_cc=44`, `import_cycle_modules=0`, `dead_methods=0`, `dead_top_level_symbols=0`). Counting-rule self-check: 115 counting rules hold (timed run before `measure()`).
- `comment_ratchet.py --base b747001e5b770c427128ad3aca2a1ecdce9a1e5d`: `OK` (`files=261 long_units_base=2218 long_units_head=2218`). (Default invocation picked an ambiguous local `refs/heads/origin/main` ref at `80bd02f88e8a`.)
- `pump_arbiter.py`: `2348` lines at both `6b75d3c366` and `90ed982629` (0 net lines; `fe7e676c97` had `2395`). AST branch node count (`If/For/AsyncFor/While/ExceptHandler/BoolOp`): `318 -> 309 -> 312` (+3 vs `6b75d3c3`, matching the body's +3 delta with operand counting `374 -> 361 -> 364`).
- `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/` are untouched in `6b75d3c3..90ed9826`.

## Notes

**N1 (resolved).** Note: stale-body: `BODY.md` at `df700d2c` now documents that disinfection follower and space circulation pump lack a step check and run on step 0's action (`displace 2.0`) for up to 60 s across a quarter boundary. Re-ran `n1_probe.py` at `90ed982629`: matches `BODY.md` verbatim (`null inside`: 14.9->2.0, 16.0->9.0; `crossed`: 15.0->2.0, 16.0->9.0).
Carry: none

**N2 (resolved).** Note: null-control: `BODY.md` at `df700d2c` now qualifies `r12_charge_flag.py` as speaking for the lease and hot-water duty only, not the resend timing.
Carry: none

**N3.** Note: stale-body: `BODY.md` lists `coordinator.py` and `tests/features_frozen_budgets.json` as conflicting with `0bba75592750`; `git merge-tree --write-tree refs/remotes/origin/main HEAD` also reports conflicts in `tests/seam_map.json` and `tests/mutation_ledger/killed_by/coordinator.py/_store_admitted.RETURN_DEL.344a3a0c.json` (all inherited from the unmerged P03 stack; `pump_arbiter.py` and `tests/features_actuation.py` auto-merge cleanly).
Carry: R12-SIMPLIFY-P04

**N4.** Note: mutation-walrus: `_adopt.GUARD_OFF.daba623d.json`'s automated `if False:` substitution drops the walrus binding `edit` (raising `NameError` at line 1603); semantic mutants keeping `edit` bound still fail 2 of 3 B1 checks, so the guard is genuinely killed.
Carry: none

## Verification scope / limits

- Re-ran `wake_probe.py`, `n1_probe.py`, the extracted B1 checks (head vs `6b75d3c366`), adversarial `_adopt` boundary probes, `_adopt` mutation kills (overlay-asserted), `structure.measure()` + 115-rule self-check, `comment_ratchet.py --base b747001e5b77`, and `ref_privacy.py` (`body-lines` on `BODY.md` and `guard` on `6b75d3c3..90ed9826`).
- Did **not** complete full `tests/features_actuation.py` (8,300+ lines) or combined `structure.main()` within the 10-minute command timeout under heavy shared-host CPU contention (load average ~19, ~17–23% single-core share; full `features_actuation.py` reached line ~4008 at 1:41 CPU time). Not re-run here: `tests/features_surface.py`, `tests/features_inputs.py`, `tests/guard_pins.py`, `tests/manual_plan.py`, `tests/finite_boundary.py`, `archscore`, `env_drift`, `mutation_table.py`, and `tests/stress.py` (left to CI per `fix-review.md`). Live PR check runs were not inspected (handoff ref review).

## Stacking

Built on `handoff/r12-simplify-p03` (`fe7e676c978386b7284d0729b72779488c4e51a4`); cannot merge before P03. Delta `6b75d3c3..90ed9826` introduces no new conflict with `refs/remotes/origin/main` (`0bba75592750`).

RESULT wake rows=15 worse_head=0
RESULT b1_checks head=3/3 old_6b75d3c3=0/3
RESULT adopt_pins valid=4/4 dropped=7cbbc0e0
RESULT structure budgets_ok=25/25
RESULT verdict=merge
