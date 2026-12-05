# R11-D12-no-indoor-learners: architect note (design, revision 2)

Base 004f30d3f57ac9e9c82076b3eeba6d30821c2e62 (origin/main, unchanged at this revision). Code read at the predecessor R11-D12-no-indoor-house's handoff head 021356b75afaed05bb2ae58787c49f65172a2ef8 (unmerged, unchanged since revision 1); line numbers below are at that head. Answers the design verdict at design-verdict/r11-d12-no-indoor-learners 0a128b2812 (`revise c1252451e4 class-open`), points 1 and 2 and both fixer notes, in the sections marked R1, R2, F1, F2. The fixer re-reads the predecessor's merged diff before starting (designer.md step 9).

## The behaviour change, for the owner's read

On an install with no indoor thermometer and a room list (single-zone model), three learners, and the accuracy record that guards them, learn from **the mean of the whole room list, and only while every room on the list reads usable at both ends of the interval**. Any room unusable, no list, or a two-zone model: nothing changes from today.

| output | evidence after | published output, before -> after |
|---|---|---|
| house heat loss (and internal gains, which folds its residual) | whole-list mean as observed; the replay starts from the baseline cycle's whole-list mean | scale frozen at its configured value, freeze reason not_configured:indoor_temp_entity forever -> folds; a new reason, rooms partial, on a cycle a room is unusable |
| curve comfort | whole-list mean minus the base floor | no day recorded, bias 0 -> days recorded, bias moves |
| lead-time accuracy | whole-list mean as the measured temperature; a promise is filed only from a solve whose house was a whole-list mean | sigma 0, no band, the solve's confidence margin (`_confidence_margins`) 0 -> sigma learned, band drawn, floor lifted by sigma x (1 - trust) |
| R1: one-step sample (`AccuracySample` actual_temp) and what reads it: `temperature_mae` (the prediction-accuracy sensor, and `trust`), `temperature_bias`, the day-ahead replay's measured room line (`measured_since`) | the same whole-list mean, same gate | all None: sensor waits for first_scored_interval forever, trust fixed 0.50, replay room line empty -> MAE published, trust from MAE, replay line drawn on whole cycles and None on the others |
| R1: drift watch (`_async_watch_learning_drift`): the accuracy_drift repair issue and the learner auto-rollback | `temperature_bias` over those samples; input health counts rooms partial | can never alarm (bias None) -> alarms after `BIAS_TRIP_DAYS` days out of `BIAS_BAND_C`; rolls back the learners only if no counted day saw a room unusable |
| R2: step-response experiment (`sysid.hold_reason`) | none: unchanged | held, reason not_configured:indoor_temp_entity -> **the same**, byte-identical |

Why the drift watch moves with the one-step sample (R1): it exists to roll back exactly these learners when they walk the model off; folding them on room evidence while the watch stays blind would give a no-indoor install learners without the rollback an indoor install has. Gating it out instead would keep a sensor (MAE) and the replay empty while the band they explain is drawn. Why health counts rooms partial: on an indoor install a single unusable indoor reading makes the day unhealthy (`_inputs_unhealthy` names the indoor key), and the room list is that install's indoor evidence; parity means one flaky room blocks the rollback (the alarm still raises), as one stale indoor sensor does today. Counted only when indoor is unconfigured, a list is configured and the model is single-zone, so no-list and two-zone installs keep today's health.

Why the experiment stays held (R2): the brief names three learners; an armed experiment overrides the pump's commanded power (coordinator.py:10786-10803), and running it on room evidence is a product change no finding names (designer.md "Stops you"). Its hold reason does not change: the predicate's new argument is optional and `sysid.hold_reason` does not pass it. Revision 1's "step-response stand-down" row is withdrawn.

Stays unlearned: no list; a list with any room unusable at either end (quorum met or not); two-zone models (`rooms.house_c`'s own refusal); the lower-floor learner; the experiment. The plan's stand-in (`house_level`'s fallback) is never evidence.

## Measurement (owner order, no finder harness; the designer's probe)

Probe in the Appendix, run at 021356b7 with `PYTHONPATH=tests/hastub:.` over the real `rooms.summarize`, `rooms.house_c`, `fold_house_heat_loss`, `_loss_residual_rejected`, `AccuracyTracker`, `SnapshotRing` and `worst_zone_margin_k`. H = `rooms.house_c` (half quorum), F = whole list usable, P = the plan stand-in. Residual and scale after one fold from 1.0:

| case | truth 0: H / F / P | truth -0.3 K: H / F / P |
|---|---|---|
| one room, read | 0, 1.0000 / 0, 1.0000 / 0, 1.0000 | -0.300, 1.0100 / -0.300, 1.0100 / 0, 1.0000 |
| one room, unread (no quorum) | 0 / none / 0 | **0, 1.0000** / none / **0, 1.0000** |
| 20 rooms, all read | 0 / 0 / 0 | -0.300, 1.0100 / same / 0, 1.0000 |
| 20 rooms, 11 read, same set (quorum met) | 0 / none / 0 | -0.300, 1.0100 / none / 0 |
| 20 rooms, 20 read then 19 | **+0.079, 0.9900** / none / 0 | -0.221, 1.0100 / none / 0 |
| 20 rooms, 9 read (no quorum) | 0 / none / 0 | **0, 1.0000** / none / 0 |
| 2 rooms, 1 read, flips (quorum met) | **+2.000, rejected** / none / 0 | +1.700, rejected / none / 0 |

Lead 3 h, true error 0.6 K, 48 scores: sigma H 0.600, F 0.600, **P 0.000**. Curve (floor 20.0, house 20.2, plan 20.5): margin indoor (null control) +0.20, rooms mean +0.20, **P +0.50**. R1, drift (model 0.6 K warm, 48 samples a day, 6 days, healthy): today bias None, no alarm, trust 0.50; F bias 0.6, alarm day 5, rollback justified, trust 0.80; **P bias 0.0, never alarms, trust 1.00**.

Read: P is vacuous (folds nothing, scores the plan perfect, reads 0.3 K of comfort that is not there, and would silence the drift watch while reporting full trust). H folds a trust-region step on a membership change with no signal and throws +2 K on a 2-room flip. F carries the signal at both ends (1 room, 20 rooms) and abstains otherwise. Null control: indoor configured, every output keeps its indoor reading and today's gates.

## Owning seam and shape

Owner: `thermal_model.learner_room_unread`, the one answer to "is the learners' room observed". `rooms.py` owns the list's semantics in its existing `_READINGS` side table (no coordinator attribute); the coordinator only calls. Seam map: house learner and curve comfort are `learning`, `_record_accuracy`, `_file_lead_predictions` and `_inputs_unhealthy` are `core`; one predicate, so no concern splits.

- rooms.py: a pure whole-list mean (None on a two-zone model, an empty list, or any room whose `usable_c` is None); the side table gains a whole-at-baseline bit, advanced by one call and read with this cycle's readings as "whole at both ends".
- `learner_room_unread(config, rooms_whole=None)`: indoor configured -> None (unchanged); `rooms_whole` None (a caller that does not read the list: `sysid.hold_reason`, R2) -> today's answer; True -> None; False with a list on a single-zone model -> the rooms-partial reason; else not_configured (unchanged).
- Coordinator: the house learner (coordinator.py:5616), curve comfort (8989) and `_record_accuracy` (9771) pass the bool; `observed`, the margin and actual_now stay `room_temperature`, which `house_level` writes as the whole-list mean whenever F holds. `_file_lead_predictions` files no lead note at rooms partial. `_inputs_unhealthy` (9378) returns the rooms-partial reason after its freeze, only that reason (R1).
- F1: the baseline bit advances in `_close_fabric_interval` beside `_last_house_sample` (coordinator.py:5580), not in `_update_current_state`, so a manual refresh or a restart between learner cycles cannot shift it; a restart clears both (no baseline, no fold).
- F2: a counter span (`_async_learn_heat_span`, coordinator.py:1190) folds only when every cycle of the span was whole at both ends, by carrying the rooms-partial reason into the replay gate's clean flag.

```
_update_current_state: read rooms -> rooms.record(current) -> house_level -> state
_close_fabric_interval: _last_house_sample <- state ; rooms baseline bit <- whole(current)
learner | accuracy | health: learner_room_unread(cfg, whole(baseline) and whole(current)) -> None | reason
sysid.hold_reason:          learner_room_unread(cfg)  -> unchanged
```

## Alternatives rejected

- H, the solve's half-quorum mean: measured, a membership change folds 0.99 with no signal; a 2-room flip throws +2 K.
- H with the same valid set at both ends: lead buckets reach 24 h (`LEAD_BUCKETS`), so each promise would carry its set, and a subset mean is the rooms that read, which the curve margin would read as the house.
- P: vacuous by measurement, and it would hold the drift watch silent at trust 1.00.
- The coldest room for curve comfort: the per-room shortfall is `rooms.resolve`'s lift; the curve would chase what the lift corrects.
- R1, gating the one-step sample out and leaving the watch blind: learners fold with no rollback, MAE and replay stay empty beside a drawn band.
- R2, running the experiment on room evidence: an unnamed product change to an actuator override; withdrawn to the owner as a carry.

## Sibling sites (enumerated)

`grep -n "learner_room_unread\|CONF_INDOOR_TEMP_ENTITY\|actual_now\|temperature_bias\|temperature_mae\|_inputs_unhealthy" custom_components/heatpump_optimizer/*.py` at 021356b7: covered -- house learner, curve comfort, `_record_accuracy` (lead score, `AccuracySample`), `_inputs_unhealthy` and its two readers (the drift watch at 9405 and the factory-reset snapshot at 1508), `temperature_mae` and `trust` via `summary` (sensor.py, debugger.py, snapshots), the replay via `measured_since`, `sysid.hold_reason` (unchanged by the optional argument). Out of scope with reason: `_async_learn_lower_floor_loss` (two-zone, its own sensor), `_record_quiet_comfort_period` (reads the plan). Tests patching the old signature: `tests/guard_pins.py` (`lambda cfg: None`), `tests/features.py`'s `_lru` and #2508 sysid rows; expectations stand, signatures widen.

## D12 matrix (indoor x list x quorum x zones x output)

Each row tested on house loss, curve comfort, lead sigma, one-step sample/MAE/replay, drift watch, sysid hold:
1. Null control: indoor present, no list -> today, byte-identical; goldens unchanged.
2. Indoor present, list whole / partial -> today (the list is not read; health unchanged).
3. No indoor, no list -> not_configured everywhere, health unchanged, sysid held as today.
4. No indoor, 1 room read at both ends -> learns from that room; sample scored.
5. No indoor, 1 room unread -> rooms partial, nothing learned, day unhealthy.
6. No indoor, 20 rooms whole at both ends -> learns from the mean.
7. 20 rooms, quorum met but partial (11/20) -> rooms partial.
8. Quorum not met (9/20) -> rooms partial.
9. Whole now, partial at the baseline -> rooms partial (F1: a refresh between learner cycles does not shift the baseline).
10. No indoor, two-zone, list whole -> not_configured, unchanged.
11. Lead filing at rooms partial files nothing; no-list install files as today.
12. R1: no indoor, list whole for 6 days, model 0.6 K warm -> alarm on day 5 and rollback; same with one partial cycle on one counted day -> alarm, no rollback; null control indoor present -> byte-identical alarm days.
13. R2: armed experiment, no indoor, list whole then partial for one cycle -> held throughout with not_configured, no power override; indoor present -> today.
14. F2: a span whose membership changes mid-span -> no fold.
Axes not reached (buffer, secondary heat, mixing valve, DHW, control surface, emitters, cooling): the predicate reads only the indoor key, the room list and the zone flag; the plant freezes stay ahead of it in `learning_freeze.reason`.

## Evidence plan, by file

- Failing tests first, `tests/features_inputs.py`: rows 4, 6, 12 fail at 021356b7 (no fold, no sample, no alarm); 5, 7-9, 11, 14 pin abstention; 1-3, 10, 13 pass at both ends as null controls.
- Harness: the probe, committed under `dev/audit/harnesses/`, run at base and head.
- Goldens: none moves (no fixture under `tests/golden/` configures a room list); `tests/golden/claimed_drift.txt` byte-identical.
- Mutation targets: the two-zone guard and whole-list test, the baseline bit's advance, the `rooms_whole` None/True/False branches, the lead-filing skip, the rooms-partial term in `_inputs_unhealthy`. Run vacuous_probe per the round note before handoff.

## Hot files, order, carries

Hot: `coordinator.py`, `rooms.py`, `thermal_model.py`; `sysid.py` is no longer touched (R2). After R11-D12-no-indoor-house; start from main once it merges. Carries received: the verdict's two fixer notes, built as F1 and F2. Out of scope, reported:
- `tools/audit/enumerate.py d12-cells` lists no level for `CONF_ROOM_TEMPERATURE_ENTITIES`. Carry: dismissed: pending orchestrator routing, no live group owns d12 levels
- `_async_learn_lower_floor_loss` on a two-zone no-indoor install replays from the plan stand-in. Carry: dismissed: measure first before carrying as finding
- R2: `sysid.arm_refusal` has no indoor gate, so a no-indoor install can arm an experiment that holds forever; whether it should refuse at arm, or run on room evidence, is an owner product decision. Carry: dismissed: pending owner decision, no finding names it

## Appendix: the probe

Revision 1's probe (design/r11-d12-no-indoor-learners c1252451e4, design.md Appendix) unchanged, plus:

```python
from custom_components.heatpump_optimizer.accuracy import AccuracySample
from custom_components.heatpump_optimizer.snapshots import SnapshotRing
print("drift | rule | bias | alarm day | rollback justified | trust")
for name, actual in (("today (None)", None), ("F rooms mean", 20.4), ("P plan stand-in", 21.0)):
    acc, ring, day_alarm = AccuracyTracker(), SnapshotRing(), None
    for d in range(6):
        for k in range(48):
            acc.record(AccuracySample(when=t0 + timedelta(days=d, minutes=30 * k), predicted_power_kw=None,
                                      actual_power_kw=None, predicted_temp=21.0, actual_temp=actual))
        if ring.observe_bias(t0 + timedelta(days=d, hours=23), acc.temperature_bias(), True) and ring.alarmed:
            day_alarm = d + 1
    print(f"drift | {name} | {acc.temperature_bias()} | {day_alarm} | {ring.auto_rollback_justified} | {acc.trust():.2f}")
```
