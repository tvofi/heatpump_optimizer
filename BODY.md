R11-OUTSIDE-DUTY-LEDGER-KEPT: the pump duty ledger is kept across a restart, published as a sensor, and a hot-water step whose tank stayed flat reads `no-rise`. Built from the outside report by Bankaifan (comment on #3805, 2026-11-30; #3849 case 5), credited by name. Architect note: design/R11-OUTSIDE-DUTY-LEDGER-KEPT f6fbfb2dc3f3, approved by design-verdict f75f745a (`Design review: approve f6fbfb2d`). Refs #3805.

R11-OWNER-FAULT-HOLD (#3872) has merged, and `origin/main` is merged in (merge commit 2ab18e5b6b): `duty_ledger.observe` takes `faulted` keyword-required, as #3872 made it, and `step_verdict` decides `device-fault` ahead of every other verdict. `supply_hold.gated` is async, because `supply_write` awaits `return_heating` on main, and the fault hold (`fault_hold.gate`) is its last stage. As this pull request merges second, it builds the remainder of the old Forward-carry item 2bd12689 itself: `device-fault` is one of `duty_ledger.VERDICTS`, so a fault-held step's row is restored after a restart and is a state the `duty_step` sensor can show, with its strings and the en, de and sv translations. The item also asked for `fault_hold` in `duty_ledger.WRITE_REASONS`. That part is refused: `fault_hold.gate` only turns an OFF into "leave" (`None`), so no landed write can carry it, and `gated`'s docstring states this. A reason that no write can carry would be a dead value in the vocabulary.

- **Row** (`duty_ledger.observe`, `duty_ledger.close`): tank at the step's open and close, `dhw_min` and `seen_min` time-weighted between passes, and on a row whose verdict is not `delivered`, `frost-hold` or `baseline`, `writes` as `[minute, slot, value, reason]`. A close more than `CLOSE_GRACE` (2 min) past the step's end takes the row's own last reading; a row whose evidence misses either edge by more than that is `incomplete`.
- **Verdict** (`duty_ledger.step_verdict`): a measured hot-water run read from the mode alone, with a tank reading at both ends and a rise under `TANK_RISE_C`, is `no-rise`; no reading at either end leaves today's mode rule (`delivered`).
- **Kept** (`arbiter_record.persist_record` / `load_record`, store minor version 2): rows restore only through `duty_ledger.restored_row` (verdict in `VERDICTS`, start on the step grid, start not in the store's `bounded` list). One save per closed step, awaited before `_arbitrate`'s duty-mode return so Observe saves too (`pump_arbiter._save_closed_row`).
- **Write reasons**: `supply_hold.gated` composes the supply gates and names the first that changed the write, else `supply_hold.supply_source`; `switch_supply` and `_report_write` note each landed supply and mode write (`duty_ledger.note_write`, one DEBUG line each).
- **Sensor** `duty_step` (ENUM over `VERDICTS`, diagnostic): created while the pump duty option is not off, unavailable until a row closes, written on `DUTY_STEP_SIGNAL` through `homeassistant.helpers.dispatcher` (stub, contracts and floor record added).

Departures from the note, each forced by a pin the note did not read: the README sensor table and the `(62 total)` / `# 62 sensors` counts stay unchanged, because `tests/doc_claims.py`'s `check_entity_prose` and `tests/entities.py` count a default install (pump duty off), as they do for the room-list sensors; `docs/configuration.md` documents the sensor instead. The verdict is listed in `docs/configuration.md` as #3872 described it.

Roster carries (`dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`):

- Carry 0 (from R11-OWNER-FAULT-HOLD, item 2bd12689): the fault stage is added to the supply gate, as `supply_hold.gated`'s last stage (`fault_hold.gate`). It is refused in the set of write reasons, for the reason given above: the fault stage only leaves an OFF, so no write lands under it, and `git grep -n "WRITE_REASONS" -- custom_components` names only `duty_ledger.py`'s tuple, which has no `fault_hold`. The carry's control is a fault-on step that writes nothing. It is `tests/block_duty.py`'s `fault` arm: an OFF the cut-off asks for under a holding fault notes no write (`"fault": []`), and the arm goes red with the stage removed (mutant M2 above). The fault-on step itself still closes a ledger row with the verdict `device-fault`, the behaviour #3872 built and this pull request's brief asks to keep.
- Carry 1 (from r11-seam-store-cells, item 44ed2818): `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` at the head passes 127 of 127, with `RESULT domain_cell_spent=86`, the same as the table's 86 entries. `_a6_cell_refusals` refuses no `pump_duty` leaf, and it would refuse any spent cell-only field missing from `_A6_CELL_SPENT`. So no leaf this design adds is spent, and none needs sorting. The same run's class sweep prints `UNSEEDED` for `pump_duty:log`, `pump_duty:dropped` and `pump_duty:night_before`: that sweep seeds no payload for the ledger's stored rows. This pull request's restore checks drive that path (`restored_row`'s grid, verdict and bound guards in `tests/block_duty.py`).

## Head

86cbdf9f58ceed0817e25b1412ca5ed5b9590411, on origin/main 2bccf085c1 (the merge base), `date -u` 2026-12-03T18:46Z. It adds one commit to the PR head `ce521dadad` (verdict/4044 b53ceed254, `Fix review: blocked ce521dad test-gap`): `tests/replay.py`'s `not_frozen:record_held` control (see `## Figures`, replay). `ce521dadad` merged `d26c447c57` into the PR branch. No production line moves past `3ceb90fe5b`. `tools/pr/prepr.sh` at this head: `rc=0 elapsed=2002s`; its diff-mutant step is skipped because the delta is a test line, whose mutants R1 and R2 were run by hand (see `## Figures`).

9db4021bfde4ea3f6d53dad67f394b6fb73a7e20 was measured on origin/main 7c9ffb609d (`date -u`: 2026-12-03T00:41Z).

## Mutation proof

Each production line removed or its predicate weakened alone, then `PYTHONPATH=tests/hastub python3 tests/block_duty.py` (section 10 and `_ledger_kept`), restored after. 21 mutants, 21 killed; the first failing check of each:

- `no-rise` branch in `_against_plan` deleted: "Bankaifan's 21:30 step: a measured hot-water run with the tank flat at 45.3 degC is no-rise".
- both-ends test (`read and not rose` -> `not rose`): "no tank reading at the step's open or at its close: the mode decides, delivered as before".
- timely bound (`<= grace` dropped): "a step whose passes stop at 10 min and whose next pass is two steps later is incomplete, closed on its own last reading".
- coverage forced true, and the `incomplete` branch deleted: the same check, and "a step first seen past CLOSE_GRACE after its start reads incomplete".
- grid guard, verdict-vocabulary guard: "a row off the step grid, one with an unknown verdict and one that is no mapping are not restored".
- `bounded` guard: "a row stamped one step ahead of the clock (a clock moved back) is clamped by the store's load and then not restored".
- hot-water minutes credit: "passes at 0, 1, 7 and 14 min with hot water read from 1 to 7 count 6 hot-water minutes".
- writes window (`0 <= s < 15 min` dropped): "a row departing from its plan carries the writes that landed inside its step".
- the close's save (`_save_closed_row`): "under Observe the pass that closes a step saves the record with that row".
- `"log"` in `persist_record`, the `extend` in `load_record`: "the ledger's closed rows survive persist_record -> load_record".
- the mode-write note, and `release` -> `reason`: "the step's mode write is noted step and the off restore's release".
- the supply-write note, the gate-reason assignment in `gated`, the `action` return in `supply_source`: "a supply write the early cut-off turned off is noted early_cutoff ...".
- the sensor's duty-mode condition, its dispatcher connection, its `available` log term: "the duty step sensor exists under observe and not under off; unavailable until a row closes ...".

`prepr.sh`'s diff mutants (`MUTANT_CMD="env PYTHONPATH=tests/hastub python3 tests/block_duty.py"`, the first 40 of the added lines) left 9 survivors at bd66c13c58. Three are now closed. `duty_ledger.py:102`'s `row.get("faulted", True)` is gone, because `observe` now reads `row["faulted"]` and `row["frost"]` directly: every row it opens carries both keys, and an open row is never restored. `duty_ledger.py:139`'s `0.0 < s` and its `1.0 <= s` are both killed by "a write landing on the step's first second rides its row" (run by hand: 1 of 185 failed, restored). At 9db4021bfde4, prepr's run left 6 survivors, and each goes to mutation-autofix's lane:

- `arbiter_record.py:35 CONST_SWAP` (minor version 3): the hastub `Store` tracks only the major version, so no stub run reads the minor. `tests/finite_boundary.py` pins the step's behaviour at the hook.
- `arbiter_record.py:89 CONST_SWAP` (`writes` maxlen 33): this bounds an in-memory buffer, and no check reads its size.
- `duty_ledger.py:95 GUARD_OFF`: the plan re-freeze, moved verbatim from `pump_arbiter._observe`. Its checks are `tests/features.py`'s #2492 ones, which this `MUTANT_CMD` does not run.
- `duty_ledger.py:91 CONST_SWAP`, `duty_ledger.py:109 CONST_SWAP`, `duty_ledger.py:135 CONST_SWAP`: a one-second start, a one-second floor per pass and a 61-second minute. Each moves a step's seconds by less than the whole-minute rounding the row stores within one 15-minute step.

Device-fault delta (the commits after merge commit 2ab18e5b6b), three hand mutants, each run through `PYTHONPATH=tests/hastub python3 tests/block_duty.py` and then restored (driver `mutate.sh` in the seat's scratch):

- `"device-fault"` removed from `VERDICTS`: 1 of 184 checks failed, "a step closed device-fault survives persist_record -> load_record and is one of the duty step sensor's options". This mutant is the tree at d318922580, the failing test's own commit.
- the `("fault_hold", ...)` stage removed from `gated`: 1 of 184 failed, "a supply write the early cut-off turned off is noted early_cutoff, ... nor an OFF a latched fault hold leaves (fault_hold)".
- `if row.get("faulted"):` in `step_verdict` changed to `if False:`: 2 of 184 failed, "a step a pass held under a latched fault is device-fault, before every other verdict" and the restore check above.

## Null control

- Device-fault restore: the same step with no fault pass closes `idle-instead` and is restored at both ends. At d318922580 the faulted step's row was dropped on load: `_dl_faults={True: [], False: ['idle-instead']}`, and the sensor's options lacked `device-fault`. At the head the result is `{True: ['device-fault'], False: ['idle-instead']}`.
- `tests/features.py`'s #3872 check "device-fault is decided before every other verdict" was red at merge commit 2ab18e5b6b with `['device-fault', 'device-fault', 'frost-hold', 'no-rise']`. Its unmarked arm is a `both` row with the mode reading hot water and the tank flat at 50.0 degC at both ends, which this branch's rule scores `no-rise`. The arm now closes on 51.0 degC and reads `delivered`, as it did on main. The three marked arms are unchanged.
- Fault stage: with the fault hold not holding, the same chain notes the cut-off's OFF as `early_cutoff`, and the `cut` arm's expected value is unchanged.

- At the merge base, `duty_ledger.step_verdict` reads Bankaifan's row (planned `dhw`, measured, ran, `dhw_mode`, tank 45.3 -> 45.3) as `delivered`; at the head `no-rise`. The same row closing at 45.8 reads `delivered` at both ends.
- `tests/block_duty.py` section 10 of the head run against the merge base's production: its 11 new checks fail (`ArbiterState` has no `writes`; base `step_verdict` reads the row `delivered`); at the head all 180 checks pass.
- `tests/features.py`'s existing ledger pin (`the ledger: a DHW-only mode is hot water ...`) drives a DHW-mode run on a tank at 45.0 degC at both ends: it read `delivered` at the base and reads `no-rise` at the head, its `actual` still `dhw`; the pin now states that.
- Every new check carries its own null arm in its name (risen tank, past row restored, passes inside the step save nothing, delivered row carries no writes, duty option off builds no sensor).
- All 62 sensors the base builds keep their unique id, translation key and entity id after the constructor refactor (`tests/entities.py`, "Naming, translation keys and id stability").

## Figures

- Replay, `owner-2026-10-30-away.json`. The fixture reloads the entry at 15:44Z, and the design note drops the open row on a reload. So at the 15:45 cycle the duty_step sensor still shows the 15:15 row (`tank_open` 49.88, `tank_close` 49.62) while `sensor.dhw_temp` reads 49.38.
  - Rule: `tests/replay.py --one` at `165f51aa74`, with `frozen_offenders` wrapped to dump the duty_step series. Over the 16 cycles `tank_close` read `[None, 49.88, 49.62, 49.62, 49.12, ...]` against dhw `[50.0, 49.88, 49.62, 49.38, 49.12, ...]`.
  - Fix: `tests/replay.py`'s `RECORD_KEYS` judges that entity only on a cycle where its `start` turned over.
  - At this head, `tests/replay.py --one` on the fixture cut to its first 6 cycles (reload included) reads `not_frozen []`. At `df9c92cdfb`, CI flagged the offender quoted under `## Red checks`.
  - Controls at the head, both ok: `not_frozen:record_held` flags a record that turned over onto a stuck value and does not flag the same series with the key held. Its bad arm holds the record at cycle 1 (keys `a a b c d`) before the stuck turn-over at cycle 4, so the exemption must be per held cycle. The driver is verdict/4044's controls driver (it calls `replay.controls()` and counts the failures), fetched with `git show b53ceed254:evidence/controls_driver.py`; each mutant applied alone and restored: head `controls 44 failed 0`; R2 (`or k in same` -> `or same`, the whole entity exempt once any cycle is held) `controls 44 failed 1  FAIL control:not_frozen:record_held bad=[] good=[]`; R1 (`or k in same` -> `or False`) `controls 44 failed 1`, the good arm flagged. At `ce521dad` R2 read `controls 44 failed 0`; `not_frozen:record_keys_name_the_ledger_row` checks that the entry names `DutyStepSensor`'s key and a key of `duty_ledger.step_verdict`'s row.
- Mutation arm: at this head, `tools/pr/ci_predict.py --base 2bccf085c1 --only mutation` predicts no red. `tests/mutation_table.py --anchor` re-verified each of `2defe565e2`'s four pins at this head, every one `0 not reproduced`:
  - `arbiter_record.py:35 CONST`, killed by `tests/block_duty.py`
  - `duty_ledger.py:129 CMP_BOUND` x2, killed by `tests/block_duty.py`
  - `supply_hold.py:219 RETURN_DEL`, killed by `tests/typing_ruler.py`
- Scope of this pass's delta (`tests/replay.py` only), by `python3 tests/closure.py select --diff 165f51aa74`: `MODE: SCOPED -- 4 script(s) run, 34 scoped out`.
  - `tests/debug_collect.py`: ALL 194 PASSED.
  - `tests/doc_claims.py`: ALL 449 PASSED, after one comment sentence was split for the comment ratchet.
  - `tests/entities.py` and `tests/features.py`: left to CI.
  - `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
  - `python3 tests/comment_ratchet.py --base 2bccf085c1`: long units 2280 -> 2280, OK.
- `module_excess_loc` re-recorded at 21694 (commit "structure: re-record module_excess_loc at the merged tree's 21694"). The merge driver wrote 21667, which is `tools/merge/ledger_merge.py`'s base-plus-both-deltas sum and not a measurement. #3872 and this branch each deleted the same 31 lines from `pump_arbiter.py`, and the sum counted those deletions twice. Rule: `git diff -U0 <merge-base> <side> -- custom_components/heatpump_optimizer/pump_arbiter.py`, minus lines common to both sides' deletions (31) and additions (1). The merged tree measures 21694 at 2ab18e5b6b and again at the head, against 21803 recorded on `origin/main`, so against main the row moves down 109.
- `python3 tests/structure.py`, before the merge: every budget held; `module_excess_loc` lower than recorded at the base, re-recorded in this branch (the commit names the rows). Mechanism: 57 sensor constructors that only forwarded `(key, translation key)` became class attributes; `pump_arbiter`'s ledger fold moved to `duty_ledger`.
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: see `## Architecture score`.
- `python3 tests/ha_floor.py record`: three answers added (`helpers.dispatcher` and its two names), every other recorded answer re-derived unchanged from 2025.2.0's source.
- Sibling sites, rule `grep -n "held.log\|step_verdict\|switch_supply(\|write_supply(\|_send_supply(\|\.gated(\|note_write(" custom_components/heatpump_optimizer/*.py`: `arbiter_record` (save, load: this diff), `coordinator._write_supply` (chain: this diff), `duty_ledger` (this diff), `early_cutoff` (`switch_supply` with `early_cutoff`: this diff), `pump_arbiter.switch_supply` / `write_supply` / `_write` (this diff), `diagnostics_view` (reads `held.log`, unchanged by design), `_send_supply` (off_restore's restorer, the release outside control: out of scope per the note).
- `dev/audit/rounds/round4/D10/qs_rules.py` `entity-event-setup`: corrected to count an entity's subscription outside `async_added_to_hass`; at the head `declared_mismatch=0`; null: a planted `async_dispatcher_connect` in another method reads `todo` and `declared_mismatch=1`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: holds; the end-to-end checks live in `tests/block_duty.py`, `tests/features.py` at the manifest's line count.
- Scope, by `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` after the merge: `MODE: SCOPED -- 31 script(s) run, 7 scoped out`. Run here with `PYTHONPATH=tests/hastub`, all green at the head's code: `tests/block_duty.py` (ALL 194 BLOCK DUTY CHECKS PASSED at `ce521dad` and at this head; the 184 and 185 quoted under `## Mutation proof` were read at the older heads named there), `tests/features.py` (6461 of 6461, after the fixture commit), `tests/entities.py` (2852), `tests/doc_claims.py` (449), `tests/ha_contract.py`, `tests/structure.py` and `dev/audit/harnesses/features_freeze.py --check` (holds). The rest of the scope is left to CI. Before the merge, the previous seat's run at b2c2d3060f64 was green across 29 scripts.
- Closures: `tests/derive_closures.sh --scripts-from` over every script whose closure read `custom_components/heatpump_optimizer/pump_arbiter.py`, `custom_components/heatpump_optimizer/sensor.py` or `tests/hastub/homeassistant/helpers/entity.py`, merged `--partial`, so the dispatcher stub is measured.
- Finder harness: none, an outside report; the failing case is Bankaifan's step as a synthetic row (`tests/block_duty.py` section 10).

## Architecture score

- `coord_footprint` 2475 -> 2476: `coordinator._write_supply` now unpacks the gate chain's `(value, reason)` pair. The reason is the ledger field this group adds (#3849 case 5). The chain is composed in the coordinator because `supply_hold` cannot import `early_cutoff` or `frost_hold`, which import it. The ledger's own logic sits off the coordinator: `pump_arbiter._save_closed_row` takes the record and inputs, and the mode note is in `_report_write`. Payment tried: folding `_arbitrate`'s `closed` temporary into the `_save_closed_row` call made the call non-plumbing under the footprint's delegation rule. The base's gate then read 2475 -> 2477, so it was reverted.
- `dead_members` 0 -> 1: the member is `DutyStepSensor.async_added_to_hass`, the dispatcher subscription Home Assistant's platform awaits on every entity it adds. The gate scores with the base's `tests/structure.py`, whose `HA_ENTITY_METHODS` lacks that root. This diff adds it there, and `python3 tools/audit/archscore/score.py --diff 2bccf085c1 HEAD` with the head's structure.py reads dead_members flat (only `coord_footprint 2475 -> 2476`). The gate run from the base at 2bccf085c1 reads 0 -> 1 on the same trees, which is the null control. The alternative of subscribing from `async_setup_entry` would write state on an entity not yet added or already removed, so the override is kept.

## Red checks

Read at `ce521dadad` (run 47159735807):

- `tests / mutation` (job 144444403323): `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 10 not started for --budget-minutes`. Cause: `drive_pool` admits a mutant only if the elapsed time plus the summed seconds of its drivers fits `--budget-minutes 120` (`tests/mutation_table.py` 2849-2864). The eager `tests/env_drift.py` baseline alone measured 440 s, and that measurement replaces its sub-second stub recording in the forecast (4115-4116, 4177). The ten drawn sites sit in `duty_ledger.py`, `sensor.py`, `pump_arbiter.py` and `supply_hold.py`, which the 24 drivers the lane's log lists reach (22 lazy, `harness_headers.py` deferred, `env_drift.py` eager). The first site's forecast did not fit, so the pool closed without starting a mutant. Process state: this is the lane's scheduling, not a tree defect. At `df9c92cdfb` the same lane measured these files (4 unpinned, pinned since), and this head's delta touches no production line. Countermeasure: none in this pull request. A forecast or budget change belongs to `tests/mutation_table.py`'s owners, not to a ledger fix; this is a recorded refusal. The sites the lane would draw are measured by hand instead: verdict/4044 M1-M5 each kill against `tests/block_duty.py`. The cheaper detector, `tools/pr/ci_predict.py --only mutation`, does not model the budget.
- `gate`: mirrors the red above.
- `tests / nightly-ha (stable)` and `tests / nightly-status`: not in `merge_train.py owed-reds`'s set at this head's run, so not answered here; as at `df9c92cdfb` below.

Read at `df9c92cdfb` (run 47087304665), each answered:

- `arch-score / arch-score` (job 144188235588): `dS -1.0006 WORSENS (dead_members 0->1; coord_footprint 2475->2476)`. Both rises are explained under `## Architecture score`. The cheaper detector is `tools/audit/archscore/gate.py` run locally from the base checkout; it reproduces the same line offline at no standing cost, and is what this pass ran.
- `tests / replay` (job 144188946536): `owner-2026-10-30-away.json: not_frozen [sensor.heat_pump_optimizer_duty_step.tank_close stayed 49.62 at cycle 3 while sensor.dhw_temp moved 49.62 -> 49.38]`. Caused by this diff, and repaired at this head in `tests/replay.py` (see `## Figures`, replay). No cheaper detector exists: only the replay lane drives a reload inside a plan step through the real cycle.
- `tests / mutation` (job 144188235300): `MUTATION TABLE REFUSED -- 1076 unpinned site(s) against 1072 ... 4 of them added by this diff`. `3ceb90fe5b`'s parent `2defe565e2` pins the four (`--pin-killed --base 0cb4942b`). `tests/mutation_table.py --anchor` re-verified each at this head (see `## Figures`), and `tools/pr/ci_predict.py --base 2bccf085c1 --only mutation` predicts no red. The cheaper detector is prepr step 6d, already run.
- `tests / mutation-autofix` (job 144241404900): its report names the same four kills as unpinned. Answered by the same pins.
- `tests / nightly-ha (stable)` (job 144188946558): `FAILED: 2 of 66 checks: ['contract:real_provider', 'run:exit_status']`. This is inherited from main: main's scheduled Nightly run 47008881806 at 7c9ffb609d fails the same two checks (job 143921244402, `2 of 63 contracts FAILED`). Here the count is `2 of 71`: the eight contracts this diff adds all pass. `tests/ha_contract.py --contracts-only` against Home Assistant 2026.11.3 locally reads `ALL 71 contracts PASSED` at this head. No cheaper detector exists for this diff: the red follows the live stable release, not the tree.
- `tests / nightly-status` (job 144188235133): `NIGHTLY FAILED: nightly-ha (stable), slow failed last night`. It reports main's Nightly run 47008881806, not this head.
- `tests / closures` (job 143967858146, at the ancestor `2d665d770e`): `UNDER-SCOPED: tests/boost_duration.py` and `tests/features_actuation.py` read `tests/hastub/homeassistant/helpers/dispatcher.py`, the stub this diff adds. Both closures list it at this head, and `tests / closures` is green at `df9c92cdfb`. The cheaper detector is `tools/pr/ci_predict.py`'s closures arm, which prints no red at this head.
- `pr-contract / pr-contract` (job 144242187244) and `gate` (job 144243364456): they mirror the reds above. This body names each of them.

## Unpinned sites

- `custom_components/heatpump_optimizer/arbiter_record.py:35 CONST`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:104 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:109 CLAMP_DROP`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:111 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:129 CMP_BOUND*2`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:130 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:132 CMP_BOUND`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:133 CMP_BOUND`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:136 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:139 CMP_BOUND*2`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:140 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:156 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:158 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:170 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:172 BOOLOP`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:172 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:174 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:176 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:182 BOOLOP`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:182 CMP_BOUND`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:190 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:195 BOOLOP`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:208 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:211 BOOLOP`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:211 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/duty_ledger.py:95 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/pump_arbiter.py:1839 CMP_BOUND`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/pump_arbiter.py:1847 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/pump_arbiter.py:2025 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/sensor.py:291 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/sensor.py:989 BOOLOP`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/sensor.py:998 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/supply_hold.py:209 BOOLOP`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/supply_hold.py:211 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/supply_hold.py:217 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`)
- `custom_components/heatpump_optimizer/supply_hold.py:219 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`)

## Forward-carry

- Note items n2 and r3 (a top-of-tank sensor lagging a charge, a 1 degC resolution rounding a sub-1 K rise to `no-rise`) are unmeasured: no tank series from the contributor is in the tree, and `TANK_RISE_C` is unchanged. Landed in `dev/programme/rosters/wave-r11-groups.json` (the group's `carry`) on `handoff/audit-r11-roster` 8fe7e718a2. Carry: R11-OUTSIDE-DHW-SHORT-CHARGE
- Note item n3: `async_remove_entry` forgets only the off-restore record of the integration's stores, so the ledger's rows stay with the written record they ride on. Carry: dismissed: not this group's seam and not made by it; every store but one shares it

## Friction

- design-note: stale: the note placed the sensor's row in README.md's table and moved its counts, but `tests/doc_claims.py` and `tests/entities.py` count a default install, where the sensor is not built. Carry: dismissed: resolved in this branch, the README unchanged and configuration.md documenting the sensor
