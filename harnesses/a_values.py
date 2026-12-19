#!/usr/bin/env python3
"""D16 round 12, sub-seat a: Method step 2 (VALUE) over the coord_all_features write rig.

Metric: per D16 state, the count of the state's row predicates (D16.md state table) that the
  commands which reached ``hass.services.async_call`` (and the settled entity states after the
  pass) violate; plus every set-point/select write checked against the entity's min/max/step or
  options. ``RESULT <state>_<arm>_violations=<n> count`` (0 = held), ``RESULT <state>_<arm>_value_<slot>``
  the settled reading graded. Key: the values the production seam delivers to async_call.
Oracle: plain indexing into this harness's own OptimizationResult (power_schedule,
  dhw_power_schedule, optimal_setpoints) and its own config (entity ranges, dhw_setpoint,
  dhw_legionella_temperature, max_temperature); nothing from pump_arbiter's step selection.
  Water set-point: strictly above the do-not-heat value (the entity minimum 25 = FLOW_GATE_C,
  both inputs of this rig) and non-decreasing in booked kW (min-cold-tank f <= partial <= full).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/a_values.py [--p2 | --doc-only] [--split-tol] [--k=N] [--states=a,b]
  --p2 applies the brief's perturbation P2 in memory: the arbiter docstring's "space only" row and
  pump_arbiter._mode_for edited together so a house-only step writes Heating + DHW (the tank allowed).
Expected: unedited, every RESULT *_violations=0 except where a finding is reported; under --p2,
  partial/full/min-cold-tank/boost-partial (flow and indoor) violations >= 1.
  --split-tol (finding a-01's perturbation): duty_legs.SPLIT_MIN_MINUTES less 1e-9, so a heating leg of
  exactly 5 min is not "under" it by float noise; both_*_k2_house_selected moves 0 -> 1.
  --k=1 is that finding's null control: the same isolated both step one index earlier splits unedited.
  upgrade: the previous tag (v10.4.21, $D16A_PREV_TAG) is extracted with git archive under $TMPDIR and run
  in a subprocess (--dump-store) to write the store; this release then loads it.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: the audit sandbox (Linux, x86_64).
Plant: f = 1.0 kW (duty_floor_kw, solve_band min), P = 4.0 kW (solve_band max) -> P >= 3f.
Step k = 2 of 8 15-minute steps; clock = timestamps[k] + 2 min. optimal_setpoints vary by 0.5 per step.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import itertools  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from datetime import timedelta  # noqa: E402
from unittest import mock  # noqa: E402

ROOT = os.environ.get("D16A_ROOT", ".")  # the upgrade arm's old-tag tree (extracted under $TMPDIR)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, os.path.join(ROOT, "custom_components"))
import harness  # noqa: E402,F401  (path setup and stubs)
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import boost, pump_arbiter, pump_mode  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402
import golden  # noqa: E402  (after the package: it puts the cwd's relative paths first)

P2 = "--p2" in sys.argv
DOC_ONLY = "--doc-only" in sys.argv  # P2's null control: the docstring row edited alone
SPLIT_TOL = "--split-tol" in sys.argv  # finding perturbation: duty_legs.SPLIT_MIN_MINUTES compared with a 1e-9 tolerance
ONLY = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--states=")), None)
T0 = dt_util.as_utc(__import__("datetime").datetime(2026, 1, 10, 6, 0, tzinfo=dt_util.DEFAULT_TIME_ZONE))
N = 8
K = int(next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--k=")), "2"))
F_KW, P_KW = 1.0, 4.0
SETPOINTS = [20.0 + 0.5 * i for i in range(N)]  # optimal_setpoints: index k = 21.0
DHW_CFG, LEG_C, MAX_T = 50.0, 60.0, 23.0
GATE = 25.0  # the water entity's minimum (FLOW_GATE_C as well): the do-not-heat value
OPTS = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]
RANGES = {"number.water_set": (25, 63, 1.0), "number.room_set": (5, 30, 0.5), "number.dhw_set": (40, 70, 1.0),
          "number.freq": (20, 90, 1.0), "number.valve": (15, 30, 1.0), "number.offset": (-10, 10, 1.0)}
IDS = itertools.count()

STATES = ["idle", "min-cold-tank", "partial", "full", "dhw-only", "both", "boost-partial", "disinfection",
          "baseline", "restart", "upgrade", "unavailable", "observe", "off"]
PARTIAL = (F_KW + P_KW) / 2  # 2.5 kW
BOOKED = {  # state -> (space kW, hot-water kW) at step k: the D16.md table
    "idle": (0.0, 0.0), "min-cold-tank": (F_KW, 0.0), "partial": (PARTIAL, 0.0), "full": (P_KW, 0.0),
    "dhw-only": (0.0, 2 * F_KW), "both": (PARTIAL, 2 * F_KW), "boost-partial": (PARTIAL, 0.0),
    "disinfection": (PARTIAL, 0.0), "baseline": (PARTIAL, 0.0), "restart": (PARTIAL, 0.0),
    "upgrade": (PARTIAL, 0.0), "unavailable": (PARTIAL, 0.0), "observe": (PARTIAL, 0.0), "off": (PARTIAL, 0.0),
}


def plan_for(state):
    space, dhw = BOOKED[state]
    # ``both``: one both step at k between idle steps. A run of both steps is merged onto hot water by the
    # minimum mode legs (duty_legs._with_minimums R2, the rule the planner prices through
    # duty_legs.availability), so only an isolated step states the row "hot water first, then the house".
    only = (lambda v: [v if i == K else 0.0 for i in range(N)]) if state == "both" else (lambda v: [v] * N)
    return OptimizationResult(
        power_schedule=only(space), room_temp_trajectory=list(SETPOINTS), slab_temp_trajectory=[21.0] * N,
        timestamps=[T0 + timedelta(minutes=15 * i) for i in range(N)], prices=[1.0] * N,
        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
        optimal_setpoints=list(SETPOINTS), status="ok", dhw_power_schedule=only(dhw),
        duty_floor_kw=F_KW, solve_band={"planned_min_kw": F_KW, "planned_max_kw": P_KW},
    )


def config(arm, duty="control"):
    space_ent = "number.room_set" if arm == "indoor" else "number.water_set"
    cfg = {
        **golden.coordinator_scenarios()["coord_all_features"],
        "dhw_setpoint": DHW_CFG, "dhw_legionella_temperature": LEG_C, "max_temperature": MAX_T,
        "dhw_min_temperature": 45.0, "dhw_temp_entity": "sensor.tank",
        "pump_duty_mode": duty,
        "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
        "space_setpoint_entity": space_ent, "space_setpoint_unit": "indoor" if arm == "indoor" else "flow",
        "heat_pump_switch_entity": "switch.hp",
        "compressor_freq_entity": "number.freq", "freq_control_mode": "control",
        "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve",
        "vvc_pump_entity": "switch.vvc", "heat_curve_displace_entity": "number.offset",
        "ecl110_displace_set_topic": "ecl110/displace/set", "ecl110_command_topic": "ecl110/command",
        "dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control",
        "dhw_windows": "08:00-09:00",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "frost_hold": False,
    }
    if arm == "cooling":
        cfg["no_cooling_circuit"] = True
    return cfg


def states(arm, tank_c):
    mode0 = "Cooling" if arm == "cooling" else "Heating + DHW"
    out = {
        "select.pump_mode": FakeState(mode0, attributes={"options": list(OPTS)}),
        "switch.hp": FakeState("on"), "switch.vvc": FakeState("on"), "switch.dis": FakeState("off"),
        "mqtt:ecl110/displace/set": FakeState("0"), "mqtt:ecl110/command": FakeState("0"),
        "sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("-5.0", unit="°C"),
        "sensor.tank": FakeState(str(tank_c), unit="°C"),
    }
    base = {"number.water_set": "45", "number.room_set": "20", "number.dhw_set": "50", "number.freq": "70",
            "number.valve": "22", "number.offset": "0"}
    for ent, (lo, hi, step) in RANGES.items():
        attrs = {"min": lo, "max": hi, "step": step}
        out[ent] = FakeState(base[ent], unit="K" if ent == "number.offset" else None, attributes=attrs) \
            if ent == "number.offset" else FakeState(base[ent], attributes=attrs)
    return out


def key(data):
    data = data or {}
    return data.get("entity_id") or (f"mqtt:{data['topic']}" if "topic" in data else None)


def settle(hass, log, minute):
    """Apply every recorded call to the state machine, as the device would; append to ``log``."""
    for _dom, service, data in list(hass.services.calls):
        data = data or {}
        ent = key(data)
        log.append((minute, service, ent, data))
        st = hass.states.get(ent) if isinstance(ent, str) else None
        if st is None or service == "publish":
            continue
        if service == "select_option":
            st.state = str(data["option"])
        elif service in ("set_value", "set_temperature"):
            v = data.get("value", data.get("temperature"))
            st.state = str(int(v) if float(v).is_integer() else v)
        elif service in ("turn_on", "turn_off"):
            st.state = "on" if service == "turn_on" else "off"
    hass.services.calls.clear()


def make(arm, state, hass=None, entry=None):
    tank = 20.0 if state == "min-cold-tank" else 50.0
    hass = hass or FakeHass(states(arm, tank))
    duty = {"observe": "observe", "off": "off"}.get(state, "control")
    eid = f"d16a_upgrade_{arm}" if state == "upgrade" else f"d16a_{next(IDS)}"
    entry = entry or FakeEntry(data=config(arm, duty), entry_id=eid)
    real = hass.services.async_call

    async def device(domain, service, data=None, **kw):
        out = await real(domain, service, data, **kw)
        if (data or {}).get("entity_id") == "switch.dis" and service in ("turn_on", "turn_off"):
            hass.states.get("switch.dis").state = "on" if service == "turn_on" else "off"
        return out
    if not getattr(hass.services.async_call, "_d16a", False):
        device._d16a = True
        hass.services.async_call = device
    c = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = c
    c._freq_map.recommend = lambda *_a, **_k: 45.0
    c._freq_last_write = None
    return hass, entry, c


async def cycle(c, at, cut=True):
    dt_util.freeze(at)
    c._last_optimization = at
    if cut:
        c._cut_action()
    await c._apply_action()
    await c.async_publish_current_action(reason="scheduled_update")
    await c._command_frequency()
    await c._command_valve_target()
    await c._async_drive_pumps()


def step_at(k, minute):
    return T0 + timedelta(minutes=15 * k + minute)


async def drive(arm, state):
    """Run the state; return (log of (minute, service, entity, data), settled readings, coord, extra)."""
    log, extra = [], {}
    hass, entry, c = make(arm, state)
    c._mode = MODE_AUTO
    c._optimization_result = plan_for(state)
    if state == "boost-partial":
        dt_util.freeze(step_at(K, 1))
        await boost.set_channel(c, boost.CHANNEL_SPACE, True, refresh=False)
    if state == "baseline":
        await cycle(c, step_at(N, 5))
        settle(hass, log, 0)
        await cycle(c, step_at(N, 6))
        settle(hass, log, 1)
    elif state == "unavailable":
        space_ent = "number.room_set" if arm == "indoor" else "number.water_set"
        hass.states.get(space_ent).state = "unavailable"
        await cycle(c, step_at(K, 2))
        settle(hass, log, 2)
        extra["calls_while_unavailable"] = sum(1 for _m, _s, e, _d in log if e == space_ent)
        extra["recorded_while_unavailable"] = int("space_setpoint" in pump_arbiter.state_for(c).written)
        hass.states.get(space_ent).state = "45" if arm != "indoor" else "20"
        await cycle(c, step_at(K, 3))
        settle(hass, log, 3)
    elif state == "upgrade":
        # The previous tag's package ran ``partial`` on this entry id and wrote the store (dump_old);
        # load that store and the entity readings it left, then this release runs ``partial``.
        snap = UPGRADE_SNAP.get(arm)
        if snap is None:
            extra["upgrade_reached"] = 0
        else:
            from homeassistant.helpers import storage as _st
            _st._DISK.update(snap["disk"])
            _st._VERSIONS.update({k: int(v) for k, v in snap["versions"].items()})
            for ent, val in snap["read"].items():
                hass.states.get(ent).state = val
            hass, entry, c = make(arm, state, hass=hass, entry=entry)
            c._mode = MODE_AUTO
            c._optimization_result = plan_for(state)
            await cycle(c, step_at(K, 4))
            settle(hass, log, 4)
            extra["upgrade_reached"] = 1
    elif state == "restart":
        await cycle(c, step_at(K, 2))
        settle(hass, log, 2)
        await pump_arbiter.release(c)
        settle(hass, log, 2)
        _h, _e, c = make(arm, state, hass=hass, entry=entry)
        c._mode = MODE_AUTO
        c._optimization_result = plan_for(state)
        await cycle(c, step_at(K, 4))
        settle(hass, log, 4)
    elif state == "disinfection":
        await cycle(c, step_at(K, 2))
        await c._legionella.disinfect.turn_on(dhw_blocked=False)
        settle(hass, log, 2)
        await cycle(c, step_at(K, 3))
        settle(hass, log, 3)
    elif state == "both":
        await cycle(c, step_at(K, 0) + timedelta(seconds=30))
        settle(hass, log, 0)
        for m in range(1, 15):
            dt_util.freeze(step_at(K, m))
            await pump_arbiter.apply(c)
            settle(hass, log, m)
    else:
        await cycle(c, step_at(K, 2))
        settle(hass, log, 2)
        await cycle(c, step_at(K, 3))
        settle(hass, log, 3)
    read = {e: hass.states.get(e).state for e in ("select.pump_mode", "number.dhw_set", "number.water_set",
                                                    "number.room_set", "switch.hp")}
    dt_util.freeze(None)
    return log, read, c, extra


def on_grid(ent, v):
    lo, hi, step = RANGES[ent]
    v = float(v)
    return lo - 1e-9 <= v <= hi + 1e-9 and abs((v - lo) / step - round((v - lo) / step)) < 1e-6


def grade(arm, state, log, read, extra, ref):
    """The state's row as predicates; returns the list of violated predicate names."""
    bad = []
    space_ent = "number.room_set" if arm == "indoor" else "number.water_set"
    # Every value within entity min/max/step or options (all states).
    for _m, service, ent, data in log:
        if service == "select_option" and data.get("option") not in OPTS:
            bad.append(f"option_not_offered:{data.get('option')}")
        if service in ("set_value", "set_temperature") and ent in RANGES:
            if not on_grid(ent, data.get("value", data.get("temperature"))):
                bad.append(f"off_grid:{ent}={data.get('value')}")
    selects = [d["option"] for _m, s, e, d in log if s == "select_option" and e == "select.pump_mode"]
    sp_writes = [float(d["value"]) for _m, s, e, d in log if e == space_ent and s == "set_value"]
    dhw_writes = [float(d["value"]) for _m, s, e, d in log if e == "number.dhw_set" and s == "set_value"]
    supply_on = [1 for _m, s, e, d in log if e == "switch.hp" and s == "turn_on"]
    tank_modes = {"DHW (Hot Water)", "Heating + DHW", "Cooling + DHW"}
    if arm == "cooling":
        return bad  # the cooling return arm grades the write_mode value only (options, a heating mode)
    if state == "idle":
        if selects:
            bad.append("idle_mode_written")
        if supply_on:
            bad.append("idle_supply_on")
        if arm == "flow" and any(v > GATE for v in sp_writes):
            bad.append("idle_space_above_gate")
        if any(v > DHW_CFG for v in dhw_writes):
            bad.append("idle_dhw_above_configured")
    rowp = {"min-cold-tank", "partial", "full", "restart", "upgrade", "unavailable"}
    if state in rowp | {"boost-partial"}:
        if any(o in tank_modes for o in selects) or read["select.pump_mode"] in tank_modes:
            bad.append("tank_asked_to_charge(mode)")
        if any(v > DHW_CFG for v in dhw_writes):
            bad.append("tank_asked_to_charge(dhw_set)")
    if state in rowp:
        if arm == "indoor":
            want = SETPOINTS[K]
            if float(read[space_ent]) != want or any(v != want for v in sp_writes):
                bad.append(f"indoor_ne_optimal_setpoints[k]={want}:read={read[space_ent]}")
        else:
            if not float(read[space_ent]) > GATE:
                bad.append(f"water_not_above_gate:{read[space_ent]}")
    if state == "full" and arm == "flow" and ref.get("partial") is not None:
        if float(read[space_ent]) < ref["partial"]:
            bad.append("water_falls_as_kw_rises(full<partial)")
    if state == "partial" and arm == "flow" and ref.get("min-cold-tank") is not None:
        if float(read[space_ent]) < ref["min-cold-tank"]:
            bad.append("water_falls_as_kw_rises(partial<min)")
    if state in ("restart", "upgrade", "unavailable") and ref.get("partial_read") is not None:
        for e in ("select.pump_mode", "number.dhw_set", space_ent):
            if read[e] != ref["partial_read"][e]:
                bad.append(f"{state}_ne_partial_row:{e}={read[e]}vs{ref['partial_read'][e]}")
    if state == "unavailable":
        if extra.get("calls_while_unavailable") or extra.get("recorded_while_unavailable"):
            bad.append("write_recorded_while_unavailable")
    if state == "dhw-only":
        if any(o != "DHW (Hot Water)" for o in selects) or read["select.pump_mode"] != "DHW (Hot Water)":
            bad.append(f"house_circuit_allowed(mode={read['select.pump_mode']})")
        if float(read["number.dhw_set"]) != DHW_CFG:
            bad.append(f"tank_set_ne_configured:{read['number.dhw_set']}")
    if state == "both":
        order = [o for i, o in enumerate(selects) if i == 0 or selects[i - 1] != o]
        if order[:2] != ["DHW (Hot Water)", "Heating"]:
            bad.append(f"both_order:{order}")
        print(f"RESULT both_{arm}_k{K}_house_selected={int('Heating' in order)} bool")
    if state == "boost-partial":
        if arm == "indoor":
            if float(read[space_ent]) != MAX_T:
                bad.append(f"boost_indoor_not_top:{read[space_ent]}")
        elif float(read[space_ent]) != RANGES[space_ent][1]:
            # top of band: the entity's own maximum (flow_heat_c left at its default caps nothing)
            bad.append(f"boost_water_not_top:{read[space_ent]}vs_max={RANGES[space_ent][1]}")
    if state == "disinfection":
        if float(read["number.dhw_set"]) != LEG_C or (dhw_writes and max(dhw_writes) != LEG_C):
            bad.append(f"disinfection_tank_not_target:{read['number.dhw_set']}")
    if state == "baseline":
        if read["select.pump_mode"] != "Heating + DHW":
            bad.append(f"baseline_mode:{read['select.pump_mode']}")
        if float(read["number.dhw_set"]) != DHW_CFG:
            bad.append(f"baseline_dhw:{read['number.dhw_set']}")
        if arm == "flow" and not float(read[space_ent]) > GATE:
            bad.append("baseline_house_not_allowed")
    if state in ("observe", "off"):
        arb = {"select.pump_mode", "number.dhw_set", space_ent}
        if any(e in arb for _m, _s, e, _d in log):
            bad.append("write_under_" + state)
    return bad


def p2_mode_for(orig):
    """P2: a house-only step served as Heating + DHW (the tank allowed), with the docstring row to match."""
    def edited(inp, duty):
        if pump_arbiter._disinfecting(inp, duty) == "space":
            return pump_mode.MODE_HEAT_DHW
        return orig(inp, duty)
    return edited


UPGRADE_SNAP = {}


async def dump_old(arm):
    """Run ``partial`` under whatever package ROOT holds; return the store and the settled readings."""
    from homeassistant.helpers import storage as _st
    log = []
    hass, entry, c = make(arm, "upgrade")
    c._mode = MODE_AUTO
    c._optimization_result = plan_for("upgrade")
    await cycle(c, step_at(K, 2))
    settle(hass, log, 2)
    await cycle(c, step_at(K, 3))
    settle(hass, log, 3)
    await pump_arbiter.release(c)
    settle(hass, log, 3)
    dt_util.freeze(None)
    ents = [e for e in hass.states._states] if hasattr(hass.states, "_states") else list(RANGES) + [
        "select.pump_mode", "switch.hp", "switch.vvc", "switch.dis"]
    read = {e: hass.states.get(e).state for e in ents if hass.states.get(e) is not None}
    import heatpump_optimizer as _pkg
    return {"disk": dict(_st._DISK), "versions": dict(_st._VERSIONS), "read": read, "pkg": _pkg.__file__}


def prepare_upgrade():
    """Extract the previous tag's package under $TMPDIR and run ``partial`` with it in a subprocess."""
    import json
    import subprocess
    import tempfile
    tag = os.environ.get("D16A_PREV_TAG", "v10.4.21")
    root = tempfile.mkdtemp(prefix="d16a_upgrade_")
    try:
        arch = subprocess.run(["git", "archive", tag, "custom_components", "tests/hastub", "tests/harness.py",
                               "tests/golden.py", "tests/golden"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", root], input=arch, check=True)
    except Exception as err:  # noqa: BLE001
        print(f"# upgrade: cannot read {tag}: {err}")
        return tag, None
    out = {}
    for arm in ("flow", "indoor", "cooling"):
        dump = os.path.join(root, f"store_{arm}.json")
        env = dict(os.environ, D16A_ROOT=root, PYTHONPATH=os.path.join(root, "tests", "hastub"))
        r = subprocess.run([sys.executable, __file__, "--dump-store", arm, dump], env=env, capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(dump):
            print(f"# upgrade {arm}: old-tag run failed: {r.stderr[-400:]}")
            continue
        with open(dump) as fh:
            out[arm] = json.load(fh)
    return tag, out


def main():
    if "--dump-store" in sys.argv:
        import json
        i = sys.argv.index("--dump-store")
        arm, path = sys.argv[i + 1], sys.argv[i + 2]
        snap = asyncio.run(dump_old(arm))
        with open(path, "w") as fh:
            json.dump(snap, fh)
        return
    tag, snaps = prepare_upgrade() if ONLY is None or "upgrade" in ONLY else ("skipped", {})
    UPGRADE_SNAP.update(snaps or {})
    for arm, snap in UPGRADE_SNAP.items():
        print(f"# upgrade {arm}: old package {snap.get('pkg')}, store keys {sorted(snap['disk'])[:6]}")
    print(f"RESULT upgrade_prev_tag_arms={len(UPGRADE_SNAP)} count  # {tag}")
    t_cpu0, t_thr0 = time.process_time(), time.thread_time()
    patches = []
    if P2 or DOC_ONLY:
        doc = pump_arbiter.__doc__.replace(
            "space only     Heating, if offered  configured, or   suitable",
            "space only     Heating + DHW        configured       suitable")
        assert doc != pump_arbiter.__doc__
        patches = [mock.patch.object(pump_arbiter, "__doc__", doc)]
        if P2:
            patches.append(mock.patch.object(pump_arbiter, "_mode_for", p2_mode_for(pump_arbiter._mode_for)))
    if SPLIT_TOL:
        from heatpump_optimizer import duty_legs
        patches.append(mock.patch.object(duty_legs, "SPLIT_MIN_MINUTES", duty_legs.SPLIT_MIN_MINUTES - 1e-9))
    for p in patches:
        p.start()
    total = 0
    results = {}
    order = ["min-cold-tank", "partial", "full"] + [s for s in STATES if s not in ("min-cold-tank", "partial", "full")]
    for arm in ("flow", "indoor", "cooling"):
        ref = {}
        for state in order:
            if ONLY is not None and state not in ONLY and state not in ("min-cold-tank", "partial", "full"):
                continue
            if state == "upgrade" and arm not in UPGRADE_SNAP:
                print(f"RESULT {state}_{arm}_reached=0 bool  # not_reached: previous tag's run gave no store")
                continue
            log, read, c, extra = asyncio.run(drive(arm, state))
            space_ent = "number.room_set" if arm == "indoor" else "number.water_set"
            if state in ("min-cold-tank", "partial", "full"):
                ref[state] = float(read[space_ent])
            if state == "partial":
                ref["partial_read"] = dict(read)
            bad = grade(arm, state, log, read, extra, ref)
            results[(arm, state)] = (bad, log, read)
            total += len(bad)
            ents = {}
            for _m, s, e, d in log:
                ents.setdefault(e, []).append(d.get("option", d.get("value", s)))
            print(f"# {state:14s} {arm:7s} read={read} writes={ents} extra={extra}")
            if bad:
                print(f"#   VIOLATIONS: {bad}")
            print(f"RESULT {state}_{arm}_violations={len(bad)} count")
            print(f"RESULT {state}_{arm}_value_space={read[space_ent]} C")
            print(f"RESULT {state}_{arm}_value_dhw={read['number.dhw_set']} C")
            print(f"RESULT {state}_{arm}_value_mode={read['select.pump_mode'].replace(' ', '_')} option")
            print(f"RESULT {state}_{arm}_value_supply={read['switch.hp']} state")
            if arm == "cooling":
                wm = [d.get("option") for _m, s, e, d in log if s == "select_option"]
                print(f"RESULT {state}_cooling_write_mode_options={'|'.join(map(str, wm)) or 'none'} option")
    # Finding a-01's breadth: an isolated both step (space (f+P)/2, hot water 2f) at every index of a 96-step
    # horizon, under the entry's default minimum legs (10/10 min); how many indices serve it whole hot water
    # (no heating leg) by duty_legs.plan_legs, the legs pump_arbiter._share serves.
    from heatpump_optimizer import duty_legs
    from heatpump_optimizer.entry_config import EntryConfig
    rule = duty_legs.entry_rule(duty_legs.DEFAULT_RULE, EntryConfig.from_mapping(config("flow")), 0, False)
    whole = 0
    for i in range(96):
        sp, dh = [0.0] * 96, [0.0] * 96
        sp[i], dh[i] = PARTIAL, 2 * F_KW
        whole += len(duty_legs.plan_legs(sp, dh, F_KW, rule)[i]) == 1
    print(f"RESULT both_isolated_whole_dhw_indices={whole} count  # of 96, rule heat_min={rule.heat_min} dhw_min={rule.dhw_min}")
    for p in patches:
        p.stop()
    print(f"RESULT total_violations={total} count")
    print(f"RESULT p2_applied={int(P2)} bool")
    cpu, thr = time.process_time() - t_cpu0, time.thread_time() - t_thr0
    print(f"RESULT thread_factor={cpu / thr if thr else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        swp = next(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin"))
    except Exception:  # noqa: BLE001
        swp = -1
    print(f"RESULT swapins={swp}")


if __name__ == "__main__":
    main()
