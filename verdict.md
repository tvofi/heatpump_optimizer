Fix review: blocked a9b977959cc3f3bc0fd3e84bb45ed77583ac1aa1 class-open: DhwProfileLearner.async_learn_dynamics, _async_learn_buffer_cooling, score_lead_predictions
pending-ci: gate

Round 1. Head measured: a9b977959cc3f3bc0fd3e84bb45ed77583ac1aa1, own diff against 32ae616ba0b6417f140332b352d3b14cf1afbd12 and, without the merge of main, against 78bdf57886.

## 1. Blocking: after one missed tank reading, a learner folds a sample that contains the held write

The body's rule is right: "A sample may only be folded if no interval it spans had a held write." The code guarantees it only for a sample of exactly one cycle interval. The marks roll every cycle (`supply_hold.cycle_pass`). Two baselines do not move every cycle, so the look-back table's rows "replaced every cycle" and "replaced before the freeze check" are wrong for them:

- `_last_buffer_temp_sample`: `_async_learn_buffer_cooling` is called only where `buffer_reading.ok` (coordinator.py:6057). The fold accepts spans up to 3 h.
- the hot-water learner's `last_temp_sample`: `async_learn_dynamics` is called only with a good tank reading (coordinator.py:6052), and returns on an implausible one (dhw_learning.py:649) before the baseline moves. The fold accepts spans up to 6 h.

One unreadable cycle therefore gives a two-interval sample, while the mark of the first interval has already rolled away. The old two-interval rule froze this case. The new head learns from it, so this is a regression, and it lands in persisted parameters.

Measured on the real coordinator, learners, `hold_supply` and `cycle_pass`, the same script on both trees. 30-minute interval; OFF held at minutes 0 to 7, landed at minute 8; tank unreadable at minute 30, good at minute 60:

| learner | arm | base 32ae616b: freeze at 60, samples | head a9b97795: freeze at 60, samples |
|---|---|---|---|
| buffer cooling | missed reading, held write | `supply_held`, 0 to 0 | none, **0 to 1**, rate 0.3959 to 0.3914 |
| buffer cooling | null: missed reading, no hold | none, 0 to 1 | none, 0 to 1 |
| buffer cooling | held write, no missed reading | `supply_held`, 0 to 0 | none, 0 to 1 (minutes 30 to 60 only: correct, the fix's purpose) |
| buffer cooling | null: neither | none, 0 to 2 | none, 0 to 2 |
| hot-water standby | missed reading, held write | `supply_held`, 0 to 0 | none, **0 to 1**, rate 0.3000 to 0.2668 |
| hot-water standby | null: missed reading, no hold | none, 0 to 1 | none, 0 to 1 |
| hot-water standby | held write, no missed reading | `supply_held`, 0 to 0 | none, 0 to 1 (minutes 30 to 60 only: correct) |
| hot-water standby | null: neither | none, 0 to 2 | none, 0 to 2 |

What this shows and does not: it shows the sample is accepted, not how large the bias is. The temperatures are fixed inputs and do not model what the pump does during the hold, so the rates equal the null arm's. The missed reading is modelled as the learner not being called, which is what the two call sites do. The planned draw is 0, so the learner's own `heated` flag does not catch the pump running on through the held OFF.

The fix brief asked for exactly this: "A learner whose own sample reaches back over the hold must stay frozen: list each learner's look-back and show it." By the same sentence `score_lead_predictions` is open too: the body itself says a prediction filed before a hold can be scored after it, and leaves it uncovered. That was only partly covered before, and is less covered now.

Same shape, read and not measured, for the fixer to disposition by rule:

- `_pending_prediction` is not replaced on a cycle whose solve fails, and still pairs up to 2 h later (`PAIR_MAX_H`);
- an error after `cycle_pass` and before `_async_learn_interval` leaves every baseline in place with the marks already rolled;
- `ran_in`, the frost hold's mark, rolls the same way.

What closes it, in one general rule: judge the freeze by the start of the learner's own sample (did a hold or a held run overlap the time since this baseline?), not by a count of cycles. Then one missed reading, a failed solve and a long-lead prediction are the same case, no learner needs an exception, and no new constant is needed. A test owes the two bold rows above and their nulls. The matrix also needs the rows it leaves out: tank sensor and buffer sensor unreadable for a cycle, each with and without a hold.

Carry: R12-OUTSIDE-REPORT-LEARN-WHY

## 2. Notes, none blocking

Note: combination: the return-sensor notice also warns on a direct floor plant with hot water. The brief names hot water, so the row is as ordered, but the stated reason does not hold: hot water does not sit between the pump and the floor loops there, it takes the pump's water in turns. The help text of the pump-return field tells that same user one sensor is right, and the slab estimate already refuses the reading in an observed hot-water-only run (`slab_seed.hot_water_run`). Such a user has a standing warning whose advice, clearing the field, removes a usable reading. The docstring's "is not told" is untrue for this plant. Worth tvofi's look when item 1 is re-cut: either drop the hot-water term, or say in the docstring and the text what is really wrong (the reading is the tank's during a charge).
Carry: R12-OUTSIDE-REPORT-LEARN-WHY

Note: sibling: `early_cutoff.CutoffState.interval_cut` keeps the same two-cycle mark and has the same gap after a missed reading. It is older than this change. The rule in item 1 would serve it too.
Carry: R12-OUTSIDE-REPORT-LEARN-WHY

Note: figure: the body says "their samples are identical" for the null control. Confirmed here only for the two learners in the table, in the arms without a hold.
Carry: dismissed: the null arms agree on both trees

Note: no independent-plant run with held writes was made, as the body says. None is asked for: the diff touches no solver, plan input or plant model, and item 1 is decided without one.
Carry: dismissed: diff reaches no solver input

## 3. What was checked and holds

- The main claim: a write held and landed within one interval freezes that interval and not the next one (the "no missed reading" arms, both learners).
- `VERSION`, the manifest version, the notes heading, both claim files, the golden files, the structure budgets and `tests/closures.json` are untouched by the branch's own diff (78bdf57886 to head); the differences against 32ae616b come from the merge of main.
- `git merge-tree` against origin/main 659aa761 exits 0, no conflict.
- `Architecture score: dS +0.0000 NULL`, re-derived. No raise in any budget; the frozen line count goes down because tests moved to the seam scripts.
- Step 16: no new refusal on an actuator write.
- Red history of earlier commits was not read in this box; the body's `mutation` prediction is left to CI.
- Mutation proof, re-run with the reviewer's own edits, one at a time; clean runs green (`features_actuation.py` 383, `features_surface.py` 1320, `features_inputs.py` 298 checks). Killed: held write not marked; open hold not carried; held mark never rolled; frost mark never rolled; frost run not marked; the valve, store, hot-water and same-entity terms each dropped; the volume bound `>=` to `>`; `IntervalMark` reading only `open`; reading only `closed` (this last survives `features_actuation.py` and is killed by `features_surface.py`). None survives. No existing check covers item 1: all three scripts are green at this head.
- Not run here: `tests/features.py`, `tests/env_drift.py` and the full gate; left to CI (`pending-ci: gate`).

## Appendix: the reviewer's harness for item 1

Built by the reviewer, not the finder's: the outside report came with none that covers a missed reading. It patches the clock and nothing else. Run in each tree: `PYTHONPATH=tests/hastub:custom_components:tests python3 span_freeze.py <tree>`. Two of the reviewer's runs gave the same output.

```python
"""Does a learner fold a span holding a held power-switch write after one unread cycle?"""
import asyncio
import subprocess
import sys
from datetime import UTC, datetime, timedelta

tree = sys.argv[1]
sha = subprocess.check_output(["git", "-C", tree, "rev-parse", "--short=8", "HEAD"], text=True).strip()

from harness import FakeState  # noqa: E402
from plants import _t2_coord  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import boost, learning_freeze, mixing_valve, pump_arbiter, supply_hold  # noqa: E402

T0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)
CLOCK = [T0]
# The one patch: the clock, on the shared dt_util module every consumer imports.
dt_util.now = lambda *a, **k: CLOCK[0]
dt_util.utcnow = lambda: CLOCK[0]

TEMPS = {"buffer": {0: 40.0, 30: 39.85, 60: 39.7}, "dhw": {0: 50.0, 30: 49.9, 60: 49.8}}
# arm: (cycle 30 reading missed, switch-off attempted)
ARMS = {"A": (True, True), "B": (True, False), "C": (False, True), "D": (False, False)}


def switch(state, at):
    return FakeState(state, last_updated=at)


async def run(learner, arm):
    missed, hold = ARMS[arm]
    CLOCK[0] = T0
    config = {"heat_pump_switch_entity": "switch.hp", "buffer_tank_temp_entity": "sensor.buffer"}
    if learner == "dhw":
        config.update(dhw_enabled=True, dhw_temp_entity="sensor.dhw")
    coord = _t2_coord(**config)
    coord.hass.states.set("switch.hp", switch("on", T0 - timedelta(minutes=2)))
    coord._current_action = {"power": 0.0}
    held = pump_arbiter.state_for(coord)
    boosts = boost.held_for(coord)
    if learner == "buffer":
        key, sample = "buffer_tank_temp_entity", learning_freeze.Sample.STORE
        count = lambda: coord._buffer_cooling_samples
        rate = lambda: coord._buffer_cooling_rate
        learn = coord._async_learn_buffer_cooling
    else:
        key, sample = "dhw_temp_entity", learning_freeze.Sample.PLANT
        count = lambda: coord._dhw_learner.standby.samples
        rate = lambda: coord._dhw_learner.standby.rate
        learn = coord._dhw_learner.async_learn_dynamics
    frozen = lambda: coord._learning_frozen(key, sample=sample)

    async def cycle(minute):
        CLOCK[0] = T0 + timedelta(minutes=minute)
        await supply_hold.cycle_pass(coord.entry, held, coord.arbiter_inputs(), coord._pump_signals)

    await cycle(0)
    frozen0 = frozen()
    await learn(TEMPS[learner][0])
    before, rate_before = count(), rate()

    refused, landed = [], None
    if hold:
        for minute in range(0, 30):
            CLOCK[0] = T0 + timedelta(minutes=minute)
            out = supply_hold.hold_supply(held, coord.arbiter_inputs, boosts, False)
            if out is None:
                refused.append(minute)
                continue
            landed = minute
            coord.hass.states.set("switch.hp", switch("off", CLOCK[0]))
            break

    await cycle(30)
    frozen30 = frozen()
    if not missed:
        await learn(TEMPS[learner][30])
    after30 = count()

    await cycle(60)
    frozen60 = frozen()
    await learn(TEMPS[learner][60])
    print(f"RESULT tree={sha} learner={learner} arm={arm} frozen_at_60={frozen60!r} "
          f"samples_before={before} samples_after={count()} rate_before={rate_before:.6f} rate_after={rate():.6f}")
    print(f"  diag refused={refused} landed={landed} frozen_at_0={frozen0!r} frozen_at_30={frozen30!r} "
          f"samples_after_30={after30} mode={coord.mode} throttling="
          f"{mixing_valve.is_throttling(coord._ctx._thermal_params.mixing_valve_mode)} "
          f"dhw_enabled={coord._ctx._thermal_params.dhw_enabled}")


async def main():
    for learner in ("buffer", "dhw"):
        for arm in ARMS:
            await run(learner, arm)


asyncio.run(main())
```

Output at 32ae616b:

```
RESULT tree=32ae616b learner=buffer arm=A frozen_at_60='supply_held' samples_before=0 samples_after=0 rate_before=0.395880 rate_after=0.395880
  diag refused=[0, 1, 2, 3, 4, 5, 6, 7] landed=8 frozen_at_0=None frozen_at_30='supply_held' samples_after_30=0 mode=auto throttling=False dhw_enabled=False
RESULT tree=32ae616b learner=buffer arm=B frozen_at_60=None samples_before=0 samples_after=1 rate_before=0.395880 rate_after=0.391370
  diag refused=[] landed=None frozen_at_0=None frozen_at_30=None samples_after_30=0 mode=auto throttling=False dhw_enabled=False
RESULT tree=32ae616b learner=buffer arm=C frozen_at_60='supply_held' samples_before=0 samples_after=0 rate_before=0.395880 rate_after=0.395880
  diag refused=[0, 1, 2, 3, 4, 5, 6, 7] landed=8 frozen_at_0=None frozen_at_30='supply_held' samples_after_30=0 mode=auto throttling=False dhw_enabled=False
RESULT tree=32ae616b learner=buffer arm=D frozen_at_60=None samples_before=0 samples_after=2 rate_before=0.395880 rate_after=0.388077
  diag refused=[] landed=None frozen_at_0=None frozen_at_30=None samples_after_30=1 mode=auto throttling=False dhw_enabled=False
RESULT tree=32ae616b learner=dhw arm=A frozen_at_60='supply_held' samples_before=0 samples_after=0 rate_before=0.300000 rate_after=0.300000
  diag refused=[0, 1, 2, 3, 4, 5, 6, 7] landed=8 frozen_at_0=None frozen_at_30='supply_held' samples_after_30=0 mode=auto throttling=False dhw_enabled=True
RESULT tree=32ae616b learner=dhw arm=B frozen_at_60=None samples_before=0 samples_after=1 rate_before=0.300000 rate_after=0.266806
  diag refused=[] landed=None frozen_at_0=None frozen_at_30=None samples_after_30=0 mode=auto throttling=False dhw_enabled=True
RESULT tree=32ae616b learner=dhw arm=C frozen_at_60='supply_held' samples_before=0 samples_after=0 rate_before=0.300000 rate_after=0.300000
  diag refused=[0, 1, 2, 3, 4, 5, 6, 7] landed=8 frozen_at_0=None frozen_at_30='supply_held' samples_after_30=0 mode=auto throttling=False dhw_enabled=True
RESULT tree=32ae616b learner=dhw arm=D frozen_at_60=None samples_before=0 samples_after=2 rate_before=0.300000 rate_after=0.241928
  diag refused=[] landed=None frozen_at_0=None frozen_at_30=None samples_after_30=1 mode=auto throttling=False dhw_enabled=True
```

Output at a9b97795:

```
RESULT tree=a9b97795 learner=buffer arm=A frozen_at_60=None samples_before=0 samples_after=1 rate_before=0.395880 rate_after=0.391370
  diag refused=[0, 1, 2, 3, 4, 5, 6, 7] landed=8 frozen_at_0=None frozen_at_30='supply_held' samples_after_30=0 mode=auto throttling=False dhw_enabled=False
RESULT tree=a9b97795 learner=buffer arm=B frozen_at_60=None samples_before=0 samples_after=1 rate_before=0.395880 rate_after=0.391370
  diag refused=[] landed=None frozen_at_0=None frozen_at_30=None samples_after_30=0 mode=auto throttling=False dhw_enabled=False
RESULT tree=a9b97795 learner=buffer arm=C frozen_at_60=None samples_before=0 samples_after=1 rate_before=0.395880 rate_after=0.391727
  diag refused=[0, 1, 2, 3, 4, 5, 6, 7] landed=8 frozen_at_0=None frozen_at_30='supply_held' samples_after_30=0 mode=auto throttling=False dhw_enabled=False
RESULT tree=a9b97795 learner=buffer arm=D frozen_at_60=None samples_before=0 samples_after=2 rate_before=0.395880 rate_after=0.388077
  diag refused=[] landed=None frozen_at_0=None frozen_at_30=None samples_after_30=1 mode=auto throttling=False dhw_enabled=False
RESULT tree=a9b97795 learner=dhw arm=A frozen_at_60=None samples_before=0 samples_after=1 rate_before=0.300000 rate_after=0.266806
  diag refused=[0, 1, 2, 3, 4, 5, 6, 7] landed=8 frozen_at_0=None frozen_at_30='supply_held' samples_after_30=0 mode=auto throttling=False dhw_enabled=True
RESULT tree=a9b97795 learner=dhw arm=B frozen_at_60=None samples_before=0 samples_after=1 rate_before=0.300000 rate_after=0.266806
  diag refused=[] landed=None frozen_at_0=None frozen_at_30=None samples_after_30=0 mode=auto throttling=False dhw_enabled=True
RESULT tree=a9b97795 learner=dhw arm=C frozen_at_60=None samples_before=0 samples_after=1 rate_before=0.300000 rate_after=0.266876
  diag refused=[0, 1, 2, 3, 4, 5, 6, 7] landed=8 frozen_at_0=None frozen_at_30='supply_held' samples_after_30=0 mode=auto throttling=False dhw_enabled=True
RESULT tree=a9b97795 learner=dhw arm=D frozen_at_60=None samples_before=0 samples_after=2 rate_before=0.300000 rate_after=0.241928
  diag refused=[] landed=None frozen_at_0=None frozen_at_30=None samples_after_30=1 mode=auto throttling=False dhw_enabled=True
```
