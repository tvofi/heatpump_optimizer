For #3529 (the roster lists the issue with no `fixes`, so this pull request does not close it). Thank you, @Bankaifan: your CSV, with the select and the pump's own sensor side by side for each restart, showed exactly when and how long the mode was wrong.

**Cause (step 1, measured).** After a restart the select read Heating + DHW because of the unload's own hand-back. Nothing writes it at start-up. `__init__.async_unload_entry` ran `off_restore.async_restore(..., "unload")`, which ran the row release `pump_arbiter._release_row`. That writes `baseline_row`, and with no duty `_mode_for` returns `MODE_HEAT_DHW` (origin/main `pump_arbiter.py:1369` "return pump_mode.MODE_HEAT_DHW if pump_mode.option_for"). The setup that follows makes no arbiter pass before its first solve: `async_setup_entry` builds the coordinator with `skip_first_solve=True`, and the real solve is the background task `heatpump_optimizer_first_solve`. So the pump held Heating + DHW until that solve landed, the 11-12 minutes in the CSV. The failing test drives the real `async_unload_entry` and `async_setup_entry` (tests/harness.py's `ha_unload_entry`, `ha_setup_entry`) over the arbiter plant of tests/plants.py. With production at the base it prints `FAIL #3529 (ssss)` and `FAIL #3529 (dddd)`: the select ends on Heating + DHW.

**Owner ruling, which this builds** (tvofi, verbatim: "B", on BLOCKED `ff9da19d`): "On unload, defer the ROW hand-back by a grace window. A setup of the same entry inside the window, in a plan mode, cancels it and keeps ROW armed (persisted); the first plan retakes the pump. Removal or disable still hands back at once." This narrows the D16 hand-back ruling (tvofi, 2026-11-15, ADR-004: each written entity is returned to its baseline once, on Off and on every unload) by the owner's own decision. Only the row is deferred. The space set-point, the power switch and every other consumer are still handed back at the unload. #4223's kept-charge rule is untouched: no line of the kept-charge path changes.

**What changed**
- `off_restore.py` owns the grace. `register_release(key, release, keeps=...)` marks a release the unload defers. `async_unload(..., final=)` restores every other key and holds the `keeps` keys back for `UNLOAD_GRACE_S` (300 s). It arms one `async_call_later` timer and persists the deferral as `deferred` beside the armed set; a record with nothing deferred is unchanged. `async_setup` ends the deferral at the next setup: a key whose `keeps` answers True stays armed, the rest are handed back through the new runtime. `async_expire` runs at the window's end and from `async_remove_entry`. It hands the keys back through a `LetGo`, which carries the runtime the unload let go of, since Home Assistant has deleted `runtime_data` by then. After a Home Assistant restart the timer is gone with the process. The persisted deferral makes the next start's setup apply the same rule.
- `pump_arbiter.py`: `ROW` registers `keeps=_retakes`. `_retakes` answers True only where the new runtime `_controls` the pump: a plan mode under duty control. `_controls` is the predicate `own` and `_arbitrate` already spelled inline, now shared by all three. `_release_row` loads the arbiter's record first, so a setup's hand-back after a restart still restores the GCHV night registers (`night_before`).
- `__init__.py`: the unload calls `async_unload`, final when `entry.disabled_by` is set (a disable). Upstream's `ConfigEntries.async_set_disabled_by` sets that attribute before `await self.async_reload(entry_id)`, and `_async_remove` unloads before `entry.async_remove` calls `async_remove_entry` (read in venv-ha's `homeassistant/config_entries.py`). The stub's `ConfigEntry` and tests/harness.py's `FakeEntry` carry upstream's keyword-only `disabled_by=None`, and a new `tests/ha_contract.py` contract pins it. That contract passes on both providers: `PYTHONPATH=tests/hastub python3 tests/ha_contract.py --contracts` and `/opt/hpo/venv-ha/bin/python tests/ha_contract.py --contracts` each print `ALL 70 contracts PASSED`. The setup calls `async_setup` once `runtime_data` is set. The removal calls `async_expire` before `async_forget`.
- `docs/configuration.md` states the five-minute wait and its exceptions. The module docstrings of `pump_arbiter` (hand-back paragraph, `release`) and `off_restore` (an "Unload grace" paragraph) say the same. Two pump_arbiter sentences that were already false are corrected: "Switching the optimizer off writes nothing to it" (the silent switch is in `ROW` since ADR-004) and the claim in `release` that the row had already been written.

**Alternatives not taken**
- A (skip the hand-back only on reloads the integration starts itself) leaves a UI reload and a Home Assistant restart with the defect. The ruling chose B.
- C (carry the plan across the reload and run one arbiter pass at setup) still writes Heating + DHW and then the plan's mode, two writes, and does not cover a restart.
- A bare skip of the unload hand-back would leave a removed integration's pump in its last mode for good.
- Running the deferred release through the new coordinator at the expiry fails. No setup followed, so there is no runtime, which is why `LetGo` carries the old one.

## Head

`f38caa0ba9b34623a8822d7ec70a56f5fb5d2310` on merge base `a794834e32ad205bc95611cf3a17ce553baccaa5` (v10.4.2), stamped 2026-12-12T22:00Z with origin/main at `cd983524fb`; `git merge-tree --write-tree origin/main HEAD` reports no conflict there.

## Mutation proof

The fix's own revert, `ROW` registered without `keeps`:
`PROOF custom_components/heatpump_optimizer/pump_arbiter.py:2401 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
(`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff a794834e32...HEAD --mutant 'custom_components/heatpump_optimizer/pump_arbiter.py:2401 LINE_REVERT' --cmd 'python3 tests/features_actuation.py'`.) With it, the two #3529 rows fail as they do at the base.

Every other line restored to its base text (vacuous_probe rule C), each with the same `--probe ... --cmd 'python3 tests/features_actuation.py'`:
`PROOF custom_components/heatpump_optimizer/__init__.py:467 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
`PROOF custom_components/heatpump_optimizer/off_restore.py:362 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
`PROOF custom_components/heatpump_optimizer/off_restore.py:381 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

Diff sweep `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --diff a794834e32...HEAD --report-only --cmd 'python3 tests/features_actuation.py'`. 65 mutants (`--list` at the head). It prints four `SURVIVED` lines and no others, and each of the four is killed in tests/features.py:
- `__init__.py:461 CALL_DEL` (the first unload pass) and `__init__.py:467 CALL_DEL` (the second, behind the released latch): `PROOF ... killed by tests/features.py` on the block `features_block.py --prelude "exec(open(PRE).read())" 'R11-SEAM-actuation-release: one restore owner' 'R.section("N-service-clamp'`. PRE comes from `--emit-prelude` on the same markers. The killing checks are "design note 3 (later key)" and D16-s3-02.
- `pump_arbiter.py:478 GUARD_OFF` (`own`) and `pump_arbiter.py:1889 GUARD_OFF` (`_arbitrate`'s Off branch): `PROOF ... killed by tests/features.py` on the block `'R.section("pump-duty arbiter' 'R.section("R11-SEAM-actuation-release'`.
- Ledger: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_actuation.py` printed `PIN KILLED: 17 pinned, 0 left unpinned` (the pins are under `tests/mutation_ledger/killed_by/`). The three `own`/`_arbitrate` GUARD_OFF pins that prepr's ledger arm predicted STALE (`fa26a9b8`, `979480be`, `e4bc944c`) are re-keyed to the `_controls` lines (`a78522f7`, `2857d6bb`). Each keeps its old evidence and adds the PROOF above.
- Earlier survivors are now killed by checks this pull request adds: `__init__.py:481 CALL_DEL` (the removal's record drop), `off_restore.py:460 CONST_SWAP` (the expiry's config), the second reload's timer (`held.grace = None`) and the restart-remove guard. A dead re-intersection line and a type alias whose deletion was equivalent are removed.

## Null control

- **The base.** `tests/features_actuation.py` with production from the merge base fails the two #3529 rows (`2` FAIL lines before the missing `UNLOAD_GRACE_S` ends the run). At the head: `ALL 165 FEATURE CHECKS (ACTUATION SEAM) PASSED`.
- **Each #3529 row's own null.** With no unload, the select reads the plan's mode (`Heating` for ssss, `DHW (Hot Water)` for dddd), the same value the reload now ends on.
- **The ruling's ends hand back.** Removal and disable write Heating + DHW and the configured 50 at once and leave no timer. An unload with no setup writes nothing inside the window and arms one 300 s timer. When the window expires it hands the row back. A setup under duty observe or duty off hands it back. Off's first cycle hands it back, because the stored Off is read by a load the setup spawns and may land after the setup decides.
- **D16-s1-04 unchanged.** After a kept reload, a stale plan in place of the first plan gets the baseline row, Heating + DHW. A fresh plan retakes the pump on DHW (Hot Water) and writes no Heating + DHW.
- **Restart.** A Home Assistant restart keeps the plan's mode for a plan-mode setup and hands back under duty observe. Restarted under observe with the night registers held, the setup restores 21:00-05:00 from the persisted record, as it does after a reload.
- **The tests/features.py pin the owner named.** "null control: unload with no fault writes the baseline row" now reads "null control: a disable's unload with no fault writes the baseline row; a reload's defers it (ruling B, #3529)". The fault-hold check above it runs on a disable, the final unload, so it is not vacuously green under the deferral. D16-s3-03 (unload under a held disinfection) runs on a disable for the same reason. `tests/plants.py`'s `_pa_unload` takes `final`, default True (a disable). Every other check that called it keeps the hand-back it pinned.

**Harness at both ends.** The finder's harness is the contributor's CSV, and its per-restart replay has not landed (`## Friction`). In its place, the previous seat's probe (scratch `probe_reload.py`, sha1 `3812c1da0c79245b2a9c6a7a23920179a809095a`, in BLOCKED `ff9da19d`) read `plan=ssss unload=True ... select after = 'Heating + DHW'` and `plan=dddd unload=True ... 'Heating + DHW'` at the base, against `'Heating'` and `'DHW (Hot Water)'` with no unload. Its rows are the #3529 checks above, now driven through the real unload and setup: Heating + DHW at the base, the plan's mode at the head.

## D12 matrix

Cells from `python3 -I tools/audit/enumerate.py d12-cells --pairs --repo .`. Each is named by its printed line and checked by a `tests/features_actuation.py` check of the same name. A reload arm, a Home Assistant restart arm and a pump connection-loss arm (one pass with the pump unavailable, no unload) each write no row and leave it as the plan's pass left it. Null control, every cell: the same plant unloaded with no setup is handed back at the expiry exactly when the plan's pass had moved the row.
- `CONF_HEAT_PUMP_MODE_ENTITY` x `CONF_DHW_TEMP_ENTITY` (with `dhw_enabled`) x `CONF_HEAT_PUMP_DUTY_ENTITY` (#4223's actual-duty sensor, reading the pump's own charge), every pair present/absent, x restart `reload|restart|loss`: 24 checks, `D12 cell CONF_HEAT_PUMP_MODE_ENTITY=<present|absent> & CONF_DHW_TEMP_ENTITY=<...> & CONF_HEAT_PUMP_DUTY_ENTITY=<...> & restart=<kind>`. All 24 `ok`. The printed pairs: `pair CONF_HEAT_PUMP_DUTY_ENTITY=absent|present & CONF_HEAT_PUMP_MODE_ENTITY=absent|present`, `pair CONF_DHW_TEMP_ENTITY=absent|present & CONF_HEAT_PUMP_MODE_ENTITY=absent|present`, `pair CONF_DHW_TEMP_ENTITY=absent|present & CONF_HEAT_PUMP_DUTY_ENTITY=absent|present`.
- `pair CONF_HEAT_PUMP_MODE_ENTITY=present & pump_duty_mode=control|observe|off`: control keeps (the #3529 rows); observe and off hand back at the setup ("a reload into duty observe/off"). `pump_arbiter._retakes` over operation mode {auto, off} x duty {control, observe, off} is True only at (auto, control), and an entry with no runtime keeps nothing.
- `pair CONF_HEAT_PUMP_MODE_ENTITY=present & operation_mode=off`: handed back by Off's first cycle at the latest ("a reload into Off").
- Unconfigured keys behave exactly as before. An install whose rows the arbiter never armed has nothing deferred and its off-restore record has no `deferred` key ("no off-restore record is left naming a deferral"). `tests/golden.py` is green in the scoped run (below).

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` at the head: `ALL 165 FEATURE CHECKS (ACTUATION SEAM) PASSED`. At the base production (`git stash push custom_components/`): 2 FAIL lines, then `AttributeError: ... 'UNLOAD_GRACE_S'`.
- `PYTHONPATH=tests/hastub python3 tests/features.py` at `7ee4bcc4df`: `ALL 6489 FEATURE CHECKS PASSED`. The head differs from it only in `tests/mutation_ledger/`, a docs wording and a test comment: `git diff --name-only 7ee4bcc4df f38caa0ba9` names no production file.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"`: `MODE: SCOPED -- 38 script(s) run, 3 scoped out`. Each of the `scope.run` scripts was run with `PYTHONPATH=tests/hastub` except `tests/stress.py` (left to CI, fixer.md step 5) and `tests/features.py` (the line above), on `7ee4bcc4df`. 35 exit 0. `tests/doc_claims.py` failed on a history phrase in the new docs sentence and a 41-word test comment, both repaired at the head, where it reads `ALL 473 checks PASSED`. `tests/golden.py` (GOLDEN_MODE=drift, ref defaulting to origin/main) printed `DRIFT config_flow: 1 leaves moved vs origin/main`, the field `curve_learning_enabled`, which origin/main gained after the merge base. Against the merge base, `GOLDEN_MODE=drift GOLDEN_REF=a794834e32 PYTHONPATH=tests/hastub python3 tests/golden.py` prints no DRIFT line and `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, exit 0. Both claim files are byte-identical to the merge base.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `module_excess_loc` read +18 with the first cut, all of it in `pump_arbiter.py`, past the 2000-line limit. It was paid in the same module: the shared `_controls` (own, `_arbitrate`, `_retakes`), the two false sentences corrected above, and the space set-point paragraph folded into the hand-back paragraph, whose detail `_arm_space` and `_edited` carry. No budget is re-recorded or raised.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>` (the owner's scoped ruling) at the head: `PRE-PR: f38caa0ba9b34623a8822d7ec70a56f5fb5d2310 00000000000000000 rc=0`, with `CI PREDICT: no closures, fast, governance or instrument red predicted against cd983524fb22`. The round note's `vacuous_probe.py --head HEAD --base a794834e32 --body <body>`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`. tests/features.py keeps its 106244 lines, and the new span's home is the actuation seam (`--seam tests/features_actuation.py`).

## Architecture score

Architecture score: dS +0.0012 (`python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`)

- `coord_footprint` 2472 -> 2470: `own`, a function handed the coordinator, lost two statements to the shared `_controls` predicate.

## Red checks

none

## Forward-carry

none

## Friction

fixer-step-3: cost: the finder's harness, the contributor's per-restart CSV replay (`refs/heads/handoff-wip/r11-outside-restart-baseline-write-replay`, REPLAY.md), had not landed at this handoff: `git ls-remote origin 'refs/heads/handoff-wip/r11-outside-restart-baseline-write*'` lists only the step and comms refs. B is proved by the probe and the D12 matrix above. This seat does not fetch the attachment, which the proxy refuses. Carry: dismissed: the replay is a local seat's on its own ref, which the reviewer reads at the frozen head once it lands

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
