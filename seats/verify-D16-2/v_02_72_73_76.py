"""V2 for D16-s2-02, -72, -73, -76. Own metrics, counts on a frozen clock, exact.
Run from the seat worktree: PYTHONPATH=tests/hastub python3 $HOME/verify-D16-2/v_02_72_73_76.py [lost|cut0|cut1|cut2|cut3|closed]  (no argument: all)
-02/-73 lost_*: mean minutes the reachable entity differs from the booked step after ONE lost boundary call, over every cycle phase (5 min
    steps), real cycles included; arms raise/away(3 min), entity switch/valve; `fix` retries until the switch reads the command; null: no miss.
-73 arm two, cut_refusals_on_tick: on-plans of 4 steps x a hot-room cut at each minute through production's on_room_event; refusals by
    allow_on met by the supply tick (reach of the finder's hand-set cut_at).
-72 closed_run: minutes of a hot-water step with the tank above its start in which the switch is on, and in which the pump is asked to heat the
    house (Heating, switch on, set-point over the room/water it controls). null: tank below its start; the house plan idle.
-76 guard_only: -02's minutes with only a delivers_to guard added; write_mode's one production caller on an unavailable select; ledger rows."""
import os, sys, itertools as it
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
from types import SimpleNamespace as NS
from heatpump_optimizer.inputs import delivers_to
PART = sys.argv[1] if len(sys.argv) > 1 else "all"
REAL, STEP = arb.switch_supply, arb.step_supply
ON, OFF, HW = (2.0, 0.0), (0.0, 0.0), (0.0, 2.6)


async def retry(hass, entry, config, e, on, reason):
    await REAL(hass, entry, config, e, on, reason)
    if hass.states.get(e).state != ("on" if on else "off"):
        arb.state_for(entry.runtime_data).supply_held = True


async def guard(hass, entry, config, e, on, reason):
    if delivers_to(hass.states.get(e)):
        await REAL(hass, entry, config, e, on, reason)


def lost(entity, arm, way, every, phase, sw_impl=REAL):
    arb.switch_supply = sw_impl
    seq = [OFF] * 3 + [ON] * 6 if way == "start" else [ON] * 3 + [OFF] * 6
    x = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": VA, "mixing_valve_target": 22.0, "mixing_valve_write_target_kind": "indoor"} if entity == VA else {}
    w = World(seq, every=every, phase=phase, sw="off" if way == "start" else "on", extra=x)
    if arm == "away":
        w.down = {entity: (44, 47)}
    elif arm == "raise":
        hit = []
        w.fail = lambda e, v: e == entity and w.t >= 45 and not hit and not hit.append(1)
    w.run(45 + min(every, 60) + 15)
    want = "on" if way == "start" else "off"
    ok = (lambda s, t: s[SW] in (want, "unavailable")) if entity == SW else (
        lambda s, t: s[VA] == "unavailable" or abs(float(s[VA]) - w.plan.valve_target_schedule[int(t // 15)]) < .3)
    arb.switch_supply = REAL
    rows = [r for r in arb.state_for(w.c).writes if r[1] == "supply"]
    return w.wrong(45, 45 + every + 15, ok), len(rows), sum(c[1] == SW and c[3] == "ok" for c in w.calls)


for every in (30, 60) if PART in ("all", "lost") else ():
    for entity, arm, impl, nm in ((SW, "none", REAL, "null"), (SW, "raise", REAL, "switch_raise"), (SW, "raise", retry, "switch_raise_fix"), (SW, "away", REAL, "switch_away"),
                                  (SW, "away", retry, "switch_away_fix"), (SW, "away", guard, "switch_away_guard_only"), (VA, "none", REAL, "valve_null"), (VA, "away", REAL, "valve_away")):
        r = [lost(entity, arm, way, every, ph, impl) for way in ("start", "stop") for ph in range(0, every, 5)]
        v = [x[0] for x in r]
        print(f"RESULT lost_{nm}_{every}={sum(v) / len(v):.2f} min mean  worst={max(v):.1f} drop_worst={(sum(v) - max(v)) / (len(v) - 1):.2f} late_cells={sum(x > 2 for x in v)}/{len(v)}"
              + (f" ledger_rows={sum(x[1] for x in r)} landed={sum(x[2] for x in r)}" if "away" in nm and entity == SW else ""))

# -73 arm two
refused, cuts = [0], 0
real_allow = early_cutoff.allow_on
def spy(held, on, now=None):
    got = real_allow(held, on, now)
    refused[0] += bool(on and not got)
    return got
early_cutoff.allow_on = spy
SEQS = list(it.product((ON, OFF), repeat=4)) if PART == "all" else list(it.product((ON, OFF), repeat=4))[int(PART[3])::4] if PART[:3] == "cut" else []
for seq in SEQS:
    for at in range(1, 60):
        w = World(list(seq) + [ON] * 2, room=20.5, tank=47.0, every=30, phase=0, sw="on" if seq[0] == ON else "off")
        def each(w, m, at=at):
            if m == at:
                h = early_cutoff.state_for(w.c)
                n = h.count
                if h.wiring is not None and h.room:
                    w.hass.states.set(h.room, FakeState("27.0", unit="°C", last_updated=w.now))
                    w.entry_tasks = []
                    early_cutoff.on_room_event(h, h.wiring, NS(data={"new_state": w.hass.states.get(h.room), "entity_id": h.room}))
                    w.cut = h.count > n
        w.each = each; w.cut = False
        w.run(75)
        cuts += w.cut
print(f"RESULT cuts_made={cuts} count\nRESULT cut_refusals={refused[0]} count of {len(SEQS) * 59} plan-minute cells")
early_cutoff.allow_on = real_allow


def heats(unit, room, water):
    return lambda s, t: not (s[SW] == "on" and s[MO].startswith("Heating") and float(s[SP]) > (room if unit == "indoor" else water + .5))


def fixed(inp, boosts, now):
    on = STEP(inp, boosts, now)
    coord = CUR[0]
    if on and arb._plan_speaks(inp) and not boosts.active("space", now):
        i = arb._covering_step(inp, now)
        eff = arb._effective(arb.duty_switch.record_for(coord), boosts, inp, now)
        if i is not None and eff is not inp:
            return eff.plan.power_schedule[i] > 0 or eff.plan.dhw_power_schedule[i] > 0
    return on


CUR = [None]
for unit in ("flow", "return", "indoor") if PART in ("all", "closed") else ():
    for pre in ("idle", "space"):
        row = {}
        for nm, tank, hw, impl in (("closed", 47.0, HW, STEP), ("closed_at_start", 45.0, HW, STEP), ("fix", 47.0, HW, fixed), ("null_cold_tank", 41.0, HW, STEP), ("null_idle_plan", 47.0, OFF, STEP)):
            on = hot = 0.0
            for ph in (0, 10, 20):
                w = World([OFF if pre == "idle" else ON] * 2 + [hw] * 2 + [OFF] * 2, unit=unit, tank=tank, room=20.0, water=30.0, phase=ph, sw="off" if pre == "idle" else "on", rooms=[21.0] * 6)
                CUR[0], arb.step_supply = w.c, impl
                w.run(60)
                arb.step_supply = STEP
                on += 30 - w.wrong(30, 60, lambda s, t: s[SW] == "on")
                hot += w.wrong(30, 60, heats(unit, 20.0, 30.0))
            row[nm] = (round(on / 3, 1), round(hot / 3, 1), w.trace[-20][1][SP], w.trace[-20][1][MO])
        print(f"CELL closed_run unit={unit} before={pre} (on min, house-heat min of 30, sp, mode) {row}")
w = World([ON] * 2, extra={"no_cooling_circuit": True})
w.hass.states.set(MO, FakeState("unavailable", attributes={"options": ["Heating", "Cool"]}))
sent = asyncio.run(supply_hold.return_heating(w.entry, arb.state_for(w.c), w.c.arbiter_inputs(), T0))
w2 = World([ON] * 2, extra={"no_cooling_circuit": True}, mode="Cool")
sent2 = asyncio.run(supply_hold.return_heating(w2.entry, arb.state_for(w2.c), w2.c.arbiter_inputs(), T0))
print(f"RESULT write_mode_calls_on_unavailable_select={int(bool(sent))} (positive control, select reads Cool: {int(bool(sent2))})")
tail()
