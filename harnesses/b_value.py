"""D16 round 12, seat b, step 2 (VALUE): every write of 21 sites under the 14 D16 states.

Metric: per (site, state) cell, the number of service calls the site sent whose value breaks the
state's D16 row (or the entity's min/max/step); keyed on the value in the recorded service call
(hass.services.calls), never on an entity attribute. Plus per state the raw values written.
Sites: coordinator.py:3497 _disinfection_switch (switch.dis), :10588 _command_frequency (number.freq),
:7575/:7590 _command_valve_target (number.valve), circulation.py:44 _send (switch.vvc),
heat_curve.py:256/274 publish_ecl110_topics (mqtt), heat_curve.py write_displace / write_persistent /
_send holds (number.offset), off_restore.py holds (restore writes).
Oracle: plain indexing of the harness's own OptimizationResult at step k (displace_schedule,
valve_target_schedule, power_schedule, dhw_power_schedule) and a frequency map the harness seeds with
a known linear law kW(hz) = 1 + (hz-20)*4/70 (the oracle Hz is that law inverted, never recommend()).
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/b_value.py [--perturb NAME]
Expected (unedited): RESULT bad_<writer>_<state>=0 for every graded cell, except bad_{eclset,eclcmd}_observe=3,
bad_{offset,persist,vvc}_observe=1 (writers with no observe mode; ledgered not-applicable) and the cross-seat
lead RESULT lead_off_dis_left_on=1. The in-process restart arm here reuses one hass; b_reload.py is the restart/upgrade
evidence. Latch gating: RESULT gate_* lines. Sensitivity: --perturb valve_noclamp|displace_plus1|freq_noclip|credit_early|vvc_invert
each moves its writer's bad_* counts above 0.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: Linux sandbox, CPython 3.
Perturbations (in memory only): see PERTURB below.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from datetime import timedelta  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("TMPDIR", tempfile.gettempdir())
import b_rig as R  # noqa: E402
from heatpump_optimizer import freq_control, const  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402

logging.disable(logging.CRITICAL)
PERTURB = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
K = 2                      # the subject step
AT = R.T0 + timedelta(minutes=15 * K + 1)
F, P = 1.0, 5.0            # rig: min_electrical_power, max_electrical_power (asserted below)
PART = (F + P) / 2
LEG = const.REASON_LEGIONELLA if hasattr(const, "REASON_LEGIONELLA") else "legionella"

# state -> (space kW, dhw kW, displace, valve target, tank C)
ROWS = {
    "idle": (0.0, 0.0, -3.0, 18.0, 45.0),
    "min-cold-tank": (F, 0.0, 1.0, 19.0, 20.0),
    "partial": (PART, 0.0, 2.0, 20.0, 45.0),
    "full": (P, 0.0, 3.0, 31.6, 45.0),        # valve 31.6: above number.valve max 30, a range probe
    "dhw-only": (0.0, 2 * F, -1.0, 18.0, 45.0),
    "both": (PART, 2 * F, 2.0, 12.4, 45.0),   # valve 12.4: below number.valve min 15, a range probe
}
ENT = ("number.freq", "number.valve", "number.offset", "switch.vvc", "switch.dis",
       "mqtt:ecl110/displace/set", "mqtt:ecl110/command", "number.dhw_set")


def kw_at(hz):
    return 1.0 + (hz - 20.0) * 4.0 / 70.0


def seed_freq(c):
    """Evidence for every decile at its mid, on the harness's linear law."""
    for d in range(10):
        mid = 20.0 + (d + 0.5) * 7.0
        for _ in range(int(freq_control.FREQ_MIN_SAMPLES) + 1):
            c._freq_map.observe(mid, kw_at(mid), 20.0, 90.0)


def legion_plan(rows, start=R.T0):
    space, dhw, disp, valve, reasons = zip(*rows)
    n = len(rows)
    return OptimizationResult(
        power_schedule=list(space), room_temp_trajectory=[21.0] * n, slab_temp_trajectory=[21.0] * n,
        timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], prices=[1.0] * n,
        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
        optimal_setpoints=[21.5] * n, status="ok", dhw_power_schedule=list(dhw),
        displace_schedule=list(disp), valve_target_schedule=list(valve), dhw_reasons=list(reasons))


def new(extra=None, tank=45.0, duty="control", windows=None):
    hass = R.make_hass(tank=tank)
    cfg = R.config(duty=duty, windows=windows, dhw_temp_entity="sensor.tank", **(extra or {}))
    entry = R.FakeEntry(data=cfg, entry_id=f"b_{next(R.IDS)}")
    c = R.coord(hass, entry)
    seed_freq(c)
    c._mode = R.MODE_AUTO
    p = c._thermal_model.params
    assert (p.min_electrical_power, p.max_electrical_power) == (F, P), (p.min_electrical_power, p.max_electrical_power)
    apply_perturb(c)
    return hass, entry, c


def apply_perturb(c):
    from heatpump_optimizer import heat_curve
    if PERTURB == "valve_noclamp":
        # one-line edit: _valve_write_problem writes the raw target (no range clamp)
        import heatpump_optimizer.coordinator as cm

        async def raw(hass, entity_id, target):
            await hass.services.async_call("number", "set_value", {"entity_id": entity_id, "value": target})
            return None
        cm._valve_write_problem = raw
    elif PERTURB == "displace_plus1":
        if not getattr(heat_curve, "_b_p", False):
            real = heat_curve.publish_ecl110_topics

            async def plus1(hass, st, ct, q, r, d, legacy):
                return await real(hass, st, ct, q, r, d + 1, legacy)
            heat_curve.publish_ecl110_topics = plus1
            heat_curve._b_p = True
    elif PERTURB == "credit_early":
        # one-line edit: the observer credits a tank 15 K short of the cycle temperature
        from heatpump_optimizer import legionella
        legionella.CREDIT_INSTANT_MARGIN_K = 15.0
    elif PERTURB == "vvc_invert":
        from heatpump_optimizer import circulation
        if not getattr(circulation, "_b_p", False):
            real = circulation._send

            async def inv(hass, entity_id, on):
                return await real(hass, entity_id, not on)
            circulation._send = inv
            circulation._b_p = True
    elif PERTURB == "freq_noclip":
        import heatpump_optimizer.coordinator as cm
        cm.on_entity_grid = lambda hass, eid, v: v * 1.1


def plan_for(state):
    sp, dh, di, va, _t = ROWS[state]
    return R.plan([sp] * 8, [dh] * 8, [di] * 8, [va] * 8, [21.5] * 8)


async def run_cycle(c, at, tank=None, post=True, fresh=True):
    await R.cycle(c, at, post=False, fresh=fresh)
    if post:
        reader = R.InputReader(c.hass, dict(c.entry.data))
        await c._legionella.async_observe(tank, reader)
        await c._legionella.async_track_cycle(tank)


def writes(calls):
    out = {e: [] for e in ENT}
    for _d, service, data in calls:
        k = R.key(data)
        if k not in out:
            continue
        if service == "publish":
            pl = str(data["payload"])
            out[k].append(json.loads(pl) if pl.startswith("{") else float(pl))
        elif service in ("turn_on", "turn_off"):
            out[k].append(service == "turn_on")
        else:
            out[k].append(float(data.get("value", data.get("temperature"))))
    return out


async def drive(state, extra=None):
    tank = ROWS[state][4]
    hass, entry, c = new(extra, tank=tank)
    c._optimization_result = plan_for(state)
    await run_cycle(c, AT, tank)
    return c, writes(R.settle(hass))


def vvc_expect(c, at):
    from heatpump_optimizer import pump_schedule
    params = c._ctx._thermal_params
    on, _ = pump_schedule.vvc_should_run_at(at, params if params.dhw_windows_active else None,
                                            c._ctx._config.vvc_lead_minutes, [])
    return on


# ---------------------------------------------------------------- grading helpers
RES = {}
DATA = {}


def res(name, val):
    RES[name] = val
    print(f"RESULT {name}={val}")


def grade_running(state, c, w):
    """The four planned states plus dhw-only/both: one result per writer."""
    sp, dh, di, va, _t = ROWS[state]
    booked = sp + dh
    # frequency: idle books nothing -> no write; else Hz on the seeded law delivering the booked kW, the lowest decile
    fz = w["number.freq"]
    if booked == 0:
        bad = len(fz)
    else:
        need = min(90.0, 20.0 + (booked - 1.0) * 70.0 / 4.0)
        bad = 0 if len(fz) == 1 else 1
        for hz in fz:
            ok = 20.0 <= hz <= 90.0 and (kw_at(hz) + 1e-9 >= min(booked, kw_at(90)) or hz == 90.0) and hz <= need + 7.0 + 1e-9
            bad += 0 if ok else 1
    res(f"bad_freq_{state}", bad)
    # valve: plan's valve_target_schedule[k], rounded down onto the entity's step inside 15..30
    vz = w["number.valve"]
    exp = max(15.0, min(30.0, float(int(va)) if va == int(va) else va))
    badv = 0 if len(vz) == 1 else 1
    for v in vz:
        badv += 0 if (15.0 <= v <= 30.0 and v <= max(15.0, va) + 1e-9 and v >= min(30.0, va) - 1.0) else 1
    res(f"bad_valve_{state}", badv)
    # ECL direct: plan's displace_schedule[k] as an int (boost aside)
    dz = w["mqtt:ecl110/displace/set"]
    res(f"bad_eclset_{state}", sum(1 for d in dz if d != int(di)) + (0 if len(dz) == 1 else 1))
    lz = w["mqtt:ecl110/command"]
    runs = booked > 0
    res(f"bad_eclcmd_{state}", sum(1 for d in lz if d["command"]["displace"] != int(di) or d["command"]["heat_pump_on"] != runs)
        + (0 if len(lz) == 1 else 1))
    # offset entity: displace banded to +-3 K, within -10..10, step 1
    oz = w["number.offset"]
    band = float(c._ctx._config.heat_curve_offset_band_k)
    eo = max(-band, min(band, int(di)))
    res(f"bad_offset_{state}", sum(1 for o in oz if o != eo or o != round(o)) + (0 if (len(oz) == 1 or (eo == 0)) else 1))
    # vvc: the hot-water window rule (circulation follows the windows, not the plan)
    exp_vvc = vvc_expect(c, AT)
    vz2 = w["switch.vvc"]
    res(f"bad_vvc_{state}", sum(1 for x in vz2 if x != exp_vvc) + (0 if (vz2 or exp_vvc is True) else 1))
    # disinfection switch: no cycle booked -> never written
    res(f"bad_dis_{state}", len(w["switch.dis"]))
    DATA[state] = {k: v for k, v in w.items()}


async def scn_running():
    for state in ROWS:
        c, w = await drive(state)
        grade_running(state, c, w)


async def scn_persistent():
    """Kind persistent's arm (heat_curve.py:534/561/581): target = baseline 0 + displace within band 3, step 1."""
    for state in ROWS:
        c, w = await drive(state, {"heat_curve_target_kind": "persistent", "heat_curve_persistent_band_k": 3.0})
        di = ROWS[state][2]
        band = float(c._ctx._config.heat_curve_persistent_band_k)
        eo = max(-band, min(band, int(di)))
        oz = w["number.offset"]
        DATA[f"persistent/{state}"] = oz
        res(f"bad_persist_{state}", sum(1 for o in oz if o != eo) + (0 if (len(oz) == 1 or eo == 0) else 1))


async def scn_boost():
    """boost-partial: partial with a space boost live -> displace at the top of its band."""
    from heatpump_optimizer import boost
    hass, entry, c = new()
    c._optimization_result = plan_for("partial")
    R.dt_util.freeze(AT)
    boost.held_for(c).set(boost.CHANNEL_SPACE, True, AT, duration=timedelta(hours=1))
    await run_cycle(c, AT, 45.0)
    w = writes(R.settle(hass))
    DATA["boost-partial"] = w
    ecl_max = float(c._ecl110_displace_max)
    band = float(c._ctx._config.heat_curve_offset_band_k)
    res("bad_eclset_boost-partial", sum(1 for d in w["mqtt:ecl110/displace/set"] if d != int(ecl_max)) + (0 if len(w["mqtt:ecl110/displace/set"]) == 1 else 1))
    res("bad_eclcmd_boost-partial", sum(1 for d in w["mqtt:ecl110/command"] if d["command"]["displace"] != int(ecl_max) or not d["command"]["heat_pump_on"]) + (0 if len(w["mqtt:ecl110/command"]) == 1 else 1))
    res("bad_offset_boost-partial", sum(1 for o in w["number.offset"] if o != min(band, 10.0)) + (0 if len(w["number.offset"]) == 1 else 1))
    # frequency: the boost asks max power P -> 90 Hz on the seeded law
    fz = w["number.freq"]
    res("bad_freq_boost-partial", sum(1 for h in fz if h != 90.0) + (0 if len(fz) == 1 else 1))
    vz = w["number.valve"]
    res("bad_valve_boost-partial", sum(1 for v in vz if not (15 <= v <= 30 and v == 20.0)) + (0 if len(vz) == 1 else 1))
    res("bad_dis_boost-partial", len(w["switch.dis"]))
    exp_vvc = vvc_expect(c, AT)
    res("bad_vvc_boost-partial", sum(1 for x in w["switch.vvc"] if x != exp_vvc))
    # persistent arm under boost
    hass, entry, c = new({"heat_curve_target_kind": "persistent", "heat_curve_persistent_band_k": 3.0})
    c._optimization_result = plan_for("partial")
    R.dt_util.freeze(AT)
    boost.held_for(c).set(boost.CHANNEL_SPACE, True, AT, duration=timedelta(hours=1))
    await run_cycle(c, AT, 45.0)
    oz = writes(R.settle(hass))["number.offset"]
    DATA["persistent/boost-partial"] = oz
    res("bad_persist_boost-partial", sum(1 for o in oz if o != 3.0) + (0 if len(oz) == 1 else 1))


async def scn_disinfection():
    """Cycle booked at step k-1 (switch turned on), then `partial` at step k with the switch held on and the
    tank below the cycle temperature, then the tank reaching it."""
    hass, entry, c = new(tank=50.0)
    target = float(c._thermal_model.params.dhw_legionella_temp)
    rows = [(PART, 0.0, 2.0, 20.0, None)] * 8
    rows[K - 1] = (PART, 2 * F, 2.0, 20.0, LEG)
    c._optimization_result = legion_plan(rows)
    await run_cycle(c, R.T0 + timedelta(minutes=15 * (K - 1) + 1), 50.0)
    w1 = writes(R.settle(hass))
    await run_cycle(c, AT, 50.0)                           # partial, cycle held on, tank 50 < 60
    w2 = writes(R.settle(hass))
    held_on = hass.states.get("switch.dis").state
    complete_early = c._legionella.last_cycle is not None
    hass.states.get("sensor.tank").state = str(target)
    await run_cycle(c, AT + timedelta(minutes=5), target)  # the tank reaches the cycle temperature
    w3 = writes(R.settle(hass))
    complete_after = c._legionella.last_cycle is not None
    await run_cycle(c, AT + timedelta(minutes=10), target)
    w4 = writes(R.settle(hass))
    DATA["disinfection"] = {"booked_step": w1, "held_step": w2, "reached": w3, "after": w4, "held_on": held_on,
                            "complete_before_reached": complete_early, "complete_after_reached": complete_after}
    on_written = w1["switch.dis"] + w2["switch.dis"]
    res("dis_on_written", int(True in on_written))
    res("dis_held_on_below_target", int(held_on == "on"))
    res("dis_completed_before_target", int(complete_early))
    res("dis_completed_at_target", int(complete_after))
    res("dis_turned_off_after_target", int(False in (w3["switch.dis"] + w4["switch.dis"])))
    tank_writes = w1["number.dhw_set"] + w2["number.dhw_set"]
    res("dis_tank_write_max_c", max(tank_writes) if tank_writes else "none")
    res("bad_dis_disinfection", int(True not in on_written) + int(held_on != "on") + int(complete_early) + int(not complete_after))
    # other writers on the held partial step: partial's row
    res("bad_freq_disinfection", sum(1 for h in w2["number.freq"] if not (20 <= h <= 90)))
    res("bad_valve_disinfection", sum(1 for v in w1["number.valve"] + w2["number.valve"] if v != 20.0))
    res("bad_eclset_disinfection", sum(1 for d in w1["mqtt:ecl110/displace/set"] + w2["mqtt:ecl110/displace/set"] if d != 2))
    res("bad_eclcmd_disinfection", sum(1 for d in w1["mqtt:ecl110/command"] + w2["mqtt:ecl110/command"] if d["command"]["displace"] != 2))
    res("bad_offset_disinfection", sum(1 for o in w1["number.offset"] + w2["number.offset"] if o != 2))
    res("bad_vvc_disinfection", sum(1 for x in w1["switch.vvc"] + w2["switch.vvc"] if x != vvc_expect(c, AT)))
    # the switch unavailable through the booked step: no ON recorded as made; back: ON
    hass, entry, c = new(tank=50.0)
    c._optimization_result = legion_plan(rows)
    hass.states.get("switch.dis").state = "unavailable"
    await run_cycle(c, R.T0 + timedelta(minutes=15 * (K - 1) + 1), 50.0)
    wu = writes(R.settle(hass))
    owned_while = list(c._legionella.disinfect.owned)
    hass.states.get("switch.dis").state = "off"
    await run_cycle(c, R.T0 + timedelta(minutes=15 * (K - 1) + 6), 50.0)
    wb = writes(R.settle(hass))
    DATA["disinfection/unavailable"] = {"while": wu["switch.dis"], "owned_while": owned_while, "back": wb["switch.dis"]}
    res("bad_dis_unavailable_in_cycle", len(wu["switch.dis"]) + len(owned_while) + int(wb["switch.dis"] != [True]))
    # persistent arm in the same state
    hass, entry, c = new({"heat_curve_target_kind": "persistent", "heat_curve_persistent_band_k": 3.0}, tank=50.0)
    c._optimization_result = legion_plan(rows)
    await run_cycle(c, R.T0 + timedelta(minutes=15 * (K - 1) + 1), 50.0)
    oz = writes(R.settle(hass))["number.offset"]
    await run_cycle(c, AT, 50.0)
    oz += writes(R.settle(hass))["number.offset"]
    DATA["persistent/disinfection"] = oz
    res("bad_persist_disinfection", sum(1 for o in oz if o != 2.0))


async def scn_baseline():
    """Clock past the last step: every writer hands back (baseline values) or writes nothing."""
    for kind in ("offset", "persistent"):
        hass, entry, c = new({"heat_curve_target_kind": kind, "heat_curve_persistent_band_k": 3.0})
        c._optimization_result = plan_for("partial")
        await run_cycle(c, AT, 45.0)                       # written under the plan first
        R.settle(hass)
        past = R.T0 + timedelta(minutes=15 * 8 + 30)   # the plan solved at AT, its last step over: age 120 min > 90
        await run_cycle(c, past, 45.0, fresh=False)
        w = writes(R.settle(hass))
        await run_cycle(c, past + timedelta(minutes=15), 45.0, fresh=False)
        w2 = writes(R.settle(hass))
        DATA[f"baseline/{kind}"] = {"first": w, "second": w2, "action": dict(c._current_action or {}),
                                    "states": {e: hass.states.get(e).state for e in ENT}}
        base = {"number.freq": 70.0, "number.valve": 22.0, "number.offset": 0.0, "switch.vvc": True,
                "switch.dis": False, "mqtt:ecl110/displace/set": 0.0}
        for e, short in (("number.freq", "freq"), ("number.valve", "valve"), ("number.offset", "offset" if kind == "offset" else "persist"),
                         ("switch.vvc", "vvc"), ("switch.dis", "dis"), ("mqtt:ecl110/displace/set", "eclset")):
            if kind == "persistent" and short != "persist":
                continue
            vals = w[e] + w2[e]
            res(f"bad_{short}_baseline", sum(1 for v in vals if v != base[e]))
        if kind == "offset":
            res("bad_eclcmd_baseline", sum(1 for d in w["mqtt:ecl110/command"] + w2["mqtt:ecl110/command"] if d["command"]["displace"] != 0))


async def scn_restart():
    """partial, then a fresh coordinator on the same hass/entry (this release's store), partial again."""
    for kind in ("offset", "persistent"):
        hass, entry, c = new({"heat_curve_target_kind": kind, "heat_curve_persistent_band_k": 3.0})
        c._optimization_result = plan_for("partial")
        await run_cycle(c, AT, 45.0)
        R.settle(hass)
        await c.async_shutdown() if hasattr(c, "async_shutdown") else None
        c2 = R.coord(hass, entry)
        seed_freq(c2)
        c2._mode = R.MODE_AUTO
        c2._optimization_result = plan_for("partial")
        await run_cycle(c2, AT + timedelta(minutes=6), 45.0)
        w = writes(R.settle(hass))
        DATA[f"restart/{kind}"] = w
        st = {e: hass.states.get(e).state for e in ("number.freq", "number.valve", "number.offset", "switch.vvc", "switch.dis", "mqtt:ecl110/displace/set")}
        DATA[f"restart/{kind}/states"] = st
        if kind == "persistent":
            res("bad_persist_restart", sum(1 for o in w["number.offset"] if o != 2.0) + int(float(st["number.offset"]) != 2.0))
            continue
        need = 20.0 + (PART - 1.0) * 70.0 / 4.0
        res("bad_freq_restart", sum(1 for h in w["number.freq"] if not (kw_at(h) >= PART - 1e-9 and h <= need + 7)) + int(not (kw_at(float(st["number.freq"])) >= PART - 1e-9)))
        res("bad_valve_restart", sum(1 for v in w["number.valve"] if v != 20.0) + int(float(st["number.valve"]) != 20.0))
        res("bad_eclset_restart", sum(1 for d in w["mqtt:ecl110/displace/set"] if d != 2) + int(float(st["mqtt:ecl110/displace/set"]) != 2))
        res("bad_eclcmd_restart", sum(1 for d in w["mqtt:ecl110/command"] if d["command"]["displace"] != 2))
        res("bad_offset_restart", sum(1 for o in w["number.offset"] if o != 2) + int(float(st["number.offset"]) != 2))
        res("bad_vvc_restart", sum(1 for x in w["switch.vvc"] if x != vvc_expect(c2, AT)) + int((st["switch.vvc"] == "on") != vvc_expect(c2, AT)))
        res("bad_dis_restart", len(w["switch.dis"]) + int(st["switch.dis"] != "off"))


async def scn_unavailable():
    """partial with each written entity unavailable: no write to it; then back: partial's row."""
    ents = {"number.freq": "freq", "number.valve": "valve", "number.offset": "offset", "switch.vvc": "vvc", "switch.dis": "dis"}
    for kind in ("offset", "persistent"):
        hass, entry, c = new({"heat_curve_target_kind": kind, "heat_curve_persistent_band_k": 3.0, "dhw_windows": R.window(0, 3)})
        c._optimization_result = plan_for("partial")
        saved = {}
        for e in ents:
            saved[e] = hass.states.get(e).state
            hass.states.get(e).state = "unavailable"
        await run_cycle(c, AT, 45.0)
        w = writes(R.settle(hass))
        for e in ents:
            hass.states.get(e).state = saved[e]
        await run_cycle(c, AT + timedelta(minutes=6), 45.0)
        w2 = writes(R.settle(hass))
        DATA[f"unavailable/{kind}"] = {"while": w, "back": w2}
        for e, short in ents.items():
            if kind == "persistent" and e != "number.offset":
                continue
            if kind == "persistent":
                short = "persist"
            exp = {"number.freq": None, "number.valve": 20.0, "number.offset": 2.0, "switch.vvc": True, "switch.dis": None}[e]
            back_bad = 0
            if e == "number.freq":
                back_bad = sum(1 for h in w2[e] if kw_at(h) < PART - 1e-9) + int(not w2[e])
            elif e == "switch.dis":
                back_bad = len(w2[e])
            else:
                back_bad = sum(1 for v in w2[e] if v != exp) + int(not w2[e] and float(saved[e] if e != "switch.vvc" else (saved[e] == "on")) != exp)
            res(f"bad_{short}_unavailable", len(w[e]) + back_bad)


async def scn_mode(state):
    """off: partial (with the disinfection switch held) then the integration's Off; observe: partial with the
    pump duty in observe and each writer that has one in its own observe mode. Writes after the switch must
    be baseline values only, at most one per entity."""
    base = {"number.freq": 70.0, "number.valve": 22.0, "number.offset": 0.0, "switch.vvc": True,
            "switch.dis": False, "mqtt:ecl110/displace/set": 0.0}
    for kind in ("offset", "persistent"):
        extra = {"heat_curve_target_kind": kind, "heat_curve_persistent_band_k": 3.0}
        if state == "observe":
            extra.update(freq_control_mode="observe", mixing_valve_mode="smart_read", dhw_disinfection_mode="observe")
            hass, entry, c = new(extra, duty="observe")
            c._optimization_result = plan_for("partial")
            await run_cycle(c, AT, 45.0)
            w = writes(R.settle(hass))
            await run_cycle(c, AT + timedelta(minutes=6), 45.0)
            w2 = writes(R.settle(hass))
        else:
            hass, entry, c = new(extra, tank=50.0)
            rows = [(PART, 0.0, 2.0, 20.0, None)] * 8
            rows[K - 1] = (PART, 2 * F, 2.0, 20.0, LEG)
            c._optimization_result = legion_plan(rows)
            await run_cycle(c, R.T0 + timedelta(minutes=15 * (K - 1) + 1), 50.0)
            await run_cycle(c, AT, 50.0)
            pre = writes(R.settle(hass))
            DATA[f"off/{kind}/pre"] = pre
            await c.async_set_mode(R.MODE_OFF, refresh=False)
            w = writes(R.settle(hass))
            await run_cycle(c, AT + timedelta(minutes=6), 50.0)
            w2 = writes(R.settle(hass))
        if state == "off" and kind == "offset":
            # restore half (step 6, another seat): the switch the guard turned on, read after Off
            res("lead_off_dis_left_on", int(hass.states.get("switch.dis").state == "on"))
        DATA[f"{state}/{kind}"] = {"first": w, "second": w2,
                                   "states": {e: hass.states.get(e).state for e in base}}
        for e, short in (("number.freq", "freq"), ("number.valve", "valve"), ("number.offset", "offset"), ("switch.vvc", "vvc"),
                         ("switch.dis", "dis"), ("mqtt:ecl110/displace/set", "eclset"), ("mqtt:ecl110/command", "eclcmd")):
            if kind == "persistent":
                if e != "number.offset":
                    continue
                short = "persist"
            vals = w[e] + w2[e]
            if e == "mqtt:ecl110/command":
                bad = sum(1 for d in vals if d["command"]["displace"] != 0) + max(0, len(vals) - 1)
            else:
                bad = sum(1 for v in vals if v != base[e]) + max(0, len(vals) - 1)
            res(f"bad_{short}_{state}", bad)


async def scn_gates():
    """Each value-gating latch made active on a `partial` step: the write it gates is not sent, and the write
    after it clears carries partial's value. The latches read no plan field, so one state shows the gate."""
    from heatpump_optimizer import heat_curve
    from types import SimpleNamespace
    # coordinator.py:7575 valve_flow_needs_two_zone
    hass, entry, c = new({"mixing_valve_write_target_kind": "flow"})
    c._optimization_result = plan_for("partial")
    two = bool(c._ctx._thermal_params.two_zone_enabled)
    await run_cycle(c, AT, 45.0)
    w = writes(R.settle(hass))
    res("gate_7575_valve_writes_while_held", len(w["number.valve"]) if not two else "two_zone_on")
    # heat_curve.py:396 heat_curve_entity (entity states a power unit): no offset write; MQTT unaffected
    hass, entry, c = new()
    hass.states.get("number.offset").unit = "W"
    if hasattr(hass.states.get("number.offset"), "attributes"):
        hass.states.get("number.offset").attributes["unit_of_measurement"] = "W"
    c._optimization_result = plan_for("partial")
    await run_cycle(c, AT, 45.0)
    w = writes(R.settle(hass))
    res("gate_396_offset_writes_while_held", len(w["number.offset"]))
    res("gate_396_mqtt_set_value", w["mqtt:ecl110/displace/set"])
    hass.states.get("number.offset").unit = "K"
    if hasattr(hass.states.get("number.offset"), "attributes"):
        hass.states.get("number.offset").attributes["unit_of_measurement"] = "K"
    await run_cycle(c, AT + timedelta(minutes=6), 45.0)
    res("gate_396_offset_after_clear", writes(R.settle(hass))["number.offset"])
    # heat_curve.py:406 heat_curve_not_held: the entity never takes the write (the device ignores it)
    hass, entry, c = new()
    clock = [1000.0]
    real_time = heat_curve.time
    heat_curve.time = SimpleNamespace(monotonic=lambda: clock[0])
    try:
        c._optimization_result = plan_for("partial")
        sent = []
        for i in range(4):
            await run_cycle(c, AT + timedelta(minutes=i), 45.0)
            sent += writes(hass.services.calls)["number.offset"]
            hass.services.calls.clear()          # not settled: the entity keeps reading 0
            clock[0] += 100.0
        res("gate_406_offset_writes_before_giveup", len(sent))
        c._optimization_result = plan_for("full")  # the target changes: sent again
        await run_cycle(c, AT + timedelta(minutes=5), 45.0)
        res("gate_406_offset_after_target_change", writes(R.settle(hass))["number.offset"])
    finally:
        heat_curve.time = real_time
    # heat_curve.py:413 heat_curve_write_cap: the day's writes at the cap
    hass, entry, c = new()
    held = heat_curve.state_for(entry)
    cap = heat_curve.write_cap_per_day(c._ctx._config)
    import time as _t
    held.writes.extend([_t.monotonic()] * cap)
    c._optimization_result = plan_for("partial")
    await run_cycle(c, AT, 45.0)
    res("gate_413_offset_writes_at_cap", len(writes(R.settle(hass))["number.offset"]))
    held.writes.clear()
    await run_cycle(c, AT + timedelta(minutes=6), 45.0)
    res("gate_413_offset_after_clear", writes(R.settle(hass))["number.offset"])
    # heat_curve.py:534 persistent heat_curve_entity: the stored parameter reads outside its own range
    hass, entry, c = new({"heat_curve_target_kind": "persistent", "heat_curve_persistent_band_k": 3.0})
    hass.states.get("number.offset").state = "12"
    c._optimization_result = plan_for("partial")
    await run_cycle(c, AT, 45.0)
    res("gate_534_persist_writes_while_held", len(writes(R.settle(hass))["number.offset"]))
    hass.states.get("number.offset").state = "4"
    await run_cycle(c, AT + timedelta(minutes=6), 45.0)
    res("gate_534_persist_after_clear", writes(R.settle(hass))["number.offset"])


async def main():
    t0, c0 = time.process_time(), time.thread_time()
    await scn_running()
    await scn_persistent()
    await scn_boost()
    await scn_disinfection()
    await scn_baseline()
    await scn_restart()
    await scn_unavailable()
    await scn_mode("off")
    await scn_mode("observe")
    await scn_gates()
    out = os.path.join(tempfile.mkdtemp(prefix="b_value_"), "data.json")
    with open(out, "w") as fh:
        json.dump(DATA, fh, default=str, indent=1)
    print("DATA", out)
    if "--dump" in sys.argv:
        print(json.dumps(DATA, default=str, indent=1))
    pc, tc = time.process_time() - t0, time.thread_time() - c0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [ln for ln in open("/proc/vmstat") if ln.startswith("pswpin")][0].split()[1]
    except Exception:  # noqa: BLE001
        sw = "na"
    print(f"RESULT swapins={sw}")


asyncio.run(main())
