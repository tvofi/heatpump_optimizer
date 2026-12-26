Fix review: blocked a31ceba5b731e121c7322976317357964c9d0419 combination-worse: with the frost hold (on by default) and no power meter, the long lead buckets never fill in cold weather, so the opt-in comfort-floor margin and the tank band shrink against main
pending-ci: gate

Round 2, a delta review of a9b97795..a31ceba5. The finding that blocked round 1 is resolved. One new finding blocks. It comes from the new treatment of lead predictions, which round 1 asked for without measuring what it does to the margin; that is the reviewer side's miss, not the fixer's alone.

## 1. Blocking: a lead prediction is dropped for any hold since its filing, and that evidence is a plan input

`AccuracyTracker.score_lead_predictions` now drops a prediction if any departure falls between its filing and its scoring. A hold that recurs daily therefore leaves the 24 h bucket empty for good, and a shorter bucket where it recurs more often. `AccuracyTracker.sigma` then answers from the nearest filled bucket, a shorter lead.

`sigma` is read in two places:

- `coordinator._confidence_margins` turns it into the comfort-floor margin of the solve (`rooms.floor_limits`), where `confidence_margins_enabled` is on (default off);
- `published_plan` draws the tank's band from it, on any plant with a tank probe.

So the body's sentence "The diff touches no solver, plan input or plant model" does not hold for installs with confidence margins on, and the matrix has no row for them.

The frost hold is the wide case: it is on by default below 2 °C, and with no power reading every plan-off cycle is marked as a possible run. Measured over 30 cold days on the real coordinator, `frost_hold.gate`, `cycle_pass`, `_record_accuracy` and `_confidence_margins`, the same script on each tree. Counts are per lead bucket 1, 3, 6, 12 and 24 h; the room and the tank count alike:

| plant and plan | main side (381da76e), and a9b97795 | this head | 24 h margin, main side to head |
|---|---|---|---|
| frost hold, no meter, plan off 10 h a day | 839, 839, 839, 828, 812 | 719, 479, 120, **0, 0** | 0.35 to **0.15** K |
| frost hold, no meter, plan off 2 h a day | 1318, 1314, 1308, 1296, 1276 | 1258, 1134, 951, 591, **0** | 0.35 to **0.22** K |
| frost hold, meter reads 0.02 kW while held | 1438, 1434, 1428, 1416, 1392 | the same | 0.35, unchanged |
| null: frost hold on, plan never off | 1438, 1434, 1428, 1416, 1392 | the same | 0.35, unchanged |
| null: frost hold off | 1438, 1434, 1428, 1416, 1392 | the same | 0.35, unchanged |

The outside user's own case, a write held by the minimum run (second probe, 30 days): one hold a day gives 1363 scored 24 h predictions on 381da76e and 0 here; four a day leave only the 1 h and 3 h buckets, where 381da76e fills all five.

What this shows and does not:

- The counts come from the product's code. The error sizes are assumed (0.1, 0.2, 0.3, 0.45, 0.7 K, growing with the lead), so the margins in K are an example. The direction holds wherever the error grows with the lead.
- The runs start with an empty record. An install whose buckets are already filled keeps its old value, no longer updated.
- No independent-plant run was made, by the fixer or here, so the one number per row that the owner's order asks for does not exist for this row. The margin shows the plan's input moves; it does not show the size in money and comfort.

The restart rule has the same effect without any hold: with a power switch configured, every restart drops all unscored predictions, so an install restarted daily never fills the 24 h bucket.

**The simplest repair, measured.** Lead sigma is not a parameter of the plant. It records how far the house lands from what the plan promised, and holds that recur are part of that. Without the `departures` argument at the two call sites, the ask over the settled interval still applies, as on main, and all five rows above read exactly as on 381da76e. The restart rule would go with it. That removes code and needs no constant.

This reverses one point of round 1 and touches the brief's sentence that a learner whose sample reaches back over the hold must stay frozen. Which reading applies to lead sigma is tvofi's or the orchestrator's to say. If the drop stays, the matrix needs rows for confidence margins and for the tank band, each with and without the frost hold, and the independent-plant number for them.

Carry: R12-OUTSIDE-REPORT-LEARN-WHY

## 2. Prior findings

| round 1 | at this head |
|---|---|
| buffer cooling folds over a held write after a missed reading | resolved: `supply_held` at minute 60, samples 0 to 0 |
| hot-water standby, the same | resolved: `supply_held`, 0 to 0 |
| the null arms, and the "held write, no missed reading" arms | unchanged from a9b97795 (nulls 0 to 1 and 0 to 2; held write 0 to 1) |
| lead predictions scored across a hold | changed as asked, with the effect in item 1 |
| a prediction standing through a failed solve; an error between the cycle pass and the learners | resolved: each ask states its sample's start, and the default start moves only when the fabric interval closes |
| the frost mark and the early cut's two-cycle mark | resolved: one comparison, `drift.departed` |
| the shared-return notice on a direct floor plant with hot water | resolved: silent there, text and docstring corrected |

The asks that state no start were read: they are point readings, or replay the fabric interval whose opening is the default. No baseline that outlives a restart was found: tank, buffer, experiment samples and the pending prediction are all in memory only.

## 3. The trial join 7bc160e442e8

The resolution of `cycle_pass` in `supply_hold.py` holds. Against this head that file differs only by batch F's typed `entry` (four signatures and the `TYPE_CHECKING` import); the mark rolls are gone and this branch's docstring is kept. No production or test code in the join uses the removed names, and there are no conflict markers. On the join: `features_actuation.py` 608 and `features_model.py` 709 checks pass, `typing_ruler.py` passes. Only this file's resolution was read. Item 1 is in the join too.
Carry: dismissed: the resolution holds

## 4. Notes, none blocking

Note: clock: after a held write, a clock set back by 24 h keeps the buffer learner frozen until the clock passes the mark. 381da76e does the same; a9b97795 did not. No worse than main. `drift.not_ahead` is the package's treatment for such a stamp.
Carry: R12-OUTSIDE-REPORT-LEARN-WHY

Note: figure: "gather evidence more slowly than before" understates the cost. At one hold a day the 24 h bucket gathers nothing.
Carry: R12-OUTSIDE-REPORT-LEARN-WHY

## 5. What was checked

- At this head: `features_model.py` 709, `features_actuation.py` 387, `features_surface.py` 1321 and `features_inputs.py` 299 checks pass.
- Mutation proof, the reviewer's own edits, one at a time, all six killed by `features_model.py`: the comparison made strict; the start dropped from the buffer ask; from the hot-water ask; a prediction judged by its target; the end of a hold not recorded; the restart rule off.
- `structure.py` passes and no budget is raised. `Architecture score: dS +0.0006 IMPROVES` re-derived. `features_freeze.py --check` holds.
- `VERSION`, the manifest, the release notes, the golden and claim files and `tests/closures.json` are untouched by the branch's own diff from 78bdf57886.
- `git merge-tree` against origin/main 659aa761 exits 0. The body's head is the head measured.
- No new refusal on an actuator write.
- `entities.py` has no result here: it was cut off at this box's 20-minute limit before its closing line. Its `FAIL` lines up to there look like its own instruments' planted cases, which was not confirmed. Left to CI.
- Not run here: `features.py`, `env_drift.py` and the gate. The red history was not read in this box. The 22 unpinned mutation sites are left to CI.

## Appendix: the reviewer's harness for item 1

Built by the reviewer. Run in each tree: `PYTHONPATH=tests/hastub:custom_components:tests python3 frost_leads.py <tree>`. It patches the clock, and in the metered row the power reading. Round 1's harness was re-run unchanged.

```python
"""Reviewer's probe: frost hold (default on) through 30 cold days; which lead buckets fill, and the comfort-floor margin they give."""
import asyncio, subprocess, sys
from datetime import UTC, datetime, timedelta
tree=sys.argv[1]
sha=subprocess.check_output(["git","-C",tree,"rev-parse","--short=8","HEAD"],text=True).strip()
from harness import FakeState
from plants import _t2_coord
from homeassistant.util import dt as dt_util
from heatpump_optimizer import frost_hold, pump_arbiter, supply_hold
from heatpump_optimizer.accuracy import LEAD_BUCKETS
T0=datetime(2026,1,10,0,0,tzinfo=UTC); CLOCK=[T0]
dt_util.now=lambda *a,**k: CLOCK[0]
dt_util.utcnow=lambda: CLOCK[0]
ERR={1.0:.1,3.0:.2,6.0:.3,12.0:.45,24.0:.7}   # assumed: error grows with lead
OFF={"night+afternoon off":lambda h: h<6 or 14<=h<18, "2h off a day":lambda h: 17<=h<19, "never off (null)":lambda h: False}
async def run(name, frost, meter, days=30):
    CLOCK[0]=T0
    c=_t2_coord(heat_pump_switch_entity="switch.hp",indoor_temp_entity="sensor.in",dhw_enabled=True,dhw_temp_entity="sensor.dhw",
                confidence_margins_enabled=True,frost_hold=frost)
    c.hass.states.set("switch.hp",FakeState("on",last_updated=T0-timedelta(days=1)))
    c._current_action={"power":0.0}; c._dhw_temperature=50.0
    if meter is not None:
        real=c.arbiter_inputs
        from dataclasses import replace
        c.arbiter_inputs=lambda: replace(real(),measured_power_kw=meter)
    held=pump_arbiter.state_for(c); seen=0
    for k in range(days*48):
        t=T0+timedelta(minutes=30*k); CLOCK[0]=t
        await supply_hold.cycle_pass(c.entry,held,c.arbiter_inputs(),c._pump_signals)
        c._close_fabric_interval(); c._ctx._current_state.room_temperature=21.0
        c._pending_prediction={"when":t-timedelta(minutes=30)}
        c._record_accuracy()
        for l in LEAD_BUCKETS:
            c._accuracy.note_lead_prediction(t+timedelta(hours=l),l,21.0+ERR[l]); c._dhw_accuracy.note_lead_prediction(t+timedelta(hours=l),l,50.0+ERR[l])
        off=OFF[name](t.hour)
        for m in range(0,30,10):          # the step tick's writes
            CLOCK[0]=t+timedelta(minutes=m,seconds=30)
            frost_hold.gate(held,c.arbiter_inputs,not off)
        seen+=held.frost_holding
    a=c._accuracy; dt_h=max(c._ctx._opt_config.time_step_minutes,1.0)/60; m=c._confidence_margins(round(24/dt_h)); cnt=lambda x:[x.lead_counts.get(l,0) for l in LEAD_BUCKETS]
    print(f"RESULT tree={sha} plan={name!r} frost_hold={frost} meter_kw={meter} holding_cycles={seen} room_counts={cnt(a)} tank_counts={cnt(c._dhw_accuracy)} "
          f"room_sigma24={a.sigma(24.0):.2f} trust={a.trust():.2f} margin_24h={0 if m is None else m[-1]:.2f}")
async def main():
    for n in OFF: await run(n,True,None)
    await run("night+afternoon off",True,0.02)
    await run("night+afternoon off",False,None)
asyncio.run(main())
```

Output at 381da76e:

```
RESULT tree=381da76e plan='night+afternoon off' frost_hold=True meter_kw=None holding_cycles=600 room_counts=[839, 839, 839, 828, 812] tank_counts=[839, 839, 839, 828, 812] room_sigma24=0.70 trust=0.50 margin_24h=0.35
RESULT tree=381da76e plan='2h off a day' frost_hold=True meter_kw=None holding_cycles=120 room_counts=[1318, 1314, 1308, 1296, 1276] tank_counts=[1318, 1314, 1308, 1296, 1276] room_sigma24=0.70 trust=0.50 margin_24h=0.35
RESULT tree=381da76e plan='never off (null)' frost_hold=True meter_kw=None holding_cycles=0 room_counts=[1438, 1434, 1428, 1416, 1392] tank_counts=[1438, 1434, 1428, 1416, 1392] room_sigma24=0.70 trust=0.50 margin_24h=0.35
RESULT tree=381da76e plan='night+afternoon off' frost_hold=True meter_kw=0.02 holding_cycles=600 room_counts=[1438, 1434, 1428, 1416, 1392] tank_counts=[1438, 1434, 1428, 1416, 1392] room_sigma24=0.70 trust=0.50 margin_24h=0.35
RESULT tree=381da76e plan='night+afternoon off' frost_hold=False meter_kw=None holding_cycles=0 room_counts=[1438, 1434, 1428, 1416, 1392] tank_counts=[1438, 1434, 1428, 1416, 1392] room_sigma24=0.70 trust=0.50 margin_24h=0.35
```

Output at a31ceba5:

```
RESULT tree=a31ceba5 plan='night+afternoon off' frost_hold=True meter_kw=None holding_cycles=600 room_counts=[719, 479, 120, 0, 0] tank_counts=[719, 479, 120, 0, 0] room_sigma24=0.30 trust=0.50 margin_24h=0.15
RESULT tree=a31ceba5 plan='2h off a day' frost_hold=True meter_kw=None holding_cycles=120 room_counts=[1258, 1134, 951, 591, 0] tank_counts=[1258, 1134, 951, 591, 0] room_sigma24=0.45 trust=0.50 margin_24h=0.22
RESULT tree=a31ceba5 plan='never off (null)' frost_hold=True meter_kw=None holding_cycles=0 room_counts=[1438, 1434, 1428, 1416, 1392] tank_counts=[1438, 1434, 1428, 1416, 1392] room_sigma24=0.70 trust=0.50 margin_24h=0.35
RESULT tree=a31ceba5 plan='night+afternoon off' frost_hold=True meter_kw=0.02 holding_cycles=600 room_counts=[1438, 1434, 1428, 1416, 1392] tank_counts=[1438, 1434, 1428, 1416, 1392] room_sigma24=0.70 trust=0.50 margin_24h=0.35
RESULT tree=a31ceba5 plan='night+afternoon off' frost_hold=False meter_kw=None holding_cycles=0 room_counts=[1438, 1434, 1428, 1416, 1392] tank_counts=[1438, 1434, 1428, 1416, 1392] room_sigma24=0.70 trust=0.50 margin_24h=0.35
```
