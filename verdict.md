Fix review: merge c5716e3d57cf909b1d45b853337b40caa8a74b04
pending-ci: gate

First review of #4855, full scope: no earlier verdict exists (no PR comment or review, no `verdict/4855`, no `probe/*4855*`). Reviewed against the batch tree `da7d20be5edd0dacec41f8c16ef4565ab7d79b22` (`batch/r12-w1b`), the base the body names. The batch below it is not reviewed here. No finding blocks on code, tests or harness.

**Order: this head cannot pass the gate before #4873 merges** (note 1). #4873 was open and a draft when I read it.

## The head

- The tree of `c5716e3d57` is exactly the tree of `bf4b85fae3`, and `bf4b85fae3` adds only 21 ledger files over `462cbdfe81`, the commit the body's figures name.
- `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched against the batch tree and against main. No golden or claim file moves.
- It merges into origin/main `d92805c868` with no conflict; the closure and budget files go through their merge drivers.

## Finders' harnesses, base then head

Unmodified, from `r12pre/find/D1-k2` `fb9314f0bc` and `r12pre/find/D17-k2` `2234503186`. Every row agrees with the body.

| harness | defect arm | null arm |
|---|---|---|
| `solar_holdover.py` | held 25 -> 0, sunlit in the dark 25 -> 0 | 0 -> 0 |
| `weather_fabricated_default.py` | horizon mean 4.17 -> -15.00 C | -14.04 at both |
| `a_solar_sensor_horizon.py` | night steps 28 -> 0 | 0 -> 0 |
| `export_price_age.py` | future 1 -> 0, stale 1 -> 0 | fresh 1 -> 1 |
| `freq_stale.py` | dead and future stamp: folds and latch 1 -> 0 | live folds 1 -> 1, latch 0 -> 0 |
| `meter_age_bypass.py` | stale seams 2 -> 0 | fresh 2 -> 1, frozen clock |
| `room_source_power_onchange.py` | surface 13 -> 3, past 360 min | 0 -> 0 |
| `return_watch_scope.py` | unwatched 8 -> 0, unflagged 8 -> 0 | see `ev/harnesses.txt` |
| `flag_held_on.py` | 12 of 18 and 8 of 12 at both ends, Option B | 0 -> 0 |
| `fee_unavailable.py` | published 0.0000 -> raises on `round(None)` | live 0.4000 at the base |

Two of them needed a companion, both edited by me and not the finder's:

- `ev/meter_age_bypass_reader.py` passes the reader the coordinator passes. Stale delivers 0 seams, fresh delivers 2 at 3.0 kW, so the fresh arm above falls only to the harness's frozen clock.
- `ev/fee_unavailable_none_safe.py` accepts a missing fee. At the head the live arm books 0.8000 and publishes 0.4000; the lost arm publishes no fee and books no line.

## Mutants

Mine, not the pinned driver: 30 single edits and one comment-only control, each run on `features_inputs.py` then `features_cycle.py` (`ev/mut.py`, `ev/mutants.txt`).

- 26 are killed by a check of this group, among them the line the body's `PROOF` names, the call order of #4494, and the reader handed to the scheduled and the what-if solve. The control is green.
- 2 more are killed by the class count: without its on-change row, either the compressor frequency or the grid fee takes `n_staleness.py` to 15 against its record of 14.
- 2 change only which reader does the read, not whether it is gated: note 3.

## What I attacked

- **#4494's move.** Nothing the external-heat pass calls reads `_input_health`, `_learner_freezes` or `_input_returns`, so running it before they are set changes no input to it. Learners now see this cycle's external heat instead of the last one's.
- **`None` where a float was.** Every reader I found of `solar_radiation`, `solar_heat_gain`, `current_grid_fee` and `pending["grid_fee"]` accepts it: sensors, climate, ledger, scenario savings. The card reads none of the published keys.
- **Open-Meteo with no weather forecast.** Its overlay is applied after `_weather_series`, so the step-0-only rule does not blank it.
- **Units and edges** (`ev/edges.txt`): inlet in °F and K, fees in öre and per MWh, zero and negative fees, `inf`, a list stored in the meter slot. Only the intended cases move, plus note 5.
- **`N-staleness` 18 -> 14 is earned.** The head's enumerator on the base's tables still reads 18.

## Runs on this head

- `tests/features.py`: ALL 6487 passed. `tests/entities.py`: ALL 3278 passed. `tests/features_inputs.py`, `tests/features_cycle.py`, `tests/guard_pins.py`, `tests/finite_boundary.py`, `tests/config_flow_steps.py` and `tests/structure.py`: exit 0.
- `tests/class_ratchet.py`: exit 1, one class, note 1.
- `GOLDEN_MODE=drift tests/env_drift.py --all da7d20be5e`: no unclaimed drift over 57 scenarios, no stale fixture.
- `score.py --diff da7d20be5e`: dS +0.0000 NULL. The four budget rows only move down.

## Notes, none blocking

1. Note: class-ratchet: `tests/class_ratchet.py` is red at this head, `N-stale-step-actuation` 31 against 30. I confirm the body's account: the one added row is `_freq_view`, which writes to nothing, and with the enumerator at #4873's current head `906abf5d39` the base and this head both read 26, that pull request's own record. It is answered, but the gate stays red until #4873 is in. Carry: #4873
2. Note: fault-hold-clock: an alarm whose state is stamped ahead of the host clock no longer starts the fault hold. With a stamp 60 min ahead the base holds after 30 min and the head does not (`ev/fault_future.py`, output in `ev/companions.txt`); an alarm that clears with such a stamp keeps a running hold a little longer. It needs the host clock to step back while the alarm is already on and its source does not re-report. Both ends resolve when the clock passes the stamp, with nobody at the pump, and a hold already running stays. The approved design rules this for every unbounded read, so I do not block, but the body does not say the fault hold is affected and no check drives it. Carry: dismissed: ruled by the approved design, bounded by the clock step
3. Note: test-gap: no check in the two group files pins that the inlet read honours the install's watchdog switch and age scale (dropping `reader=reader` in `_live_sensor_fields`), or that the running signal's frequency read does (`reader=r` in `running_signal.source`). Both reads stay gated by the default limits without it. With either edit `features.py` also ended with one failed check, but both ended the same way and I did not capture the check's name, so it may come from my mutant tree; I count both as survivors. Carry: R12-SEAM-inputs-freshness-F
4. Note: claim-scope: the body and title say every live value the cycle reads passes the gates. The presence entity (`_entity_state`), the price series and the weather entity's own attributes do not; the first is a word with no limit, and the price rows carry their own times. None is a seam of the twelve issues, and the class rules the body names cover the sets those issues state, so I read this as wording and not as an open class. The sentence should name what it covers. Carry: dismissed: body wording wider than the issues
5. Note: unit-edge: a grid fee entity whose unit is a bare `MWh`, not a price unit, now reads 0.4 as 400, where the base kept 0.4. That is a misconfigured entity, not a supported one. Carry: dismissed: not a price unit
6. Note: carry-missing: the five unbuilt round-12 findings are carried to this group itself. The plan names the split part that takes them, `R12-SEAM-inputs-freshness-F`, so the exception holds; the body should name that part. Carry: R12-SEAM-inputs-freshness-F
7. Note: root-cause: the body answers each red it lists. The 23 unpinned sites it leaves are the batch tree's, not this diff's; I did not re-run that list. Carry: dismissed: answered in the body

## Not done here

`tests/stress.py`, `tests/harness_headers.py`, the gate and the mutation table were not run: they are CI's. `nstale_dhw_inlet.py` (#4563) is on no finder ref I could find; I drove the inlet with `ev/attack.py` instead: quiet for 3 days None -> 8.0, polled and silent for 25 h refused at both ends, future refused at both ends.
