The duty ledger read hot water from the operating-mode select alone, so a select that shows the optimizer's own write (an `optimistic` template) scored every hot-water step on the write. Part 2 of R11-OUTSIDE-DHW-EVIDENCE, as the approved design names it (design.md at 49fe4a31769018bf099cd253b10f86ec044beec7, `Design review: approve` in design-verdict 127d4341a5, round 2): from outside issue #4243 by nickles-lee. Part 1 (documentation) shipped as #4246.

- `inputs.read_dhw_running(hass, entity_id)`: the DHW set-point entity's hot-water evidence, `bool | None`. Only a `climate` answers: its `hvac_action` decides (`heating` True; `idle` and `off` False; any other action None), and with no action its mode `off` is False and any other mode None. `unavailable`/`unknown`/missing is None.
- `inputs.reads_back(hass, entity_id)`: False exactly when the state's `assumed_state` is True (`inputs.ASSUMED_STATE_ATTR`, held to Home Assistant's `ATTR_ASSUMED_STATE` by a `tests/ha_contract.py` const probe and a `block_duty` check).
- `duty_ledger.dhw_evidence(served, climate, mode_dhw, reads_back)`: the actual-duty role's live reading (`served`, `pump_signals.read_duty` of `heat_pump_duty_entity`, #4223) decides first, `dhw` True and `space`, `defrost`, `idle` False; unread (unconfigured, stale past its 30 min age, unavailable, an unmapped word), the climate overrules the select; without either, a select that reads back decides; one that does not is no evidence (None).
- `duty_ledger.observe` takes the evidence as `dhw_mode: bool | None` plus `dhw_echo` (the select shows DHW, read back or not). The row gains `dhw_read` and `dhw_echo`. `_actual(row, rose, planned)`: on a measured run, a rise or evidence is `dhw`; else `space` when a pass read the kind; else a `dhw`/`both` step is None; else (space, idle, baseline) the echo as today. `step_verdict`: `actual is None` on a measured run with the tank flat at both ends closes `no-rise`, otherwise `unknown`.
- `pump_arbiter._observe` reads the four and passes them (the duty through `pump_signals.read_duty(_reader(...))`, the reader `_served` already uses, so its age gate and vocabulary are the leg logic's); `_observed` reads the slot's state once instead of three times (the payment, `## Figures`).
- `docs/configuration.md`, *A select that shows what was written*: the echo caveat updated now that the duty sensor and the climate are read, with the ESPHome residual naming the duty sensor as its remedy; the **Duty under way** row says the ledger reads it.
- `pump_arbiter`'s module docstring named the mode select alone as the ledger's evidence; it now names `duty_ledger.dhw_evidence` (the `module_excess_loc` payment, `## Figures`).
- `dev/audit/harnesses/dhw_echoed_mode.py`: the finder's harness ported, with `--assumed`, `--climate off|heating` and `--duty STATE`.

**Where the duty role sits.** First, above the climate. The duty sensor is the pump's own report of the duty it serves this minute, a status nothing writes, configured for exactly that question; the climate's `hvac_action` answers a narrower one, whether the hot-water thermostat is calling, which the pump may not be serving yet. Where the two disagree, the step is scored on the duty the device reports. The alternative, the climate first, would leave row 13's `duty heating` under a climate `heating` scored `delivered`, the reviewer's case on a climate install. Defrost and idle count as not hot water: a pass in either made none; `dhw_mode` is an OR over the step, so a defrost inside a hot-water run does not erase the run's earlier hot-water passes.

**Changed behaviour the verdict's fixer note 1 asks to state:** on a select with `assumed_state` and no climate evidence, a closed row's `dhw_min` is 0 on every step (rows 4, 4s, 4i): the echo's minutes are not hot-water minutes. On a readback select it is unchanged (the row 2 and row 4s checks pin both sides). Row 11 (a climate reporting `heating` on a planned space step turns `delivered` into `dhw-instead`) is the design's own red-tested change.

**Changed behaviour on an install with the duty sensor set** (none without it, rows 1-11): while the sensor reads, it alone decides a pass's hot-water evidence, so a hot-water step on duty `heating` closes `space-instead` with `dhw_min` 0 under any select or climate (row 13, #4243's case), one on duty `hot_water` closes `delivered` under an `assumed_state` select or a climate off (row 12), and a planned space step on duty `hot_water` closes `dhw-instead` (row 12s).

Closes #4243

## Head

`7665aef620e59953a1db0f8e345fc3f87932222f`: a merge of the PR head `9a4f749941fcee514e0c545b35f7bdec3d47f964` (the bot's `ci: pin killed mutants`) into the returned head `3f04baa7b94e4e1eadca7dba23bbb9d671247960`, its seven add/add conflicts under `tests/mutation_ledger/killed_by/` (`duty_ledger.py/_actual.GUARD_OFF.{0143b359,2699c754,39640cdd}`, `duty_ledger.py/dhw_evidence.{GUARD_OFF.86c6ff13,RETURN_DEL.da91d89a}`, `inputs.py/{read_dhw_running.RETURN_DEL.5c7d4dd4,reads_back.RETURN_DEL.2e253df9}`) taken from `3f04baa7` (the same mutants, its reasons from the larger test set), then `origin/main` at `884ac91c80b41cb9b7d40d73830bf97e43f94684` merged by the drivers with no conflict; the re-pin `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`; 2026-12-13 00:49 UTC.

`3f04baa7b94e4e1eadca7dba23bbb9d671247960`: a merge of `origin/main` at `ac7f830f4aab2ca4a7e998a5e2ae616fd4ca82b3` into the repair head `63d10c0a6b68efed5d7ec3aff11146cf0ad6f893`, one hand-resolved file: `tests/features.py` (the #2492 re-freeze check's `_observe` input keeps this branch's `hass=None` and main's `draw=None`). `tests/closures.json` resolved by the ledger merge driver. The code past `63d10c0a6b` is unchanged; seven commits on `ddaa547f289ce76f38c6fa9fe60150315fa2f95e` (the previous head, the fix review's measuring surface: probe/rev-4258-caa91ca6): the fix (3ff8f3c25d), the docs (59183d27e6), the harness's `--duty` arm (e10740f4c0), the no-DHW-set-point cell (13721cc7b9), the 14 killed-mutant pins (c85c87a943), the fix review's probe landed as `dev/audit/harnesses/dhw_duty_entity.py` (0cb79e12fc, fixer.md step 18) and its closure entry (63d10c0a6b).

Merged head `3f04baa7b94e4e1eadca7dba23bbb9d671247960` on merge base `ac7f830f4aab2ca4a7e998a5e2ae616fd4ca82b3`, 2026-12-12 23:46 UTC; the figures below were measured at `63d10c0a6b68efed5d7ec3aff11146cf0ad6f893` on merge base `34f1196f9e2e5507311b30154e405ac13c212272` and the merge moves no production line of this diff.

## Mutation proof

Failing test first, this pass: the `_dhw_evidence` duty rows (`precedence: the actual-duty role's reading`, rows 12, 13, 13-flat, 14, 15-null-control, 12-13 on space and idle steps) and the extended climate-precedence check, run with `tests/block_duty.py` at the head against `ddaa547f28`'s production tree (`git archive ddaa547f28`, the head's `tests/block_duty.py` copied in): `8 of 282 BLOCK DUTY CHECKS FAILED`, the six duty checks on `predicate false` (the reviewer's defect: the closed row ignores the sensor) and the two precedence checks on `dhw_evidence() takes 3 positional arguments but 4 were given`. Row 15 (stale, unavailable, unmapped) passes at both: it is the sensor-unread null control. At the head: `ALL 282 BLOCK DUTY CHECKS PASSED`, and under `cloud-setup.sh --kernels`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none`.

`python3 tools/audit/seat/mutant_run.py --probe --diff ddaa547f289ce76f38c6fa9fe60150315fa2f95e...HEAD --mutant '<site> <op>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/block_duty.py'`, over every mutant `--list` draws on this pass's production delta (5):

- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:69 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit` (the fix's own revert: `dhw_evidence` without the duty)
- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:80 GUARD_OFF: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit` (the duty branch off)
- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:81 RETURN_DEL: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1839 CONST_SWAP: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit` (`read_duty(...)[1]`, the stamp for the duty)
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1839 STMT_DEL: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`

The whole PR's diff at the head, re-taken (the verdict's stale-figure note: the earlier figures held at 962e148eb7, not at ddaa547f28): `mutant_run.py --list --diff $(git merge-base origin/main HEAD)...HEAD --path custom_components/` draws 51. Its three `LINE_REVERT` lines, each `--probe` at the head:

- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:203 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:204 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1844 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1843 LINE_REVERT` (not drawn by `--list`), applied by hand at the head in a `git archive HEAD` copy: killed by `tests/block_duty.py`, rc 1 on `SyntaxError: keyword argument repeated: faulted` (its base text pairs with the base's next line); its pair `:1844 LINE_REVERT` is the `PROOF` above, so the `_observe` call's revert is proven through that line.

The 51 driven by `mutant_run.py --diff $(git merge-base origin/main HEAD)...HEAD --path custom_components/ --cmd 'env PYTHONPATH=tests/hastub python3 tests/block_duty.py'` at the head: the driver prints only survivors (`mutant_run.py`'s diff mode), and printed one: `SURVIVED custom_components/heatpump_optimizer/pump_arbiter.py:1519 STMT_DEL  pass`, the `_observed` hoist under `## Unpinned sites`, which `tests/guard_pins.py` kills. The other 50 are killed by `tests/block_duty.py`; the baseline ran green first (a red baseline prints `BASELINE FAILS` and runs no mutant).

A LINE_REVERT of `duty_ledger.py:115` (`dhw_last` taking `dhw_mode is True`) survived on 735d90f94c: `None` is already falsy in `_advance`, so the edit was dropped in f5acd3a252 and the line is the base's.

## Null control

The sensor absent (`heat_pump_duty_entity` unconfigured) is every row 1-11 below, each a `block_duty` check green at `ddaa547f28` and at the head with the same expectation: the duty read adds nothing where no sensor is set. So is the sensor unread (row 15: stale past its 30 min `INPUT_MAX_AGE_MINUTES`, `unavailable`, or a word `pump_mode.served_duty` does not map): each select closes as with no sensor. The reviewer's probe's `duty_entity=None` rows print at the head exactly what they printed at `ddaa547f28` (`## Figures`). The design's two null controls stand: (1) no climate evidence and a select that reads back (rows 1, 2, 7, 10-readback), every verdict, `actual` and `dhw_min` as at base; (2) an `assumed_state` select with no climate evidence on space, idle and baseline steps (rows 4s, 4i, 4b). Goldens: no golden carries ledger rows; `GOLDEN_MODE=drift` against the merge base prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against 34f1196f9e2e5507311b30154e405ac13c212272` and `no committed fixture is stale`, and no claim file is touched.

### D12 combination matrix

Axes reached: the actual-duty sensor (`heat_pump_duty_entity`: `hot_water`, `heating`, `no_request`, `defrost`, stale, `unavailable`, an unmapped word, unconfigured), the mode slot (readback select, `assumed_state` select, none), the DHW set-point entity (number, water_heater, climate with or without `hvac_action`, absent), the optional tank sensor (both ends, one end, none at the open), the step's planned duty (dhw, both, space, idle, baseline), the meter (measured, unmeasured, idle). Buffer, secondary heat, mixing valve, emitters, zones and cooling are not reached: the change reads no entity of theirs and changes no write (design.md section 5). Each row is a `block_duty` `_dhw_evidence` check, driven through `pump_arbiter._observe` with a `FakeHass` over one step:

| # | mode slot | DHW set-point | tank | base | head | check |
|---|---|---|---|---|---|---|
| 1 | readback | number, or none | both, flat / rose | no-rise / delivered | unchanged | `row 1 null control` |
| 2 | readback | number | one end | DHW delivered, Heating space-instead, `dhw_min` 15 | unchanged | `row 2 null control` |
| 3 | assumed | number | both, flat / rose | no-rise / delivered | no-rise (actual None) / delivered | `row 3` |
| 4 | assumed | number | one end; dhw and both | delivered | unknown, `dhw_min` 0 | `row 4`, `row 4 a missing tank` |
| 4s | assumed | number | one, flat, rose; space ran | delivered / dhw-instead | unchanged, `dhw_min` 0 | `row 4s`, `rows 4s/4i` |
| 4i | assumed | number | one, flat, rose; idle ran | space-instead / dhw-instead | unchanged, `dhw_min` 0 | `row 4i` (kills the echo's fold) |
| 4b | assumed | number | baseline / idle pump / unmeasured | baseline / idle-instead / unknown | unchanged | `row 4b` |
| 5 | readback and assumed | climate `off`, no action | one end | delivered | space-instead | `row 5` |
| 6 | either | climate with action | one end; both ends flat | the select decides | the action decides; flat still no-rise | `row 6`, `row 6 a flat tank` |
| 7 | none | number | one end / rose | space-instead / delivered | unchanged | `row 7 null control` |
| 8 | either | climate unavailable, or `heat` with no action | one end | as 2 / 4 | falls to the select rule | `row 8` |
| 9 | assumed | any | — | the hold never repairs the mode | unchanged (hold not touched) | design section 3; no code |
| 10 | Heating + DHW, readback / assumed | number | one end; both step | delivered | delivered / unknown | `row 10 readback`, `row 10 assumed` |
| 11 | readback | climate `heating` | one end; space step | delivered | dhw-instead | `row 11`, with its null control |
| r | — | number, water_heater with the same attributes | — | — | reader None | `null control: only a climate answers` |
| 12 | readback, assumed, none | number, climate `off` or `idle`, none | one end | the select or climate decides | duty `hot_water`: delivered, `dhw_min` 15 | `row 12 duty hot_water` |
| 13 | readback, assumed | number, climate `off` or `heating`, none | one end; both ends flat / rose | DHW readback delivered (#4243) | duty `heating`: space-instead, `dhw_min` 0; a rise still delivered | `row 13 duty heating`, `row 13 a flat tank` |
| 14 | readback, assumed | number, climate `off` | one end | the select or climate decides | duty `no_request` / `defrost` on a run: space-instead | `row 14` |
| 15 | readback, assumed | number, climate `off` | one end | as 2 / 4 / 5 | duty stale (120 min), `unavailable`, unmapped: unchanged, as 2 / 4 / 5; read at 29 min, not at 31 | `row 15`, `row 15 null control` |
| 12s | assumed / Heating | number | one end; space, idle step | as 4s / 4i | duty decides: `heating` delivers a space step, `hot_water` makes it dhw-instead | `rows 12-13 on space and idle steps` |
| p | — | — | — | — | the duty over the climate over the select, 48 combinations | `precedence: the actual-duty role's reading` |

The duty rows' cells, by `python3 -I tools/audit/enumerate.py d12-cells --pairs --repo .` (each line printed as `not run`, the enumerator's status for a pair no ledger has recorded):
- `pair CONF_HEAT_PUMP_DUTY_ENTITY=present & CONF_HEAT_PUMP_MODE_ENTITY=present`: rows 12, 13, 14, 15, 12s.
- `pair CONF_HEAT_PUMP_DUTY_ENTITY=present & CONF_HEAT_PUMP_MODE_ENTITY=absent`: row 12 (`select=None`).
- `pair CONF_DHW_SETPOINT_ENTITY=present & CONF_HEAT_PUMP_DUTY_ENTITY=present`: rows 12-15 (number, climate `off`, `idle`, `heating`).
- `pair CONF_DHW_SETPOINT_ENTITY=absent & CONF_HEAT_PUMP_DUTY_ENTITY=present`: rows 12, 13 (`dhw="none"`).
- `pair CONF_HEAT_PUMP_DUTY_ENTITY=absent & CONF_HEAT_PUMP_MODE_ENTITY=present`, `... & CONF_HEAT_PUMP_MODE_ENTITY=absent`, `pair CONF_DHW_SETPOINT_ENTITY=present|absent & CONF_HEAT_PUMP_DUTY_ENTITY=absent`: rows 1-11, the null control.

The design's sibling rule (design.md 49fe4a3176 section 5) was run at 86376ab448, before #4223 merged, so it could not return the duty role. The class the block names is *a reader that decides which duty the pump served*. Its seams at the head, by `grep -n 'observed_duty\|read_duty\|served_duty' custom_components/heatpump_optimizer/*.py` (call sites, definitions and docstrings dropped), each with its disposition:
- `pump_arbiter.py:1839` (`_observe`, the ledger's evidence): reads the duty role, closed in this diff.
- `pump_arbiter.py:1995` (`_served`, the minimum legs): reads it already (#4223).
- `pump_signals.py:591` (`read`, `PumpSignals`' duty and the charge flag), and `coordinator.py:6182` through it: read it already (#4223).
- `heat_energy.py:472` (`HeatEnergy.observe_mode`'s dwell, `observed_duty(mode_key, live)`) and `flow_meter.py:307` (the flow meter's duty, the same `observed_duty`): decide from the mode select, not the duty role, and do not exclude an owned (written) mode. This is the reviewer's out-of-scope finding plus one more site the grep returns. It is a distinct finding, carried under `## Forward-carry`; not built here (the brief, step 5).


## Figures

- Reviewer's probe (the evidence file duty_entity_probe.py on probe/rev-4258-caa91ca6, sha1 f7ceecfdd9761a06c59cdec7083b5cf324bf2e01), landed unchanged in logic as `dev/audit/harnesses/dhw_duty_entity.py`: `PYTHONPATH=tests:tests/hastub:custom_components python3 dev/audit/harnesses/dhw_duty_entity.py` at the head prints the same lines as the reviewer's file run at the head (`diff` empty); at `ddaa547f28` (the reviewer's recorded output on that ref) / at the head:
  - readback `DHW (Hot Water)`, duty `heating`: `actual=dhw verdict=delivered dhw_min=15` / `actual=space verdict=space-instead dhw_min=0`.
  - `assumed_state` DHW, duty `hot_water`: `actual=None verdict=unknown dhw_min=0` / `actual=dhw verdict=delivered dhw_min=15`.
  - `Heating` select, duty `hot_water`: `space-instead` / `delivered`; duty `heating`, any select: `space-instead` at the head.
  - Null control, duty `None` under each of the three selects: `delivered`, `unknown`, `space-instead` at both ends, the same three lines.
  - The reader control prints `read_duty=dhw` for `hot_water` and `read_duty=space` for `heating` at both.
- Failing test first: `PYTHONPATH=tests/hastub python3 tests/block_duty.py` on `ddaa547f28`'s tree with the head's test: `8 of 282 BLOCK DUTY CHECKS FAILED`; at the head `ALL 282 BLOCK DUTY CHECKS PASSED`. Null control: the 274 checks of `ddaa547f28`, and row 15, pass on both trees.
- Finder's harness, `repro_echoed_mode.py` of intake 4243 exported from b386d08b3dd78714b2999e5f19b1996f0b07c62b, sha1 29df849ae92dfc56f793b9dcaf7980a81faa606b: at base 15612092bf `VERDICT mode_alone_decides=yes control_flat=no-rise`, exit 0; at `ddaa547f28` and at the head it raises a `TypeError` on the changed `observe` signature, so it stays ported (fixer.md step 3).
- Ported harness `dev/audit/harnesses/dhw_echoed_mode.py` at the head (sha1 5fb083e98d1e84bc0aa44f76bf4c8d0840923277), run from a copy over each tree's `custom_components` and `tests`, `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/dhw_echoed_mode.py <arm>`, one-end verdict and VERDICT, base 15612092bf / `ddaa547f28` / head:
  - default (readback select, no climate, no duty; the null control): delivered `yes` rc 0 at all three.
  - `--assumed`: delivered `yes` / unknown `no` / unknown `no`.
  - `--climate off`: delivered `yes` / space-instead `no` / space-instead `no`.
  - `--mode-heating`: space-instead `no` at all three.
  - `--climate heating --mode-heating`: space-instead `no` / delivered `yes` / delivered `yes`.
  - `--duty heating` (the block's case): delivered `yes` / delivered `yes` / space-instead `no`, rc 1.
  - `--duty hot_water --assumed`: delivered `yes` / unknown `no` / delivered `yes`.
- Scoped gate: `D=$(mktemp -d); python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` prints `MODE: SCOPED -- 37 script(s) run, 4 scoped out`. `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) PYTHONPATH=tests/hastub ./tests/run.sh` at 59183d27e6 (the production tree of the head; the later two commits change the harness and `tests/block_duty.py`, each re-run alone at the head): `39 TEST SCRIPT(S) PASSED; 3 SCOPED OUT AND NOT RUN`, exit 0, among them `tests/block_duty.py`, `tests/harness_headers.py` (after the harness commit), `tests/stress.py` (613 s, alone on the box), `tests/entities.py`, `tests/golden.py` (`NO UNCLAIMED DRIFT: 56 scenario(s)`), `tests/doc_claims.py` (`ALL 473 checks PASSED`; its comment ratchet includes the 40-word sentence check on `tests/features_plan.py`, which this diff does not touch, so nothing was shortened) and `tests/structure.py`. The pin commit adds ledger files only; `tests/block_duty.py` re-run at the head prints `ALL 282 BLOCK DUTY CHECKS PASSED`.
- Structure: `python3 tests/structure.py` with the duty read printed `FAIL module_excess_loc 21578 > 21577 (+1)` (one line in `pump_arbiter.py`). Payment: the module docstring's ledger paragraph named the mode select alone as the evidence (stale since this PR's first part, wrong after the duty read); rewritten to name `duty_ledger.dhw_evidence`, one line shorter. After it: `ok module_excess_loc 21577 <= 21577`, `STRUCTURE RATCHET PASSED`, no budget file touched. Alternatives: a raise (refused: a payment improving the code exists, and the brief forbids one); folding `_observe`'s lines (refused: it moves the metric without improving the code, fixer.md step 17); moving the duty read into `duty_ledger` (refused: the ledger is pure and takes no reader).
- Architecture score: `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD) HEAD` prints `Architecture score: dS +0.0000 NULL`, and `--diff ddaa547f28 HEAD` the same.
- Kernels: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/block_duty.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- Mutants: `mutant_run.py --list --diff $(git merge-base origin/main HEAD)...HEAD --path custom_components/` draws 51; the probe's tally is in `## Mutation proof`.

## Unpinned sites

- `custom_components/heatpump_optimizer/pump_arbiter.py:1519 STMT_DEL` (`raw = getattr(inp.hass.states.get(entity) ...)`, hoisted in `_observed`): a value check. The existing `tests/guard_pins.py` `_observed` pins kill it (`mutant_run.py --probe ... --cmd '... tests/guard_pins.py'` printed `VACUOUS ... rule A: killed by tests/guard_pins.py, none of which the diff added or changed` at 962e148eb7, the line unchanged since). The line moves base behaviour without changing it, so the pre-existing pin is the right killer.
- The 14 sites `python3 tests/mutation_table.py --pin-killed --base origin/main` drove at the head (`duty_ledger.py:80 GUARD_OFF`, `:82 GUARD_OFF`, `:84 RETURN_DEL`, `:184`/`:186`/`:188`/`:190`/`:192 GUARD_OFF`, `:194 RETURN_DEL`; `inputs.py:578 BOOLOP`, `:580`/`:583 GUARD_OFF`, `:585`/`:591 RETURN_DEL`): each `killed by tests/block_duty.py`, pinned under `tests/mutation_ledger/killed_by/` in c85c87a943 (`PIN KILLED: 14 pinned, 0 left unpinned`).

## Architecture score

n/a: `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD) HEAD` prints `Architecture score: dS +0.0000 NULL`; no gate metric rises.

## Red checks

- `tests / mutation`: red at earlier heads of this pull request on its added `custom_components/` sites, not yet in the ledger. The 14 sites the head adds unpinned are pinned in-tree in c85c87a943 (`mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: 14 pinned, 0 left unpinned`), each killed by `tests/block_duty.py`; `prepr.sh`'s `ci_predict.py` at the head predicts no red. The cheaper detector exists and ran: `ci_predict.py`, about 35 s per prepr run, named the sites before the handoff; no further detector is owed.

## Forward-carry

- `dev/programme/rosters/wave-r11-groups.json` (this group's own entry), item 8524d686 (carry 0, moved from R11-OUTSIDE-DHW-EVIDENCE on the orchestrator's ruling of 2026-12-12): the code, the echo caveat's update and the D12 matrix are built in this pull request. Carry: dismissed: built here
- `dev/programme/rosters/wave-r11-groups.json` (this group's own entry), verdict fixer note 1 (`dhw_min` on rows 4, 4s, 4i): pinned in `rows 4s/4i` and `row 4`, the change stated above. Carry: dismissed: built here
- `dev/programme/rosters/wave-r11-groups.json` (this group's own entry), verdict fixer note 2 (the echo's fold killable only by an `assumed_state` case): its killer is `row 4i` (the DHW-echo idle arm); its mutant is in `## Mutation proof`. Carry: dismissed: built here
- `heat_energy.HeatEnergy.observe_mode` (`heat_energy.py:472`) and the flow meter's duty (`flow_meter.py:307`) split metered heat and pick the flow meter's run from `heat_energy.observed_duty(signals.mode.key, signals.mode_live)`: the mode select's dwell, which on a select that shows its own write follows the optimizer's write (`PumpSignals.mode_live` does not exclude an owned mode), and which never reads the actual-duty role. The #4243 class at a sibling seam, found by the fix review of ddaa547f28 (probe/rev-4258-caa91ca6, read from code) and the seam grep above (`grep -n 'observed_duty\|read_duty\|served_duty' custom_components/heatpump_optimizer/*.py`). Not measured here: the stage owning `heat_energy.py` measures it first, at its own merge base, with the null control of a select that reads back and no duty sensor (the split unchanged), and reads the duty role (`pump_signals.read_duty`) first where it is configured, as `duty_ledger.dhw_evidence` does. Routing, pending an orchestrator ruling: `R11-SEAM-learners`, which lists `heat_energy.py`, reads `resume.stage done` on origin/handoff/audit-r11-roster ac543e0a49, and `carry_audit.py check --pr-group R11-OUTSIDE-DHW-EVIDENCE-P2` names no live group after this one (`valid targets: none live after R11-OUTSIDE-DHW-EVIDENCE-P2`), so the rule leaves it with the producing group, while this seat's brief (step 5) forbids building it here; the orchestrator rules between a new group (`roster_edit.py append-group`) and this group's next part. Carry: R11-OUTSIDE-DHW-EVIDENCE-P2

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

