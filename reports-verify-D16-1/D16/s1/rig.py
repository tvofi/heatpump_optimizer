"""Shared rig of the D16-s1 harnesses: the REAL coordinator over tests/harness.FakeHass, a hand-built plan
that is the oracle (arrays indexed directly; nothing imported from pump_arbiter's selectors).
Not a harness by itself."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, itertools, sys, tempfile, time
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
for _p in ("tests", "custom_components"):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from harness import FakeEntry, FakeHass, FakeState, Results  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
import solve_state  # noqa: E402,F401  (setters for the pipeline's read-only names)
from heatpump_optimizer import pump_arbiter  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

T0 = datetime(2026, 1, 10, 6, 0, tzinfo=timezone.utc)
FLOOR, PMAX = 1.0, 4.0
KW = {"idle": (0.0, 0.0), "min-cold-tank": (FLOOR, 0.0), "partial": ((FLOOR + PMAX) / 2, 0.0), "full": (PMAX, 0.0),
      "dhw-only": (0.0, 2 * FLOOR), "both": ((FLOOR + PMAX) / 2, 2 * FLOOR)}
TUYA = ("Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW")
MODBUS = ("Off", "Cool + DHW", "Heat + DHW")
SPLIT = ("Heating", "DHW (Hot Water)")
SETPOINTS = (20.5, 21.0, 21.5, 20.0, 21.0, 22.0, 20.5, 21.0)
N = len(SETPOINTS)
_ids = itertools.count()


def plan(state, k=2, steps=1):
    """k-1 idle, k the state under test, k+1 another state; optimal_setpoints distinct per step."""
    rows = [(0.0, 0.0)] * N
    rows[k:k + steps] = [KW[state]] * steps
    return SimpleNamespace(
        timestamps=[T0 + timedelta(minutes=15 * i) for i in range(N)],
        power_schedule=[r[0] for r in rows], dhw_power_schedule=[r[1] for r in rows],
        optimal_setpoints=[SETPOINTS[i] if r[0] else 20.0 for i, r in enumerate(rows)], room_temp_trajectory=[20.8] * N, duty_floor_kw=FLOOR,
        solve_band={"planned_min_kw": FLOOR, "planned_max_kw": PMAX})


def coordinator(state, *, options=TUYA, mode="Heating + DHW", unit="flow", switch=None, duty="control", tank=45.0, room=20.8,
                water_max=60, water_reads="35", dhw_reads="50", dhw_min=20, outdoor=0, plan_obj=None, entry_id=None, extra=None, space="number.water"):
    states = {"sensor.indoor": FakeState(str(room), unit="°C"), "sensor.outdoor": FakeState(str(outdoor), unit="°C"),
              "sensor.tank": FakeState(str(tank), unit="°C"),
              "select.mode": FakeState(mode, attributes={"options": list(options)}),
              "number.dhw": FakeState(dhw_reads, attributes={"min": dhw_min, "max": 65, "step": 1}, unit="°C")}
    lo_hi = {"min": 10, "max": 30, "step": 0.5} if unit == "indoor" else {"min": 20, "max": water_max, "step": 0.5}
    states["number.water"] = FakeState("20" if unit == "indoor" else water_reads, attributes=lo_hi, unit="°C")
    cfg = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", "dhw_temp_entity": "sensor.tank",
           "dhw_enabled": True, "dhw_setpoint": 50.0, "heat_pump_max_power": PMAX, "heat_pump_min_power": FLOOR,
           "pump_duty_mode": duty, "heat_pump_mode_entity": "select.mode", "dhw_setpoint_entity": "number.dhw",
           "space_setpoint_entity": space, "space_setpoint_unit": unit, "staleness_watchdog_enabled": False,
           "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0, **(extra or {})}
    if switch is not None:
        states["switch.hp"] = FakeState(switch, last_updated=T0 - timedelta(hours=3))
        states["switch.hp"].last_changed = T0 - timedelta(hours=3)
        cfg["heat_pump_switch_entity"] = "switch.hp"
    hass = FakeHass(states)
    entry = FakeEntry(data=cfg, entry_id=entry_id or f"d16s1_{next(_ids)}")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._mode = "auto"
    coord._optimization_result = plan_obj or plan(state)
    coord._plan_is_stale = lambda *a, **k: False
    coord._current_action = {"mode": "eco", "heat_pump_on": state != "idle", "displace_value": 0.0}
    return coord


async def _pass(coord, now):
    dt_util.freeze(now)
    await coord._update_current_state()
    await pump_arbiter.apply(coord, now)


def run(coord, now):
    """One real arbitration pass at ``now``; returns the calls it made as (entity, value)."""
    n = len(coord.hass.services.calls)
    asyncio.run(_pass(coord, now))
    return writes(coord, n)


def writes(coord, since=0):
    out = []
    for _d, _s, data in coord.hass.services.calls[since:]:
        out.append((data.get("entity_id"), data.get("option", data.get("value", _s))))
    return out


def settle(coord, sent):
    """The entities show what was written, attributes kept."""
    for ent, val in sent:
        if ent and ent.split(".")[0] in ("number", "select"):
            coord.hass.states.get(ent).state = str(val)


def at(k, offset_min=7):
    return T0 + timedelta(minutes=15 * k + offset_min)


def readings(coord):
    s = lambda e: coord.hass.states.get(e).state
    return s("select.mode"), float(s("number.dhw")), float(s("number.water"))


def allowed(option):
    """(house, tank) an operating-mode option serves, from its words alone."""
    text = option.lower()
    return "heat" in text, "dhw" in text


def grade(coord, state, k, sent, *, unit, boost=False, offset=7):
    """Violations of the brief's row for ``state``: a list of names. Reads the entities as they stand."""
    mode, dhw, space = readings(coord)
    tank, room = (float(coord.hass.states.get(e).state) for e in ("sensor.tank", "sensor.indoor"))
    house_ok, tank_ok = allowed(mode)
    gate = {"flow": 25.0, "return": 20.0}.get(unit)
    asks_tank = tank_ok and dhw > tank
    asks_house = house_ok and (space > room if unit == "indoor" else space > gate)
    p, bad = coord._optimization_result, []
    if state == "idle":
        bad += ["mode-written"] * any(e == "select.mode" for e, _v in sent) + ["asks-tank"] * asks_tank + ["asks-house"] * asks_house
    elif state in ("partial", "full", "min-cold-tank") or (state == "both" and offset >= 10):
        bad += ["asks-tank"] * asks_tank + ["house-refused"] * (not house_ok)
        if unit == "indoor":
            bad += ["not-plan-setpoint"] * (not boost and space != p.optimal_setpoints[k])
        else:
            bad += ["water-at-gate"] * (space <= gate)
    elif state == "dhw-only" or state == "both":
        bad += ["asks-house"] * asks_house + ["tank-refused"] * (not tank_ok) + ["tank-setpoint"] * (dhw != 50.0)
    elif state == "baseline":
        bad += ["house-refused"] * (not house_ok) + ["tank-refused"] * (not tank_ok) + ["tank-setpoint"] * (dhw != 50.0)
    for ent, v in sent:
        a = coord.hass.states.get(ent).attributes if ent else {}
        if "step" in a and (not a["min"] <= v <= a["max"] or abs(v / a["step"] - round(v / a["step"])) > 1e-6):
            bad.append("off-grid")
    return bad


def footer(cpu0, th0):
    print(f"RESULT thread_factor={(time.process_time()-cpu0)/max(1e-9, time.thread_time()-th0):.2f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = next(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin"))
    except Exception:
        sw = 0
    print(f"RESULT swapins={sw} count")
