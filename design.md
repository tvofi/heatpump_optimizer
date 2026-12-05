# R11-D12-no-indoor-learners: architect note (design)

Base 004f30d3f57ac9e9c82076b3eeba6d30821c2e62 (origin/main). Code read at the predecessor R11-D12-no-indoor-house's handoff head 021356b75afaed05bb2ae58787c49f65172a2ef8 (unmerged; its body refused at the review packet on carries, d0c99db3). This note relies on that head's `coordinator.house_level`, `rooms.house_c` and `rooms.record` moved above the house write; the fixer re-reads the predecessor's merged diff before starting (designer.md step 9).

## The behaviour change, for the owner's read

On an install with no indoor thermometer and a room list (single-zone model), the learners learn from **the mean of the whole room list, and only while every room on the list reads usable, at this cycle and the one before**. Any room unusable, or no list, or a two-zone model: the learners stay frozen as today.

| learner | evidence after | published output, before -> after |
|---|---|---|
| house heat loss (and what it feeds: internal gains, the step-response experiment's stand-down) | whole-list mean as `observed`; the replay starts from the previous cycle's whole-list mean | scale frozen at its configured value, freeze reason `not_configured:indoor_temp_entity` forever -> folds; reason `rooms_partial` on a cycle a room is unusable |
| curve comfort | whole-list mean minus the base floor | no day ever recorded, bias 0 -> days recorded, bias moves |
| lead-time accuracy and the one-step accuracy sample | whole-list mean as the measured temperature; a promise is filed only from a solve whose house was a whole-list mean | sigma 0, no band drawn, the solve's confidence margin (`_confidence_margins`) 0 -> sigma learned, band drawn, the comfort floor lifted by sigma x (1 - trust) as on an indoor install |

Stays unlearned: no list; a list with any room unusable (quorum met or not); two-zone models (the list does not say which floor a room is on, `rooms.house_c`'s own refusal); the lower-floor learner (needs its own sensor, unchanged). The plan's stand-in (`house_level`'s fallback) is never evidence.

## Measurement (finder harness: owner order, no finder harness; this is the designer's probe)

Probe (Appendix, run from a checkout of 021356b7) over the real `rooms.summarize`, `rooms.house_c`, `fabric_learning.fold_house_heat_loss`, `_loss_residual_rejected`, `AccuracyTracker` and `worst_zone_margin_k` at 021356b7 (`PYTHONPATH=tests/hastub:.`). Rules: H = `rooms.house_c` (half quorum, the solve's house), F = whole list usable, P = the plan stand-in. Room offsets spread 3 K over 20 rooms; 2-room list at -1/+1 K; interval 0.5 h at 15 K. Residual and scale after one fold from 1.0:

| case | truth 0: H / F / P | truth -0.3 K: H / F / P |
|---|---|---|
| one room, read | 0, 1.0000 / 0, 1.0000 / 0, 1.0000 | -0.300, 1.0100 / -0.300, 1.0100 / 0, 1.0000 |
| one room, unread (no quorum) | 0 / none / 0 | **0, 1.0000** / none / **0, 1.0000** |
| 20 rooms, all read | 0 / 0 / 0 | -0.300, 1.0100 / same / 0, 1.0000 |
| 20 rooms, 11 read, same set (quorum met) | 0 / none / 0 | -0.300, 1.0100 / none / 0 |
| 20 rooms, 20 read then 19 (coldest drops) | **+0.079, 0.9900** / none / 0 | -0.221, 1.0100 / none / 0 |
| 20 rooms, 9 read (no quorum) | 0 / none / 0 | **0, 1.0000** / none / 0 |
| 2 rooms, 1 read, flips (quorum met) | **+2.000, rejected** / none / 0 | +1.700, rejected / none / 0 |

Lead 3 h, true error 0.6 K, 48 scores: sigma H 0.600, F 0.600, **P 0.000**. Curve, floor 20.0, house 20.2, plan 20.5: margin indoor (null control) +0.20, rooms mean +0.20, **P +0.50**.

Read: P (and H below the quorum, which is P) is vacuous: it folds nothing under a real -0.3 K error, scores the plan perfect and reads 0.3 K of comfort that is not there. H's membership change folds a full trust-region step (0.9900) with no signal behind it, and a 2-room flip throws a +2 K residual. F carries the signal at both ends of the range (1 room, 20 rooms) and abstains otherwise. Null control: with an indoor entity configured every learner keeps its indoor reading and today's gates; the room list is not read by them (row N below).

## Owning seam and shape

Owner: `thermal_model.learner_room_unread`, the one answer to "is the learners' room observed", which gains the room evidence; `rooms.py` owns the list's semantics (a pure predicate and the prior cycle's readings in its existing side table, so the coordinator gains no attribute); the coordinator and `sysid.hold_reason` only call. Seam map: `_async_learn_house_heat_loss` and `_track_curve_comfort` are `learning`, `_record_accuracy` and `_file_lead_predictions` are `core`; one predicate, so no concern is split.

- rooms.py: a pure whole-list mean (`None` on a two-zone model, an empty list or any room with `usable_c` None); `record` keeps the previous cycle's readings beside this cycle's, and a reader answers "whole at both ends".
- `learner_room_unread(config, rooms_whole=False)`: indoor configured -> `None` (unchanged); unconfigured -> `None` when `rooms_whole`, a new `rooms_partial` reason when a list is configured and not whole, else `INDOOR_UNCONFIGURED_FREEZE` (unchanged). `sysid.hold_reason` passes the flag through (default keeps its config-`None` contract).
- Coordinator: the three call sites (`coordinator.py` house learner, curve comfort, `_record_accuracy`) pass the flag; `observed`, the margin and `actual_now` stay `room_temperature`, which `house_level` already writes as the whole-list mean whenever F holds (whole implies quorum). `_file_lead_predictions` skips the lead-bucket notes when the reason is `rooms_partial` (no-list installs unchanged, so their filing is byte-identical).

```
_update_current_state: read rooms -> rooms.record(prior<-current) -> house_level -> state
learner (house | curve | accuracy):  learner_room_unread(cfg, rooms.whole_both_ends(...)) -> None | reason
```

## Alternatives rejected

- H, the solve's half-quorum mean: measured above, a membership change folds 0.99 with zero signal; a 2-room flip throws +2 K.
- H with the same valid set at both ends: the lead buckets reach 24 h (`LEAD_BUCKETS`), so each promise would carry its set; and a subset mean is the level of the rooms that read, which the curve margin reads as the house's.
- P, the plan stand-in: vacuous by measurement (residual 0, sigma 0.000, margin +0.50).
- The coldest room for curve comfort: the per-room shortfall is `rooms.resolve`'s lift, and the solve's floor is on the model's house node; the curve would chase what the lift corrects.

## Sibling sites (enumerated)

`grep -n "learner_room_unread\|CONF_INDOOR_TEMP_ENTITY" custom_components/heatpump_optimizer/*.py` at 021356b7: covered -- the house learner, curve comfort, `_record_accuracy` (lead score and the one-step sample's `actual_temp`), `sysid.hold_reason`; downstream, internal gains folds the house residual. Out of scope with reason: `_async_learn_lower_floor_loss` (two-zone only, its own sensor), `_record_quiet_comfort_period` (reads the plan, not the room), `_inputs_unhealthy` (a snapshot health flag, no room value). Tests that patch the old signature: `tests/guard_pins.py` (`lambda cfg: None`), `tests/features.py`'s `_lru` and #2508 sysid rows; their expectations stand (no list), signatures widen.

## D12 matrix (indoor x list x two-zone x learner)

Rows, each tested on all three learners (house loss incl. sysid stand-down, curve comfort, lead/one-step accuracy):
1. N, null control: indoor present, no list -> today, byte-identical; goldens unchanged.
2. N2: indoor present, list whole / partial -> today (the list is not read by the learners).
3. no indoor, no list -> `not_configured:indoor_temp_entity`, unchanged.
4. no indoor, 1 room read at both ends -> learns from that room.
5. no indoor, 1 room unread -> `rooms_partial`, nothing learned.
6. no indoor, 20 rooms whole at both ends -> learns from the mean.
7. no indoor, 20 rooms, quorum met but partial (11/20) -> `rooms_partial`.
8. no indoor, quorum not met (9/20) -> `rooms_partial`.
9. no indoor, whole now but partial at the previous cycle -> `rooms_partial` (the membership step above).
10. no indoor, two-zone, list whole -> `not_configured`, unchanged.
11. lead filing: a solve at a partial list files no lead promise; a no-list install files as today.
Axes not reached (buffer, secondary heat, mixing valve, DHW, control surface, emitters, cooling): the predicate reads only the indoor key, the room list and the zone flag; cooling and the other plant states keep their existing freezes ahead of it.

## Evidence plan, by file

- Failing tests first, in `tests/features_inputs.py` (the predecessor's no-indoor seam script): rows 4, 6 fold/record/score at base 021356b7 and fail; rows 5, 7, 8, 9, 11 pin the abstention; rows 1-3, 10 pass at both ends as the null control.
- Finder's harness: the probe above, committed under `dev/audit/harnesses/` with its table, run at base and head; null control row 1.
- Goldens: none moves (no solve fixture under `tests/golden/` configures a room list; `config_flow.json` names the key as schema only); `tests/golden/claimed_drift.txt` byte-identical.
- Mutation targets: the two-zone guard and the whole-list test in the rooms predicate, the previous-cycle check, the `rooms_whole` branch in `learner_room_unread`, the lead-filing skip. Run vacuous_probe per the round note before handoff.

## Hot files, order, carries

Hot: `coordinator.py` (shared; this group owns only the learners' evidence read), `rooms.py`, `thermal_model.py`, `sysid.py`. After R11-D12-no-indoor-house; start from main once it merges. Carries received: none. Out of scope, reported:
- `tools/audit/enumerate.py d12-cells` lists no level for `CONF_ROOM_TEMPERATURE_ENTITIES` (room list present/absent): the axis this group and its predecessor turn on is unenumerated (`enumerate.py d12-cells | grep -c ROOM_TEMPERATURE` answers 0). Carry: pending orchestrator routing (no live group owns the d12 levels)
- Unmeasured observation: on a two-zone model with a lower-floor sensor and no indoor entity, `_async_learn_lower_floor_loss` runs (`_learning_frozen` passes the unconfigured indoor slot) and replays from an upper zone that is `house_level`'s plan stand-in. Not carried as a finding until measured (finding-propagation.md). Carry: pending orchestrator routing, measure first

## Appendix: the probe

```python
"""Measure candidate learner evidence on a no-indoor install, real modules only.

Run from a checkout: PYTHONPATH=tests/hastub:. python3 <this> 
Rules: H = rooms.house_c (half quorum, the solve's house), F = the whole list
usable, else no evidence; P = the plan stand-in (what house_c falls back to).
"""
import sys
from datetime import datetime, timedelta, timezone
from custom_components.heatpump_optimizer import rooms
from custom_components.heatpump_optimizer.fabric_learning import fold_house_heat_loss, HOUSE_LOSS_MAX_STEP
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
from custom_components.heatpump_optimizer.curve_learning import worst_zone_margin_k
from custom_components.heatpump_optimizer.accuracy import AccuracyTracker
from custom_components.heatpump_optimizer.coordinator import HOUSE_LOSS_MAX_RESIDUAL, _loss_residual_rejected

def room_list(n, read, offsets, shift=0.0):
    return [rooms.RoomReading(f"sensor.r{i}", 20.0 + shift + offsets[i], problem=None if i in read else "unavailable") for i in range(n)]

def full(readings):
    s = rooms.summarize(readings)
    return None if s is None or s.valid_count != len(readings) else s.mean_c

def rule(name, readings, plan_c):
    if name == "H": return rooms.house_c(readings, False, plan_c)
    if name == "F": return full(readings)
    if name == "P": return plan_c

p = ThermalParameters()
DT, DTH = 15.0, 0.5
offs20 = [-1.5 + 3.0 * i / 19 for i in range(20)]
CASES = {  # name: (n, read at interval start, read at end, offsets)
    "one room, read":            (1, {0}, {0}, [0.0]),
    "one room, unread (no quorum)": (1, set(), set(), [0.0]),
    "20 rooms, all read":        (20, set(range(20)), set(range(20)), offs20),
    "20 rooms, 11 read, same set": (20, set(range(9, 20)), set(range(9, 20)), offs20),
    "20 rooms, all read then 19 (coldest drops)": (20, set(range(0, 20)), set(range(1, 20)), offs20),
    "20 rooms, 9 read (no quorum)": (20, set(range(11, 20)), set(range(11, 20)), offs20),
    "2 rooms, 1 read (quorum, flips)": (2, {0}, {1}, [-1.0, 1.0]),
}
print(f"HOUSE_LOSS_MAX_RESIDUAL={HOUSE_LOSS_MAX_RESIDUAL} HOUSE_LOSS_MAX_STEP={HOUSE_LOSS_MAX_STEP}")
print("case | rule | residual K | rejected | scale after one fold from 1.0")
for truth in (0.0, -0.3):
  print(f"-- the house ends {truth:+.1f} K off the plan's prediction (the learning signal)")
  for case, (n, r0, r1, offs) in CASES.items():
    a, b = room_list(n, r0, offs), room_list(n, r1, offs, truth)
    for name in "HFP":
        e0, e1 = rule(name, a, 20.0), rule(name, b, 20.0)
        if e0 is None or e1 is None:
            print(f"{case} | {name} | none | - | 1.0 (no evidence)"); continue
        res = e1 - e0  # house exactly as predicted: any residual is the evidence's
        rej = _loss_residual_rejected(res, "probe")
        fold = None if rej else fold_house_heat_loss(1.0, p, res, DT, DTH)
        print(f"{case} | {name} | {res:+.3f} | {rej} | {('%.4f' % fold[1]) if fold else '-'}")

# lead-time: actual 0.6 K below every promise (a model that runs warm)
print("lead | rule | sigma after 48 scores (true |err| 0.6)")
t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
for name in "HFP":
    acc = AccuracyTracker()
    for k in range(48):
        when = t0 + timedelta(hours=k)
        acc.note_lead_prediction(when, 3.0, 21.0)
        actual = {"H": 20.4, "F": 20.4, "P": 21.0}[name]  # P: the plan's own value for now
        acc.score_lead_predictions(when, actual, window_hours=0.5)
    print(f"lead | {name} | {acc.sigma(3.0):.3f}")
# curve comfort: floor 20.0, house mean 20.2, coldest room 19.0, plan says 20.5
print("curve | rule | margin K")
for name, v in (("indoor (null control)", 20.2), ("H/F rooms mean", 20.2), ("P plan stand-in", 20.5)):
    print(f"curve | {name} | {worst_zone_margin_k((v, v, v), 20.0):+.2f}")
```
