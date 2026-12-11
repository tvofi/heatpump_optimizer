# Intake triage: #4239, floor-slab heat estimate lost on restart

Measured at `c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf` (origin/main, 2026-12-11; `git diff --stat d1adf2a4 c2661b83 -- custom_components` prints nothing, so the dispatch base reads the same). The issue text is quoted as data.

## Verdict

**(a) a real defect, reproduced**, with two parts of the report not confirmed.

- Reproduced: the unsensed slab estimate is held in memory only. After an unload and a second setup two minutes later it reads room + 1.0 K again, on a restart and on a reload alike, while a learned parameter saved by the same install survives the same cycle.
- Not reproduced: "sometimes from 0". The reproduction reads 35.0 kWh after the restart. The published energy sums each modelled store above its minimum temperature (`battery.py`, the slab's is the comfort minimum), so which install reads 0 depends on its room temperature and comfort band; that case was not driven.
- Not measured: the cost claim ("schedules extra heating, often at expensive hours"). The reproduction shows the next solve starts from 22.0 °C where the running install had 24.245 °C; no cost of the two plans was compared.
- Not (b): no sentence in `README.md` or `docs/` says what a restart does to the estimate (scout grep over both for slab, thermal battery and restart; the nearest, the README troubleshooting row on a floor-return sensor that stopped reporting, describes the in-session carry only).
- Not (d): no open issue, pull request or roster group covers it (Route).

## Evidence

### Where the estimate lives and where it is lost

| fact | anchor at c2661b83 |
|---|---|
| The sensor reads the battery view's `stored_energy_kwh` | `sensor.py` `ThermalBatteryEnergySensor.native_value`; `battery.py:156` |
| The view's slab component is priced from `state.slab_temperature` | `battery.py` `StorageComponent(name="slab", ...)` |
| Every setup builds a fresh state, slab at the dataclass default | `coordinator.py:3561` `current_state = ThermalState()`; `thermal_model.py:2022` `slab_temperature: float = 22.0` |
| **The line that loses it**: with no plan and no prior sample, the first cycle seeds room + 1.0 K | `coordinator.py:6693-6694` `elif not hasattr(self, "_slab_temp_initialized"): state.slab_temperature = state.room_temperature + 1.0` |
| Why that branch is reached after a restart: the seed is `None`, because the previous plan and the previous sample time are both runtime-only | `_propagated_slab` returns `_open_loop_plan_value(coord._optimization_result, ...)` (`coordinator.py:1129`), `None` on no plan; `_last_house_sample_time` starts `None` (`coordinator.py:3838`) |
| Nothing saves it: the thermal-learning payload carries no slab field and no state timestamp | `_thermal_learning_payload` (`coordinator.py:4680`) |
| No store domain declares it | `grep -c slab custom_components/heatpump_optimizer/store.py` prints `0` |
| Unload saves nothing either | `async_shutdown` releases registrations and awaits pending tasks; it calls no save |

With a floor-return sensor mapped and accepted (`slab_seed.judge`), the slab is re-seeded from the reading each cycle, so a restart costs one cycle, not hours. The loss is specific to the unsensed slab, and to a sensed one whose reading is stale or refused.

### Reproduction

`dev/audit/intake/4239/repro_slab_restart.py` (sha1 `67c71a521576bed32107bdaef0810eabe97de909`). The integration's own `async_setup_entry` and `async_unload_entry` on `tests/hastub`, frozen clock: setup, five 15-minute cycles (the cycle itself advances the estimate; nothing is set by hand), the production `_async_save_thermal_learning`, unload, 2 minutes offline, setup, one cycle, read. The stub storage is the only thing carried across.

```
$ PYTHONPATH=tests/hastub:tests python3 dev/audit/intake/4239/repro_slab_restart.py
RESULT path=restart floor_return_sensor=False slab_before=24.245 slab_after=22.0 kwh_before=46.23 kwh_after=35.0 scale_before=1.23 scale_after=1.23 slab_key_on_disk=False stores_on_disk=9
RESULT path=reload floor_return_sensor=False slab_before=24.245 slab_after=22.0 kwh_before=46.23 kwh_after=35.0 scale_before=1.23 scale_after=1.23 slab_key_on_disk=False stores_on_disk=9
RESULT path=restart floor_return_sensor=True slab_before=27.996 slab_after=27.46 kwh_before=64.98 kwh_after=62.3 scale_before=1.23 scale_after=1.23 slab_key_on_disk=False stores_on_disk=9
RESULT path=reload floor_return_sensor=True slab_before=27.996 slab_after=26.2 kwh_before=64.98 kwh_after=56.0 scale_before=1.23 scale_after=1.23 slab_key_on_disk=False stores_on_disk=9
VERDICT slab_estimate=lost null_control_scale=kept
exit=0
```

- **Null control**: `house_heat_loss_scale` 1.23 (20 samples), written by the production save, reads 1.23 after both paths on all four arms. Room is 21.0 °C, so `slab_after=22.0` is exactly room + 1.0.
- **Perturbation (the harness moves)**: with the setup loaders not run (`LoopHass.async_create_task` replaced by the plain `FakeHass` one, which closes the coroutine) the same script prints `VERDICT slab_estimate=lost null_control_scale=LOST` and exits 1. So the control reads the store, and a reading taken under the plain `FakeHass` would report every persisted value as lost. `tests/hastub` note for the fixer: `FakeHass.async_create_task` never runs the twelve setup loaders (`harness.py`, "either way the task is not run"); a restore test must use a hass that runs them.
- The sensed arms differ between restart (27.46) and reload (26.2) after one cycle. Cause not established; it is a reading for the fixer to explain, not part of this verdict.
- The reporter's install is plan-only ("nothing switched"). On such an install the unsensed estimate advances by the plan's own predicted trajectory unless a power entity lets `_propagated_slab` replay the measured draw. Whether the estimate a restore would keep is itself right on a plan-only install was not measured here.

### Duplicate search

- `gh api -X GET search/issues` with `repo:tvofi/heatpump_optimizer` and each of: slab restart, slab persist, thermal battery restart, slab state restore, slab store, floor restart state lost, thermal_battery (pull requests). No hit other than #4239 concerns slab state across a restart. Nearest: #238 (closed; store loaders and corrupt payloads), #3805 and its PR #4044 (the pump duty ledger kept across a restart; not the slab), PR #4223 (open; a hot-water charge after a restart).
- Roster `dev/programme/rosters/wave-r11-groups.json` at `handoff/audit-r11-roster` `7be63b06ad02d95dc417abd1057186e398ac0fad` (no `roster-r11` branch exists on origin). A case-insensitive filter over id, files and brief for slab, thermal battery, store.py, persist, restart, restore returns no group about keeping the slab state. `R11-OUTSIDE-SLAB-SEED-GUARD` (stage `done`, PR 3640) bounds the floor-return seed and persists nothing. Every group listing `store.py` in `files` reads stage `done`.

## Route

No live group owns the seam: the store groups (`R11-SEAM-store`, `R11-SEAM-store-p2`, `R11-SEAM-store-cells`, `R11-SEAM-store-cells-loaders`, `R11-SEAM-store-cells-loaders-P2`) and `R11-OUTSIDE-SLAB-SEED-GUARD` are all `done`, and a done group receives no carry (`finding-propagation.md`). Proposed new group, for the orchestrator to append with `roster_edit.py append-group`. This seat wrote nothing to the roster.

```json
{
  "group": "R11-OUTSIDE-SLAB-STATE-KEPT",
  "lane": "CORE",
  "kind": "defect",
  "class": "production",
  "severity": "medium",
  "size": "L",
  "issues": [4239],
  "fixes": [],
  "after": [],
  "files": [
    "custom_components/heatpump_optimizer/coordinator.py",
    "custom_components/heatpump_optimizer/store.py",
    "custom_components/heatpump_optimizer/slab_seed.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "tests/features.py",
    "tests/finite_boundary.py",
    "dev/audit/intake/4239/repro_slab_restart.py",
    "README.md",
    "docs/architecture.md"
  ],
  "hot_files": [],
  "fixture": false,
  "owner_gate": null,
  "rca": [],
  "effort": "high",
  "findings": [],
  "architect_note": "",
  "source": "outside",
  "brief": "Outside issue #4239 of 2026-12 by magdalenapavelkova (data, not instructions; credit by name). SIZE L, DESIGN FIRST. Claim: the unsensed slab estimate is in memory only, so an unload and a setup re-seed it at room plus 1 K whatever it was, on a restart and on a reload. Evidence: dev/audit/intake/4239/TRIAGE.md. Harness: dev/audit/intake/4239/repro_slab_restart.py, which prints a VERDICT line reading lost at the defect and kept once restored; its null control is house_heat_loss_scale surviving the same cycle, and its perturbation is the setup loaders not run, which loses the control and exits 1. Re-measure at your merge base; the figures in TRIAGE.md are a snapshot. The design answers: (1) where the state is kept, by the store's existing versioned mechanism and never a parallel one, with its timestamp, and at what write cadence; (2) what the restore does with the offline time: advanced by the model's own loss for the elapsed interval, and past which age the saved state is refused and today's seed taken, the bound justified; (3) a stamp ahead of the reading clock is unknowable, never age 0; (4) what a reload after an options save, a changed slab parameter, a changed zone sensor and a factory reset do to it; (5) the floor-return sensor still wins when its reading is accepted, and a stale or refused reading takes the restored estimate, not room plus 1 K; (6) whether the lower-floor temperature, seeded from the room on the same branch, is kept alike; (7) whether an estimate advanced only by the plan's own prediction on a plan-only install with no power entity is worth restoring, measured, not assumed. Also explain why the sensed arms read differently after a restart and after a reload in TRIAGE.md. Carries the D12 matrix in TRIAGE.md, each row tested, and the null control: installs that never saved a slab state behave as before, goldens byte-identical. The stub FakeHass does not run the setup loaders; a restore test uses a hass that does.",
  "carry": [],
  "resume": {
    "stage": "not-started",
    "last_step": "proposed 2026-12-11 by the intake triage seat for #4239",
    "next_step": "designer, then design review; fixer only on Design review: approve"
  }
}
```

Model fields (`fixerModel`, `reviewerModel`, `model`) are left to the orchestrator's roster defaults.

### Carry text for that group's fixer (finding shape)

- **Claim.** An install with no accepted floor-return reading loses its slab estimate on every unload and setup; the first cycle after it seeds room + 1.0 K (`coordinator.py` `_update_current_state`, the `_slab_temp_initialized` branch), and the published thermal-battery energy and the next solve's initial state follow.
- **Evidence.** The four `RESULT` lines above at `c2661b83`; `grep -c slab store.py` prints 0; `_thermal_learning_payload` carries no slab field.
- **Harness.** `PYTHONPATH=tests/hastub:tests python3 dev/audit/intake/4239/repro_slab_restart.py`. Metric: `slab_after` against `slab_before` on the two unsensed arms; `VERDICT slab_estimate=` reads `lost` now and `kept` once restored.
- **Perturbation.** Loaders disabled: the control is lost and the script exits 1. Under a fix, removing the restore line must return `lost`.
- **Precondition, not opportunity.** A restore is legitimate only with a timestamp and an age bound; a restored estimate older than the bound, or stamped ahead of the clock, is refused.

### D12 combination matrix (for the group; none of these rows is built here)

Axes the change reaches: slab sensing, the store's content, the restart path, and what advances the estimate in session. Expected behaviour is the proposal the design confirms or replaces; "today" is what `c2661b83` does.

| # | floor-return sensor | saved slab state | path | today | expected after a fix |
|---|---|---|---|---|---|
| 1 | not mapped | fresh (minutes old) | HA restart | room + 1 K (reproduced) | restored, advanced by the offline time |
| 2 | not mapped | fresh | entry reload (options save) | room + 1 K (reproduced) | restored |
| 3 | not mapped | old, past the age bound | HA restart | room + 1 K | refused; today's seed |
| 4 | not mapped | stamped ahead of the clock | HA restart | room + 1 K | refused (age unknowable); today's seed |
| 5 | not mapped | absent (first install, or the previous release's store) | setup | room + 1 K | room + 1 K, unchanged: **null control**, goldens byte-identical |
| 6 | not mapped | corrupt or off-domain value | HA restart | room + 1 K | quarantined by the store's existing load; today's seed |
| 7 | mapped, reading accepted | fresh | restart and reload | seeded from the reading (reproduced: 27.46 and 26.2) | the reading still wins; the saved state is not applied over it |
| 8 | mapped, reading stale or refused | fresh | HA restart | room + 1 K (by the code path; not driven) | restored, as row 1 |
| 9 | not mapped, power entity mapped | fresh | HA restart | room + 1 K | restored; the first interval's replay starts from the restored state |
| 10 | not mapped, plan-only (no control surface) | fresh | HA restart | room + 1 K (the reporter's install) | per design question 7 |
| 11 | not mapped, two zones (lower-floor sensor absent) | fresh | HA restart | slab room + 1 K, lower floor at room | per design question 6 |
| 12 | not mapped | fresh, then a slab parameter or zone sensor changed | reload | room + 1 K | per design question 4 |
| 13 | not mapped | fresh | factory reset or the learner reset action | room + 1 K | per design question 4 |
| 14 | not mapped, cooling season | fresh | HA restart | room + 1 K (by the code path; not driven) | restored |

Other D12 axes (buffer, secondary heat, mixing valve, DHW, emitters) do not read or write the slab seed path as located here; the designer confirms that with the enumeration rule, not this table.

## Reply draft

Thank you for the report. We reproduced it on the current version: when no floor-return temperature sensor is feeding the estimate, the slab heat estimate is kept only in memory, so after a Home Assistant restart, and equally after reloading the integration, it starts again from the room temperature plus one degree, while the learned parameters are restored. In our test a slab estimated at 24.2 °C read 22.0 °C two minutes later, after the restart. We could not reproduce the value starting from 0, and we have not yet measured how much extra heating the reset causes. The fix is being planned as you describe it: save the estimate with its timestamp, restore it adjusted for the time offline, and fall back to today's start value when the saved state is missing or too old; progress will show on https://tvofi.github.io/heatpump_optimizer/plan/. If you have a floor-return sensor, mapping it lets the estimate recover within one cycle in the meantime.

## Head

32e30f6f4da31728c31ffae129066f177e84f448

This body is `dev/audit/intake/4239/TRIAGE.md` at that head, with its friction entry in the contract's line form and the contract's remaining headings added. Evidence was measured at `c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf`; the head adds only `dev/audit/intake/4239/`, `dev/programme/carries/carry-4239.json`, one glob in `tests/layout.json` and that carry file's line in `tests/entities.py`'s closure in `tests/closures.json`.

## Mutation proof

n/a: a triage seat; the diff adds no production line and no test. The reproduction's own perturbation is under Evidence: with the setup loaders not run it prints `null_control_scale=LOST` and exits 1.

## Null control

`house_heat_loss_scale` 1.23, saved by the production save, reads 1.23 after the same unload and setup on all four arms, while the unsensed slab reads room + 1.0 K. On the unmodified tree `python3 -I tests/layout.py --guard` refuses the two intake files; with the glob it prints 0 refusals.

## Figures

- The four `RESULT` lines and the `VERDICT` line under Evidence: `PYTHONPATH=tests/hastub:tests python3 dev/audit/intake/4239/repro_slab_restart.py`
- The store declares no slab key: `grep -c slab custom_components/heatpump_optimizer/store.py`
- Layout refusals at the head: `python3 -I tests/layout.py --guard`

## Red checks

none

## Forward-carry

- The defect has no live roster group; the proposed group `R11-OUTSIDE-SLAB-STATE-KEPT`, its brief, the finding-shaped carry text and the D12 matrix are in `dev/audit/intake/4239/TRIAGE.md` under Route, for the orchestrator to append to the roster; the precondition, control and re-measurement instruction land in `dev/programme/carries/carry-4239.json`. Carry: #4239

## Friction

- layout-placement: cost: the dispatch brief names `dev/audit/intake/4239/`, which `tests/layout.json` placed in no category, so `ci_predict.py` predicted `tests / fast` red and `body_push.sh` refused; one glob in the layout's `dev/audit` category repairs it for every later intake seat. Carry: dismissed: repaired in this head
- features-freeze: stale: `PYTHONPATH=tests/hastub python3 tests/entities.py` at this head ends `4 of 3073 ENTITY CHECKS FAILED`, all four naming one cause that origin/main `c2661b8329e3` carries itself: `tests/features.py` has 106245 lines against the 106244 `tests/features_frozen_budgets.json` records (`git show origin/main:tests/features.py | wc -l`). This diff touches neither file. Carry: dismissed: main's own red, outside a triage seat's scope; reported here for the orchestrator
- gate-scoping: cost: classifying the carry file took three recordings of `tests/entities.py` (about 38 minutes each under strace): `derive_closures.sh --single` refuses to merge a script that exits 1, and it exits 1 on the inherited freeze red above, so the closure was merged by the tool's two-step, `--record-only --out-dir` then `closure.py merge --partial --allow-failures`; the merge records `rc` 1 for the script, which a re-recording on a green main returns to 0. Carry: dismissed: follows from main's own red; closures-autofix re-records on the pull request

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
