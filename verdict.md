Fix review: blocked 6b75d3c366d0ee9e184fd24ca472318bad797254 setup-worse: after a power cut in which the pump's switch never reads off, the number the pump woke with replaces the user's own set-point, and Off then restores it
pending-ci: gate

Round 1. Head measured: 6b75d3c366d0ee9e184fd24ca472318bad797254. Base: fe7e676c978386b7284d0729b72779488c4e51a4 (P03 as repaired).

## Blocking

**B1. Removing `_send_again` (r143 to r145) loses the user's space set-point.** `pump_arbiter.py`, `hold`, `_adopt`, `_edited`.

The body says `hold` finds the same difference once the pump has settled. It does, but `_arbitrate` calls `_adopt` before `hold`. On the first settled pass `_adopt` still finds the old record and the old `space_before`, so it reads the pump's reset number as a person's edit and makes it the baseline Off restores. At the base, `_send_again` dropped that record within the first 45 s, and the resend cleared `space_before` through `_arm_space`.

`_pump_off` clears `space_before` only on a pass that reads the switch as off. A pump and relay that lose power together go from on to unavailable (or unknown) and back to on, or the cut falls between two passes, so no pass reads off.

A set-point already armed at the user's number, then a cut, the pump waking on its own number, passes at 0, 3, 20, 60 s and on:

| set-point | user's | pump's own | switch during the cut | Off restores, base | Off restores, head |
|---|---|---|---|---|---|
| water | 40 | 45 | unavailable, unknown, or never seen | 40 | **45** |
| water | 40 | 30 | unavailable, unknown, or never seen | 40 | **30** |
| indoor | 21 | 28 | unavailable, unknown, or never seen | 21 | **28** |
| all three | | | off (null) | user's | user's |
| all three | | | no cut (null) | user's | user's |

9 of 15 rows are worse at the head, 0 of 15 at the base. Putting back `_send_again` and its call alone, on the head, gives 15 of 15 right. The wrong number is written when the optimizer is turned off and stays until someone notices. The base's protection needs a pass inside the 45 s; the switch-on event starts one.

The matrix row "indoor set-point; no switch; unreadable switch: unchanged" is therefore wrong. `features_actuation` covers an unreadable switch only with nothing armed, and armed set-points only with a switch that reads off.

The arm need not come back. One rule that names no test row: a pump that has not settled has no reading a person could have edited. In `_adopt`, ahead of its return:

    if not _settled(inp, now):
        held.space_before = None

Tried on the head: 15 of 15 rows right, and all 603 checks of `features_actuation` pass. That is one trial, not a review of the repair. The repair owes a check with an armed set-point over off, unavailable, unknown and never seen, for water and indoor, failing on this head.
Carry: R12-SIMPLIFY-P04

## Notes

**N1.** Note: stale-body: "The writers already refuse a value of an ended step, so the old value is not sent either" does not hold for all five writers. The disinfection follower and the space circulation pump have no step check. With the action cut at 14:50 and the write half starting at 15:00:01, both run on step 0's action (displace 2.0) at the head and on step 1's (9.0) at the base; the 15:01 tick corrects them. The delay is at most about a minute and I found no plan where it changes heat or hot water, so it does not block. The body should say it, and the ten-call check (`_WH_TAIL`) reads neither output.
Carry: R12-SIMPLIFY-P04

**N2.** Note: null-control: "0 of 1008 rows moved" is no evidence for the resend. I repeated it (1008 rows, 0 moved, 0 worse), but the resend's timing did change (0 s to 60 s in my probe) and no row saw it, so the harness does not model a pump that resets its set-point. It does speak for the lease and the hot-water duty.
Carry: R12-SIMPLIFY-P04

## Removed arms

| arm | judgement |
|---|---|
| `_send_again` | reached by a real setup: B1 |
| `recut_late`, second round of writers | reached; the minute tick takes over within about a minute wherever `step_gate` holds. A stale plan, Off, comfort, boost or an experiment had no re-cut before either. N1 |
| `_blocks` with no coordinator; no reading in the night register; `_band_kw` without params | not reached: the only callers pass a coordinator, a missing reading gives the same None, and the coordinator always passes its parameters |
| `_lapsed` | merged into `_leased`, judged once before the ledger. `note_pass`, now ahead of the ledger, touches nothing the ledger reads. Leaving the ledger's early call out changes only the booked label |
| missing reader, snapshot, midnight, fourth price series | not reached: each has callers that always pass it, and `_price_series` returns four values or None |
| lone settled part | not reached: `interval_parts` sets a single part to the whole interval |
| a task that is None | not reached: a stub's answer only |
| `_fetch_failure` | same answer: the one function that raises both price failures names the reason first |
| unit conversion, state lookup, `_begin`, quiet keys, mold cap, tap question, `SOLVING_MODES` | same result by reading |
| schedule sensor | asks the rows it shows; differs only where no powered step has a tank temperature |

No constant, threshold, option or gate is added. No budget is raised.

## Stacking

Built on `handoff/r12-simplify-p03`; its repair fe7e676c9783 is an ancestor of this head. It cannot merge before P03. The merge tree with main bb113e71a625 is clean. `VERSION`, the manifest, the notes and the golden files do not differ from P03.

## Runs

- `features_actuation` (603 checks), `features_surface`, `features_inputs`, `guard_pins`, `manual_plan`, `finite_boundary`: green at the head.
- New `features_actuation` on the old production code: 10 of 603 fail, as the body says (it counts 600).
- Lease skipped during a frost hold: 1 of 603 fails, the check the body names.
- `generality_matrix`: 73 of 73 rows, 236 of 236 levels, 27477 of 27477 pairs, same at both ends.

Not run here: the gate, mutation table, architecture score, `env_drift`, `check_scopes`, `stress`, the audit's 17 probe files, the typing ruler, and the body's LINE_REVERT proof by itself. The body's figures for those are not verified, and the red history was not read. The probes below are the reviewer's own, not the finder's. The body's named rule of closing the class, a row per setup, is what missed B1.

## Probe for B1

Run at the repository root with `PYTHONPATH=tests/hastub:tests`. Metric: kept, the number Off restores. Perturbation: put `_send_again` back.

```python
"""A pump whose switch never reads `off` across a power cut: what an Off restores afterwards.
Metric: RESULT rows: kept= the baseline Off restores, C; water= the entity at the end; writes=(second after the switch-on, value).
Run (repo root): PYTHONPATH=tests/hastub:tests python3 wake_probe.py . Null: gap=off (a seen switch-off) and gap=none (no cut)."""
import asyncio, sys, os
from datetime import timedelta
sys.path[:0] = ["tests", "tests/hastub"]
from harness import FakeState
import plants as p
from heatpump_optimizer import off_restore, pump_arbiter as pa
from heatpump_optimizer.entry_config import EntryConfig
W = "number.water_set"
def run(gap, own="45", user="40", lag=3, duties="s"*16, flow=True, dead_water="unavailable"):
    c = p._PaCoord(p._PA_TUYA, duties=duties, flow=flow)
    c._config = EntryConfig.from_mapping({**c._config, "heat_pump_switch_entity": "switch.hp"})
    lims = {"min": 25, "max": 63} if flow else {"min": 5, "max": 63}
    calls, sent = c.hass.services.calls, []
    t_on = p._PA_T0 + timedelta(minutes=10)
    def water(v): c.hass.states.set(W, FakeState(v, attributes=lims))
    def go(sec):  # seconds from the switch-on
        pa_t = 10 + sec / 60
        p._pa_run(c, pa_t)
        for _d, _s, data in list(calls):
            v = str(data.get("option", data.get("value")))
            if data["entity_id"] == W: sent.append((sec, float(v))); water(v)
            else: c.device(data["entity_id"], v)
        calls.clear()
    water(user)
    c.hass.states.set("switch.hp", FakeState("on", last_updated=p._PA_T0 - timedelta(hours=1)))
    for s in (-600, -540, -480): go(s)
    plan = float(c.hass.states.get(W).state); sent.clear()
    if gap != "none":
        if gap != "unseen":
            c.hass.states.set("switch.hp", FakeState(gap, last_updated=p._PA_T0 + timedelta(minutes=5)))
            water("25" if gap == "off" else dead_water)
            for s in (-300, -240, -180, -120, -60): go(s)
        c.hass.states.set("switch.hp", FakeState("on", last_updated=t_on))
        go(0); water(own); 
    go(lag)
    for s in (20, 60, 80, 120, 180, 240, 300): go(s)
    kept = asyncio.run(off_restore.async_armed_entry(c.hass, c.entry, pa.CONSUMER))
    return kept and float(kept["value"]), plan, float(c.hass.states.get(W).state), sent
for flow, own, user in ((True, "45", "40"), (True, "30", "40"), (False, "28", "21")):
    for gap in ("none", "off", "unavailable", "unknown", "unseen"):
        k, plan, w, sent = run(gap, own, user, flow=flow)
        print(f"RESULT {'water' if flow else 'indoor'} own={own} user={user} gap={gap}: kept={k} plan={plan} water={w} writes={sent} {'LOST' if k != float(user) else 'ok'}")
```

## Probe for N1

```python
"""What action the two unguarded tail writers run on when the write half starts after a quarter (14:50 cut, 15:00:01 write).
RESULT <writer>: (minute, displace of the action it reads); step 0 plans 2.0, step 1 plans 9.0. Null: start=14:50:30."""
import asyncio, sys
from datetime import timedelta
sys.path[:0] = ["tests", "tests/hastub"]
from dataclasses import replace
from harness import FakeEntry
from homeassistant.util import dt
import plants as p
from heatpump_optimizer import pump_arbiter as pa
async def run(start_s):
    h = p._r11ar_hass(); c = p._r11ar_coord(h, FakeEntry(data=p._r11ar_config(), entry_id=f"tp{start_s}"))
    c._mode, held, T = "auto", pa.state_for(c), p._R11AR_T0
    out = []
    def spy(name, real):
        async def f(*a):
            out.append((name, round((dt.now()-T).total_seconds()/60, 1), (c._current_action or {}).get("displace_value")))
            return await real(*a)
        return f
    dt.freeze(T + timedelta(minutes=14, seconds=50))
    c._optimization_result = replace(p._r11ar_plan("ssss"), displace_schedule=[2.0, 9.0, 5.0, 5.0]); c._last_optimization = dt.now()
    c._cut_action(); held.supply = (T, True)
    c._legionella.follower._follow = spy("disinfection", c._legionella.follower._follow)
    c._async_drive_pumps = spy("circulation", c._async_drive_pumps)
    dt.freeze(T + timedelta(seconds=start_s)); await c._actuate_plan()
    dt.freeze(T + timedelta(minutes=16, seconds=1)); await pa.supply_tick(held, held.wiring)
    return out
for name, s in (("null inside", 895), ("crossed", 901)):
    print("RESULT", name, asyncio.run(run(s)))
```

RESULT wake rows=15 worse_base=0 worse_head=9 worse_head_with_send_again=0
RESULT charge_flag rows=1008 moved=0 worse=0
RESULT verdict=blocked class=setup-worse
