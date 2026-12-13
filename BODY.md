For #3529 (the roster lists the issue with no `fixes`, so this pull request does not close it). Thank you, @Bankaifan: your CSV, with the select and the pump's own sensor side by side for each restart, showed exactly when and how long the mode was wrong.

**Title.** The restart half does not reproduce under Home Assistant's own stop (below), so the title should read: *A reload no longer hands the pump select back to Heating + DHW: the unload defers it five minutes*. The opener retitles.

**Cause (step 1, measured).** After a reload the select read Heating + DHW because of the unload's own hand-back. Nothing writes it at start-up. `__init__.async_unload_entry` ran `off_restore.async_restore(..., "unload")`, which ran the row release `pump_arbiter._release_row`. That writes `baseline_row`, and with no duty `_mode_for` returns `MODE_HEAT_DHW` (origin/main `pump_arbiter.py:1369` "return pump_mode.MODE_HEAT_DHW if pump_mode.option_for"). The setup that follows makes no arbiter pass before its first solve: `async_setup_entry` builds the coordinator with `skip_first_solve=True`, and the real solve is the background task `heatpump_optimizer_first_solve`. So the pump held Heating + DHW until that solve landed, the 11-12 minutes in the CSV. The failing test drives the real `async_unload_entry` and `async_setup_entry` (tests/harness.py's `ha_unload_entry`, `ha_setup_entry`) over the arbiter plant of tests/plants.py. With production at the base it prints `FAIL #3529 (ssss)` and `FAIL #3529 (dddd)`: the select ends on Heating + DHW.

**A Home Assistant restart, measured under upstream's stop.** Upstream 2026.12.0's `ConfigEntries._async_shutdown` (on `EVENT_HOMEASSISTANT_STOP`) calls only `entry.async_shutdown()`, whose body is `self.async_cancel_retry_setup()`: a stop never runs `async_unload_entry`. The stub's `ConfigEntry` now carries that body, tests/harness.py's `ha_stop(hass)` drives it, `FakeEntry` takes the stub's two methods, and a new `tests/ha_contract.py` contract ("a Home Assistant stop only cancels the entry's setup retry: no unload, runtime_data kept") runs it on both providers. `_rb_scn`'s `restart` arm is now that stop, then a new hass, a new entry and a setup over the same store. With production at the base `ec99a2d6cf` and this head's tests, it writes no row: the select stays on the plan's mode, `Heating` for ssss and `DHW (Hot Water)` for dddd, and every armed key stays in the record (Figures). The CSV's restart symptom does not reproduce in this integration, so this pull request claims only the reload. A restart that read Heating + DHW has a cause this harness does not reach; the replay (`## Friction`) is where it would show.

**The restart the persisted deferral serves.** An unload whose 300 s window is still open when Home Assistant stops, for example a reload whose setup has not landed: the timer dies with the process, and the next start's setup reads the `deferred` key from the store and applies the same rule. That case is its own arm, `unload-stop` (an unload, then `ha_stop`, then the new process), and it carries every check that drove the old arm: ruling B's persisted-deferral check, the night-register hand-back, the removal with no runtime, and 8 D12 cells. At the base it writes Heating + DHW (Figures).

**Owner ruling, which this builds** (tvofi, verbatim: "B", on BLOCKED `ff9da19d`): "On unload, defer the ROW hand-back by a grace window. A setup of the same entry inside the window, in a plan mode, cancels it and keeps ROW armed (persisted); the first plan retakes the pump. Removal or disable still hands back at once." This narrows the D16 hand-back ruling (tvofi, 2026-11-15, ADR-004: each written entity is returned to its baseline once, on Off and on every unload) by the owner's own decision. Only the row is deferred. The space set-point, the power switch and every other consumer are still handed back at the unload. #4223's kept-charge rule is untouched: no line of the kept-charge path changes.

**What changed**
- `off_restore.py` owns the grace. `register_release(key, release, keeps=...)` marks a release the unload defers. `async_unload(..., final=)` restores every other key and holds the `keeps` keys back for `UNLOAD_GRACE_S` (300 s). It arms one `async_call_later` timer and persists the deferral as `deferred` beside the armed set; a record with nothing deferred is unchanged. `async_setup` ends the deferral at the next setup: a key whose `keeps` answers True stays armed, the rest are handed back through the new runtime. `async_expire` runs at the window's end and from `async_remove_entry`. It hands the keys back through a `LetGo`, which carries the runtime the unload let go of, since Home Assistant has deleted `runtime_data` by then. An unload whose window is still open when Home Assistant stops loses its timer with the process; the persisted deferral makes the next start's setup apply the same rule. That is the only restart the deferral serves: a Home Assistant stop runs no unload (below).
- `pump_arbiter.py`: `ROW` registers `keeps=_retakes`. `_retakes` answers True only where the new runtime `_controls` the pump: a plan mode under duty control. `_controls` is the predicate `own` and `_arbitrate` already spelled inline, now shared by all three. `_release_row` loads the arbiter's record first, so a setup's hand-back after a stop inside the window still restores the GCHV night registers (`night_before`).
- `__init__.py`: the unload calls `async_unload`, final when `entry.disabled_by` is set (a disable). Upstream's `ConfigEntries.async_set_disabled_by` sets that attribute before `await self.async_reload(entry_id)`, and `_async_remove` unloads before `entry.async_remove` calls `async_remove_entry` (read in venv-ha's `homeassistant/config_entries.py`). The stub's `ConfigEntry` and tests/harness.py's `FakeEntry` carry upstream's keyword-only `disabled_by=None`, and a new `tests/ha_contract.py` contract pins it. That contract passes on both providers: `PYTHONPATH=tests/hastub python3 tests/ha_contract.py --contracts` and `/opt/hpo/venv-ha/bin/python tests/ha_contract.py --contracts` print `ALL 91 contracts PASSED` and `ALL 71 contracts PASSED` at this head (the stub carries more contracts than the real package runs). The setup calls `async_setup` once `runtime_data` is set. The removal calls `async_expire` before `async_forget`.
- `docs/configuration.md` states the five-minute wait and its exceptions; its restart case is the next start after Home Assistant stops inside the five minutes. The module docstrings of `pump_arbiter` (hand-back paragraph, `release`) and `off_restore` (an "Unload grace" paragraph) say the same. Two pump_arbiter sentences that were already false are corrected: "Switching the optimizer off writes nothing to it" (the silent switch is in `ROW` since ADR-004) and the claim in `release` that the row had already been written.

**Alternatives not taken**
- A (skip the hand-back only on reloads the integration starts itself) leaves a UI reload with the defect. The ruling chose B.
- C (carry the plan across the reload and run one arbiter pass at setup) still writes Heating + DHW and then the plan's mode, two writes.
- A bare skip of the unload hand-back would leave a removed integration's pump in its last mode for good.
- Running the deferred release through the new coordinator at the expiry fails. No setup followed, so there is no runtime, which is why `LetGo` carries the old one.

- This repair (verdict `9ba46fbc` at `bc888b2a`): the restart claim is dropped from `docs/configuration.md` ("or at the next start after Home Assistant stops" now reads "a reload, or the next start when Home Assistant stops inside them") and from `off_restore.py`'s "Unload grace" sentence ("An unload still deferred when Home Assistant stops loses its timer with the process; the persisted deferral leaves the next start's setup to decide"), and `async_setup`'s and `async_expire`'s docstrings name the stop inside the window. The pre-existing "a Home Assistant stop included" sentences on main (`__init__.py`'s unload comment, `room_record.py:92`, `docs/heat-curve.md:217,290`) are untouched: no sentence this diff adds or changes contradicts them, since none states whether a stop unloads.

**The verdict's two owed items.**
1. *A restart arm that drives the upstream stop, with the base reading.* `restart` is `ha_stop` (no unload) then the new process. Base reading: no row written, for ssss and dddd (Figures, `PROBE ... restart`). It does not reproduce, so the restart claims are dropped (title above, docs, docstring); the checks "#3529 (ssss|dddd): a Home Assistant restart unloads nothing ..." pin the arm at this head.
2. *The persisted deferral's real use.* Named and checked: `unload-stop`, "ruling B: an unload whose window is still open when Home Assistant stops: the persisted deferral keeps the plan's mode for the next start's plan-mode setup; null control: set up under duty observe it hands the row back (Heating + DHW, 50)".

## Head

`c5622fd5f3e2884a03a1c354473475d072744328` on `bc888b2a3e65d4aa75610d114d4d296cabcc09f8` (the PR's live head, REST `pulls/4265`; GitHub read it `dirty`). `1d2418c78b` merges origin/main `9352f485a7` into it: `git merge-tree --write-tree origin/main bc888b2a` reported a conflict in `tests/features_actuation.py`, two sections appended at the same place (this PR's R11-OUTSIDE-RESTART-BASELINE-WRITE and main's R11-SEAM-MODE-LABEL-SPLICE); both kept whole, one after the other. The commits after it are this repair. Stamped 2026-12-13T04:05Z with origin/main at `9352f485a7`.

## Mutation proof

The fix's own revert, `ROW` registered without `keeps`, at this head (merge base `9352f485a7`):
`PROOF custom_components/heatpump_optimizer/pump_arbiter.py:2401 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
(`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 9352f485a7...HEAD --mutant 'custom_components/heatpump_optimizer/pump_arbiter.py:2401 LINE_REVERT' --cmd 'python3 tests/features_actuation.py'`.) With it, the two #3529 reload rows fail as they do at the base.

Every other line `--list` draws as `LINE_REVERT` (vacuous_probe rule C), each with the same `--probe ... --cmd 'python3 tests/features_actuation.py'` at this head:
`PROOF custom_components/heatpump_optimizer/__init__.py:468 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
`PROOF custom_components/heatpump_optimizer/off_restore.py:362 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
`PROOF custom_components/heatpump_optimizer/off_restore.py:381 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

This repair changes no production statement (docstrings and a doc sentence only). Its own mutants, by hand:
- The harness arm: `restart` unloading again (`kind not in ("none", "loss")`) turns `2 of 194 FEATURE CHECKS (ACTUATION SEAM) FAILED`, the two "#3529 (ssss|dddd): a Home Assistant restart unloads nothing" rows (the record keeps only the row).
- The stub: `async_shutdown` also deleting `runtime_data` turns the new contract red, `1 of 91 contracts FAILED` ("a Home Assistant stop only cancels the entry's setup retry").
- The persisted deferral: `off_restore._save` never writing `deferred` (`if held.deferred:` -> `if False:`) turns 3 checks red: the in-window null control, ruling B's unload-stop check and the unload-stop night-register check. So the unload-stop arm reads the store, not the timer.

Diff sweep and ledger from the previous head stand for the unchanged production lines: `__init__.py` unload passes and `own`/`_arbitrate` GUARD_OFF killed in tests/features.py; ledger pins under `tests/mutation_ledger/killed_by/` (MUTPIN).

## Null control

- **The base.** `tests/features_actuation.py` with production from `ec99a2d6cf` fails the two #3529 reload rows, then stops on the missing `UNLOAD_GRACE_S` (`AttributeError`). At the head: `ALL 194 FEATURE CHECKS (ACTUATION SEAM) PASSED`.
- **Each #3529 reload row's own null.** With no unload, the select reads the plan's mode (`Heating` for ssss, `DHW (Hot Water)` for dddd), the same value the reload now ends on.
- **The restart rows' null.** A reload's unload leaves only `pump_arbiter_row` armed; the stop leaves `pump_arbiter_row` and `pump_arbiter_space` (and the rest) in the record, so the row tells a stop from an unload. They pass at the base too: they pin the arm, not a fix.
- **The ruling's ends hand back.** Removal and disable write Heating + DHW and the configured 50 at once and leave no timer. An unload with no setup writes nothing inside the window and arms one 300 s timer. When the window expires it hands the row back. A setup under duty observe or duty off hands it back. Off's first cycle hands it back.
- **D16-s1-04 unchanged.** After a kept reload, a stale plan in place of the first plan gets the baseline row, Heating + DHW. A fresh plan retakes the pump on DHW (Hot Water) and writes no Heating + DHW.
- **The tests/features.py pin the owner named.** "null control: a disable's unload with no fault writes the baseline row; a reload's defers it (ruling B, #3529)"; tests/features.py is green in the scoped run (Figures).

**Harness at both ends.** The finder's harness is the contributor's CSV, whose per-restart replay has not landed (`## Friction`). In its place the reviewer's `truerestart` arm (verdict/4265 `evidence/probe_true_restart.py`) is now the tree's `restart` arm; the probe below, sha1-cited, runs it at both ends.

## D12 matrix

Cells from `python3 -I tools/audit/enumerate.py d12-cells --pairs --repo .`. Each is named by its printed line and checked by a `tests/features_actuation.py` check of the same name. The restart axis has four values: `reload`, `restart` (Home Assistant's stop, no unload), `unload-stop` (an unload, then the stop inside its window) and `loss` (one pass with the pump unavailable, no unload); each writes no row and leaves it as the plan's pass left it. Null control, every cell: the same plant unloaded with no setup is handed back at the expiry exactly when the plan's pass had moved the row.
- `CONF_HEAT_PUMP_MODE_ENTITY` x `CONF_DHW_TEMP_ENTITY` (with `dhw_enabled`) x `CONF_HEAT_PUMP_DUTY_ENTITY`, every pair present/absent, x restart `reload|restart|unload-stop|loss`: 32 checks, `D12 cell CONF_HEAT_PUMP_MODE_ENTITY=<present|absent> & CONF_DHW_TEMP_ENTITY=<...> & CONF_HEAT_PUMP_DUTY_ENTITY=<...> & restart=<kind>`. All 32 `ok`. The printed pairs: `pair CONF_HEAT_PUMP_DUTY_ENTITY=absent|present & CONF_HEAT_PUMP_MODE_ENTITY=absent|present`, `pair CONF_DHW_TEMP_ENTITY=absent|present & CONF_HEAT_PUMP_MODE_ENTITY=absent|present`, `pair CONF_DHW_TEMP_ENTITY=absent|present & CONF_HEAT_PUMP_DUTY_ENTITY=absent|present`.
- `pair CONF_HEAT_PUMP_MODE_ENTITY=present & pump_duty_mode=control|observe|off`: control keeps (the #3529 rows); observe and off hand back at the setup ("a reload into duty observe/off"; after an unload-stop, observe hands back too). `pump_arbiter._retakes` over operation mode {auto, off} x duty {control, observe, off} is True only at (auto, control), and an entry with no runtime keeps nothing.
- `pair CONF_HEAT_PUMP_MODE_ENTITY=present & operation_mode=off`: handed back by Off's first cycle at the latest ("a reload into Off").
- Unconfigured keys behave exactly as before. An install whose rows the arbiter never armed has nothing deferred and its off-restore record has no `deferred` key ("no off-restore record is left naming a deferral"). Goldens: `GOLDEN_MODE=drift GOLDEN_REF=9352f485a7 PYTHONPATH=tests/hastub python3 tests/golden.py` prints `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)`, exit 0.

## Figures

- Base reading of the restart arms: a probe made mechanically from this head's `tests/features_actuation.py` (the file through `_rb_run`, `_rb_or.UNLOAD_GRACE_S` read with `getattr(..., 300.0)`, then `_rb_run(d, kind=k)` for d in ssss, dddd and k in none, restart, unload-stop, reload, printing the row writes, the row after and the persisted record's armed keys); scratch `probe_restart_arm.py`, sha1 `1356e02d0434209c633e446b2f4e698b9e3d9ee1`. Production from `ec99a2d6cf` with this head's tests:
  - `PROBE ssss restart before ('Heating', '50') row-writes [] after ('Heating', '50') disk-armed [... 'pump_arbiter_row', 'pump_arbiter_space']` (all 7 keys, as `none`)
  - `PROBE dddd restart before ('DHW (Hot Water)', '50') row-writes [] after ('DHW (Hot Water)', '50')`, all 7 keys
  - `PROBE ssss unload-stop ... row-writes [('select.pump_mode', 'Heating + DHW')] after ('Heating + DHW', '50') disk-armed []`, and the same for dddd and for `reload`.
  At this head: `restart` the same as the base; `unload-stop` and `reload` write no row, the plan's mode after, `disk-armed ['pump_arbiter_row']`.
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` at the head: `ALL 194 FEATURE CHECKS (ACTUATION SEAM) PASSED` (184 after the main merge, +2 restart rows, +8 unload-stop cells).
- `PYTHONPATH=tests/hastub python3 tests/ha_contract.py --contracts`: `ALL 91 contracts PASSED`; `/opt/hpo/venv-ha/bin/python tests/ha_contract.py --contracts` (homeassistant 2026.12.0): `ALL 71 contracts PASSED`, the new stop contract `ok` on both.
- `GATE_SCOPE=auto PYTHONPATH=tests/hastub ./tests/run.sh`: `MODE: SCOPED -- 38 script(s) run, 3 scoped out`. Every script it ran exited 0 (tests/features.py `ok` in 1215 s, tests/features_actuation.py, tests/doc_claims.py, tests/entities.py, tests/ha_contract.py among them) except two: `tests/golden.py` in the lane's `GOLDEN_MODE=strict` against the committed fixtures, whose solver floats moved in every scenario (BLAS, CLAUDE.md rule 3; the drift run against the merge base above is clean), and `tests/stress.py`, which I stopped, left to CI's required mutation check (fixer.md step 5). `tests/harness_headers.py`, which run.sh runs after stress, run alone: `ALL 112 HARNESS HEADER CHECKS PASSED`. `tests/mutation_table.py --pin-killed --base origin/main` (all scripts, and `--scripts tests/features_actuation.py`): `PIN KILLED: nothing to pin`, `0 new unpinned site(s) against 9352f485a7`.
- `python3 tests/closure.py no-copies`: `COPY-CLAIMED: tests/debug_collect.py defines 'kept', which is production's slab_seed.kept`, exit 1; the same at origin/main `9352f485a7` (checked there), so main's, not this diff's.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. No budget re-recorded or raised.
- `python3 vacuous_probe.py --repo . --head HEAD --base 9352f485a7 --body BODY.md` (the round note's vacuous probe): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (4 line revert(s), 0 hand-owed)`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` (the owner's scoped ruling) at the head: `PRE-PR: c5622fd5f3e2884a03a1c354473475d072744328 00000000000000000 rc=0`, with `CI PREDICT: no closures, fast, governance or instrument red predicted against 9352f485a7d5`.

## Architecture score

Architecture score: dS +0.0012 (`python3 tools/audit/archscore/score.py --diff 9352f485a7`)

- `coord_footprint` 2485 -> 2483: `own`, a function handed the coordinator, lost two statements to the shared `_controls` predicate.

## Red checks

none

## Forward-carry

none

## Friction

fixer-step-3: cost: the finder's harness, the contributor's per-restart CSV replay (`refs/heads/handoff-wip/r11-outside-restart-baseline-write-replay`, REPLAY.md), had not landed at this handoff; the restart half is measured on the harness's upstream-stop arm instead, and does not reproduce. Carry: dismissed: the replay is a local seat's on its own ref, which the reviewer reads at the frozen head once it lands
closure-no-copies: cost: `tests/closure.py no-copies` is red at origin/main `9352f485a7` (`tests/debug_collect.py` `kept` against `slab_seed.kept`, from main's own merges), outside this diff. Carry: dismissed: main's own red, outside this pull request's seam

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
