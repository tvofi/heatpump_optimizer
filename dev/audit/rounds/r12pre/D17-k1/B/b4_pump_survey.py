"""D17-k1 B4: the Heat pump telemetry fields, each driven on a real coordinator
with the feature on and off; the non-findings of group B rest on these numbers.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b4_pump_survey.py
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox. Takes ~1-2 min.

Each RESULT is one documented effect (strings.json
options.step.entities_pump.data_description.<field>, docs/configuration.md's
Heat pump telemetry table), read from the coordinator (plan, writes, signals)
after real _async_update_data cycles (tests/cycle_lane.py's builder, _cycle.py):
  mode_dhw_only_space_kwh   plan space power sum with the mode select reading
                            "DHW (Hot Water)" (doc: cannot heat the house) -> 0; null arm "Heating" printed
  freeze_<slot>             learner_freeze_reason with the flag on (online off / fault on / defrost on)
  cop_blocked_<slot>        coordinator._cop_fold_blocked with backup heater / capacity limited on -> 1
  dhw_hyst_early_kwh        hot water planned in the first 4 h, tank 50 C, target 55, hysteresis 10 K -> 0
  dhw_hyst_f_k              hysteresis read from 18 degF -> 10.0 K
  floor_c_ret40[_hyst8]     the modulation-floor flow set-point on a 40 C return (+5 K lift; +8 K hysteresis)
  faulthold_writes_on/off   mode/set-point/heat-curve writes in 2 Control cycles, fault on 30 min, hold on/off
  nocool_writes_on/off      select_option Heating writes with the select in Cooling, option on/off
  duty_writes_<mode>        mode and set-point writes in 3 cycles under Off/Observe
  ledger_rows_after_restart duty ledger rows on a coordinator rebuilt 3 h later (Observe)
  supply_plan_delta_kwh     |plan sum| change from a supply sensor with the lift pricing off -> 0; on -> printed
  duty_entity_keeps_dhw     1 when the duty sensor reads hot_water (3 min) and the select is kept in hot water
Notes: the arbiter builds its InputReader without the HA clock (pump_arbiter._reader),
so under the frozen test clock its reads age against the wall clock; this harness
points that fallback at the frozen clock (dt_util.utcnow) -- a harness alignment,
production runs both clocks on real time.
"""
import sys
from datetime import timedelta

sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/B")
from _common import tail  # noqa: E402
from _cycle import NOW, FakeState, build, cycles  # noqa: E402

import numpy as np  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402
from heatpump_optimizer import inputs as _inp  # noqa: E402
from heatpump_optimizer import pump_arbiter as pa  # noqa: E402
from homeassistant.util import dt as dtu  # noqa: E402

_inp.InputReader._utcnow = lambda self: self._now() if callable(self._now) else dtu.utcnow()
OPTS = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]


def R(name, value):
    print(f"RESULT {name}={value}")


def plan(cfg=None, st=None, n=1):
    h, c = build(cfg, st)
    d = cycles(c, n)[-1]
    return h, c, d, c._optimization_result


def writes(h, kinds=("select_option", "set_value", "set_temperature")):
    return [(x[2].get("entity_id"), x[2].get("option", x[2].get("value")))
            for x in h.services.calls if x[1] in kinds]


# mode entity
for m in ("DHW (Hot Water)", "Heating"):
    _, _, _, r = plan({"heat_pump_mode_entity": "select.m"}, {"select.m": FakeState(m, attributes={"options": OPTS})})
    s = round(float(np.sum(r.power_schedule)), 3)
    if m == "Heating":
        print(f"# null arm: mode Heating space sum {s}")
    else:
        R("mode_dhw_only_space_kwh", s)

# pre-fill plant values reach the plan: max power, and the night-mode schedule with its fraction
_, _, _, r = plan({"heat_pump_max_power": 2.0})
R("plan_max_kw_at_max2", round(float(np.max(r.power_schedule)), 3))
h, c = build(None, None, options={"silent_mode_windows": "12:00-14:00", "silent_mode_power_fraction": 0.7})
cycles(c, 1)
r = c._optimization_result
inside = [p for t, p in zip(r.timestamps, r.power_schedule) if 12 <= t.astimezone(dtu.DEFAULT_TIME_ZONE).hour < 14]
R("plan_max_kw_in_silent_window", round(float(max(inside)), 3))
print(f"# expected 0.7 x {c._thermal_params.max_electrical_power} kW")

# freezes and COP gate
for slot, key, val in (("online", "heat_pump_online_entity", "off"), ("fault", "heat_pump_fault_entity", "on"),
                       ("defrost", "heat_pump_defrost_entity", "on")):
    _, c, d, _ = plan({key: "binary_sensor.x"}, {"binary_sensor.x": val})
    R(f"freeze_{slot}", d.get("learner_freeze_reason"))
_, c, d, _ = plan()
R("freeze_none", d.get("learner_freeze_reason"))
for slot, key in (("backup", "heat_pump_backup_heater_entity"), ("caplimit", "heat_pump_capacity_limited_entity")):
    _, c, _, _ = plan({key: "binary_sensor.x"}, {"binary_sensor.x": "on"})
    R(f"cop_blocked_{slot}", int(cm._cop_fold_blocked(c)))
_, c, _, _ = plan()
R("cop_blocked_none", int(cm._cop_fold_blocked(c)))

# hot water hysteresis
DHW = {"dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank", "dhw_setpoint": 55.0,
       "dhw_min_temperature": 45.0, "dhw_windows": "12:30-14:00, 17:00-22:00"}
for name, extra, st in (("none", {}, {}),
                        ("h10", {"dhw_hysteresis_entity": "number.h"}, {"number.h": FakeState("10", attributes={"unit_of_measurement": "K"})}),
                        ("h18F", {"dhw_hysteresis_entity": "number.h"}, {"number.h": FakeState("18", attributes={"unit_of_measurement": "°F"})})):
    _, c, _, r = plan({**DHW, **extra}, {"sensor.tank": "50.0", **st})
    early = round(float(np.sum(r.dhw_power_schedule[:16])) * 0.25, 3)
    if name == "none":
        print(f"# null arm: no hysteresis, hot water planned in 4 h {early} kWh")
    elif name == "h10":
        R("dhw_hyst_early_kwh", early)
    else:
        R("dhw_hyst_f_k", c._current_state.dhw_start_hysteresis_k)


# return temperature and space hysteresis (Control, flow set-point)
def floor(ret=None, hyst=None):
    st = {"number.flow": FakeState("40", attributes={"min": 20, "max": 60}), "switch.hp": FakeState("on")}
    cfg = {"pump_duty_mode": "control", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow",
           "heat_pump_switch_entity": "switch.hp"}
    if ret is not None:
        cfg["heat_pump_return_temp_entity"] = "sensor.ret"
        st["sensor.ret"] = FakeState(str(ret), attributes={"unit_of_measurement": "°C"})
    if hyst is not None:
        cfg["space_hysteresis_entity"] = "number.hy"
        st["number.hy"] = FakeState(str(hyst), attributes={"unit_of_measurement": "K"})
    _, c, _, _ = plan(cfg, st)
    return round(pa._map_inputs(c.arbiter_inputs(), NOW, False).floor_c, 2)


print(f"# null arm: no return sensor floor {floor()}")
R("floor_c_ret40", floor(40))
R("floor_c_ret40_hyst8", floor(40, 8))


# fault hold, Control
def control(extra=None, st_extra=None, n=2, mode_state="Heating + DHW"):
    st = {"select.m": FakeState(mode_state, attributes={"options": OPTS}, last_updated=NOW - timedelta(minutes=3)),
          "number.dhw": FakeState("48", attributes={"min": 30, "max": 65}),
          "number.flow": FakeState("40", attributes={"min": 20, "max": 60}),
          "number.hc": FakeState("0", attributes={"min": -10, "max": 10}),
          "switch.hp": FakeState("on"), "sensor.tank": "40.0", **(st_extra or {})}
    cfg = {"pump_duty_mode": "control", "heat_pump_mode_entity": "select.m", "dhw_setpoint_entity": "number.dhw",
           "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow", "heat_pump_switch_entity": "switch.hp",
           "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank", **(extra or {})}
    h, c, _, _ = plan(cfg, st, n)
    return h, c


FAULT = {"heat_pump_fault_entity": "binary_sensor.f"}
for hold in (True, False):
    h, _ = control({**FAULT, "fault_hold": hold},
                   {"binary_sensor.f": FakeState("on", last_updated=NOW - timedelta(minutes=30))})
    R(f"faulthold_writes_{'on' if hold else 'off'}", len(writes(h)))
    R(f"faulthold_switch_off_{'on' if hold else 'off'}", len(writes(h, ("turn_off",))))
for hold in (True, False):
    h, _ = plan({"pump_duty_mode": "off", "heat_curve_displace_entity": "number.hc", "heat_pump_switch_entity": "switch.hp",
                 **FAULT, "fault_hold": hold},
                {"number.hc": FakeState("0", attributes={"min": -10, "max": 10}), "switch.hp": FakeState("on"),
                 "binary_sensor.f": FakeState("on", last_updated=NOW - timedelta(minutes=30))}, n=2)[:2]
    R(f"faulthold_heatcurve_writes_{'on' if hold else 'off'}", len(writes(h)))

# no cooling circuit (Off duty, the default)
for opt in (True, False):
    h, _ = plan({"heat_pump_mode_entity": "select.m", "no_cooling_circuit": opt, "heat_pump_switch_entity": "switch.hp"},
                {"select.m": FakeState("Cooling", attributes={"options": OPTS}), "switch.hp": FakeState("off")})[:2]
    R(f"nocool_writes_{'on' if opt else 'off'}", len([w for w in writes(h, ("select_option",)) if w[1] == "Heating"]))

# duty modes
for mode in ("off", "observe"):
    h, _ = control({"pump_duty_mode": mode}, n=3)
    R(f"duty_writes_{mode}", len(writes(h)))
h, c = build({"pump_duty_mode": "observe", "heat_pump_mode_entity": "select.m", "power_entity": "sensor.p",
              "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank"},
             {"select.m": FakeState("Heating + DHW", attributes={"options": OPTS}), "sensor.tank": "40.0",
              "sensor.p": FakeState("2.0", attributes={"unit_of_measurement": "kW"})}, entry_id="d17b4-ledger")
cycles(c, 6)
before = len(pa.state_for(c).log)
h2, c2 = build({"pump_duty_mode": "observe", "heat_pump_mode_entity": "select.m", "power_entity": "sensor.p",
                "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank"},
               {"select.m": FakeState("Heating + DHW", attributes={"options": OPTS}), "sensor.tank": "40.0",
                "sensor.p": FakeState("2.0", attributes={"unit_of_measurement": "kW"})}, entry_id="d17b4-ledger")
cycles(c2, 1, now=NOW + timedelta(hours=3))
print(f"# ledger rows before restart {before}")
R("ledger_rows_after_restart", len(pa.state_for(c2).log))


# supply temperature: recorded only unless the lift is priced
def supply(sensor, lift, n=12):
    st = {"sensor.p": FakeState("2.0", attributes={"unit_of_measurement": "kW"}), "switch.hp": FakeState("on")}
    cfg = {"power_entity": "sensor.p", "heat_pump_switch_entity": "switch.hp"}
    if sensor:
        cfg["heat_pump_supply_temp_entity"] = "sensor.sup"
    if lift:
        cfg["flow_curve_cop_enabled"] = True
    h, c = build(cfg, st)
    for i in range(n):
        at = NOW + timedelta(minutes=30 * i)
        if sensor:
            h.states.set("sensor.sup", FakeState("50.0", attributes={"unit_of_measurement": "°C"}, last_updated=at))
        h.states.set("sensor.p", FakeState("2.0", attributes={"unit_of_measurement": "kW"}, last_updated=at))
        cycles(c, 1, now=at)
    return float(np.sum(c._optimization_result.power_schedule)), c._flow_bias.bias_k


base, _ = supply(False, False)
with_sensor, bias = supply(True, False)
base_l, _ = supply(False, True)
with_l, _ = supply(True, True)
print(f"# learned supply bias {bias:.2f} K")
R("supply_plan_delta_kwh", round(abs(with_sensor - base), 3))
print(f"# with the lift priced: delta {abs(with_l - base_l):.3f} kWh")

# duty entity: a pump-started charge is kept
for state in ("hot_water", None):
    extra = {"mode_leg_dhw_min_minutes": 10}
    st = {}
    if state:
        extra["heat_pump_duty_entity"] = "sensor.duty"
        st["sensor.duty"] = FakeState(state, last_updated=NOW - timedelta(minutes=3))
    h, _ = control(extra, st, n=1, mode_state="DHW (Hot Water)")
    modes = [w[1] for w in writes(h, ("select_option",))]
    if state:
        R("duty_entity_keeps_dhw", int(bool(modes) and modes[0] == "DHW (Hot Water)" or not modes))
    else:
        print(f"# null arm: no duty entity, mode writes {modes}")
tail()
