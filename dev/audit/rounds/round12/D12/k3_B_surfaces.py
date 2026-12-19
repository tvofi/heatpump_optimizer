#!/usr/bin/env python3
"""D12 k3 part B: every control surface the tree implements, alone and with companions.

Metric (one line): per surface cell, FAIL when setup + two auto cycles raise, no
space plan publishes (data["space_plan"] empty), any service call in any phase
(auto x2, comfort, boost, off, unload restore) targets an entity id or MQTT topic
the cell did not configure, or a surface the cell configured for writing
receives no write in the auto, comfort or boost phase; RESULT fail_cells counts them.
Run:      PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/k3_B_surfaces.py
          [--perturb=default_topic|space_default|drop_switch]  (in-memory only)
          [--null]  (null control: coord_all_features with every surface mapped)
Expected: fail_cells=0 (+-0) unperturbed (39 cells); default_topic (a /set topic
          invented when none is configured) -> fail_cells=34, foreign_writes=137;
          space_default (space slot re-pointed at an unconfigured entity) ->
          fail_cells=10, unreached_surfaces=10; drop_switch -> fail_cells=3;
          --null -> fail_cells=0.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux container.
Count key: the (domain, service, data) tuples recorded by
tests/harness.py:FakeServices.async_call while the real
heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data,
async_set_mode and off_restore.async_unload run; target = data["entity_id"] or
data["topic"]. Instrumented writers: heat_curve:publish_ecl110_topics,
heat_curve:publish, pump_arbiter:_write / switch_supply, coordinator:_write_supply.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402

sys.path.insert(0, "dev/audit/rounds/round12/D12")
import k3_cycle as K  # noqa: E402
from harness import FakeState  # noqa: E402
from heatpump_optimizer import heat_curve, off_restore, pump_arbiter  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402


def NUM(v, lo=-20, hi=20, step=1):
    return FakeState(str(v), attributes={"min": lo, "max": hi, "step": step, "unit_of_measurement": "°C"})


def T(v):
    return FakeState(str(v), attributes={"unit_of_measurement": "°C", "device_class": "temperature"})


OPTS = ["Heating", "DHW", "Cooling", "Heating+DHW"]
SP = {"number.sp": NUM(21, 5, 30, 0.5)}
FLOW = {"space_setpoint_entity": "number.sp", "pump_duty_mode": "control", "space_setpoint_unit": "flow"}
FLOWST = {"number.sp": NUM(35, 20, 60, 1)}
# cell: (config, states, surfaces expected to be written in the auto phase)
CELLS = {
    "switch": ({"heat_pump_switch_entity": "switch.hp"}, {"switch.hp": "on"}, {"switch.hp"}),
    "switch_climate": ({"heat_pump_switch_entity": "climate.hp"}, {"climate.hp": ("heat", {"temperature": 21})}, {"climate.hp"}),
    "switch_input_boolean": ({"heat_pump_switch_entity": "input_boolean.hp"}, {"input_boolean.hp": "off"}, {"input_boolean.hp"}),
    "ecl_set": ({"ecl110_displace_set_topic": "ecl/d/set"}, {}, {"ecl/d/set"}),
    "ecl_legacy": ({"ecl110_command_topic": "ecl/cmd"}, {}, {"ecl/cmd"}),
    "ecl_both_narrow": ({"ecl110_displace_set_topic": "ecl/d/set", "ecl110_command_topic": "ecl/cmd",
                         "ecl110_displace_min": -5, "ecl110_displace_max": 5}, {}, {"ecl/d/set", "ecl/cmd"}),
    "ecl_state_only": ({"ecl110_state_topic": "ecl/state"}, {}, set()),
    "displace_offset": ({"heat_curve_displace_entity": "number.disp"}, {"number.disp": NUM(0)}, {"number.disp"}),
    "displace_offset_input_number": ({"heat_curve_displace_entity": "input_number.disp"}, {"input_number.disp": NUM(0)}, {"input_number.disp"}),
    "displace_persistent": ({"heat_curve_displace_entity": "number.disp", "heat_curve_target_kind": "persistent"},
                            {"number.disp": NUM(30, 20, 60)}, {"number.disp"}),
    "displace_offset_range_excl_zero": ({"heat_curve_displace_entity": "number.disp"}, {"number.disp": NUM(30, 20, 60)}, set()),
    "displace_unavailable": ({"heat_curve_displace_entity": "number.disp"}, {"number.disp": "unavailable"}, set()),
    "displace_and_ecl": ({"heat_curve_displace_entity": "number.disp", "ecl110_displace_set_topic": "ecl/d/set"},
                         {"number.disp": NUM(0)}, {"number.disp", "ecl/d/set"}),
    "space_number_indoor_off": ({"space_setpoint_entity": "number.sp"}, SP, set()),
    "space_number_indoor_observe": ({"space_setpoint_entity": "number.sp", "pump_duty_mode": "observe"}, SP, set()),
    "space_number_indoor_control": ({"space_setpoint_entity": "number.sp", "pump_duty_mode": "control"}, SP, {"number.sp"}),
    "space_input_number_indoor": ({"space_setpoint_entity": "input_number.sp", "pump_duty_mode": "control"},
                                  {"input_number.sp": NUM(21, 5, 30, 0.5)}, {"input_number.sp"}),
    "space_climate_indoor": ({"space_setpoint_entity": "climate.sp", "pump_duty_mode": "control"},
                             {"climate.sp": ("heat", {"temperature": 21, "min_temp": 5, "max_temp": 30})}, {"climate.sp"}),
    "space_climate_flow": ({**FLOW, "space_setpoint_entity": "climate.sp"},
                           {"climate.sp": ("heat", {"temperature": 35, "min_temp": 20, "max_temp": 60})}, {"climate.sp"}),
    "space_flow_no_limits": (FLOW, FLOWST, {"number.sp"}),
    "space_flow_high_limit": ({**FLOW, "space_setpoint_high_limit_entity": "sensor.hi"}, {**FLOWST, "sensor.hi": T(45)}, {"number.sp"}),
    "space_flow_high_limit_unavailable": ({**FLOW, "space_setpoint_high_limit_entity": "sensor.hi"},
                                          {**FLOWST, "sensor.hi": "unavailable"}, {"number.sp"}),
    "space_flow_low_limit": ({**FLOW, "space_setpoint_low_limit_entity": "sensor.lo"}, {**FLOWST, "sensor.lo": T(30)}, {"number.sp"}),
    "space_flow_both_limits": ({**FLOW, "space_setpoint_low_limit_entity": "sensor.lo", "space_setpoint_high_limit_entity": "sensor.hi"},
                               {**FLOWST, "sensor.lo": T(30), "sensor.hi": T(45)}, {"number.sp"}),
    "space_return": ({**FLOW, "space_setpoint_unit": "return"}, {"number.sp": NUM(30, 15, 55, 1)}, {"number.sp"}),
    "space_unavailable": ({"space_setpoint_entity": "number.sp", "pump_duty_mode": "control"}, {"number.sp": "unavailable"}, set()),
    "mode_select_control": ({"heat_pump_mode_entity": "select.mode", "pump_duty_mode": "control"},
                            {"select.mode": ("Heating", {"options": OPTS})}, {"select.mode"}),
    "mode_select_off": ({"heat_pump_mode_entity": "select.mode"}, {"select.mode": ("Heating", {"options": OPTS})}, set()),
    "mode_sensor_enum_control": ({"heat_pump_mode_entity": "sensor.mode", "pump_duty_mode": "control"},
                                 {"sensor.mode": ("Heating", {"options": OPTS, "device_class": "enum"})}, set()),
    "mode_select_cooling_no_cooling_circuit": ({"heat_pump_mode_entity": "select.mode", "no_cooling_circuit": True},
                                               {"select.mode": ("Cooling", {"options": OPTS})}, {"select.mode"}),
    "mode_sensor_cooling_no_cooling_circuit": ({"heat_pump_mode_entity": "sensor.mode", "no_cooling_circuit": True},
                                               {"sensor.mode": ("Cooling", {"options": OPTS})}, set()),
    "defrost_on": ({"heat_pump_defrost_entity": "binary_sensor.df"}, {"binary_sensor.df": "on"}, set()),
    "fault_on": ({"heat_pump_fault_entity": "binary_sensor.f"}, {"binary_sensor.f": "on"}, set()),
    "online_off": ({"heat_pump_online_entity": "binary_sensor.online"}, {"binary_sensor.online": "off"}, set()),
    "capacity_limited_switch_control": ({"heat_pump_capacity_limited_entity": "switch.night", "pump_duty_mode": "control"},
                                        {"switch.night": "off"}, set()),
    "capacity_limited_binary_sensor": ({"heat_pump_capacity_limited_entity": "binary_sensor.night"}, {"binary_sensor.night": "on"}, set()),
    "backup_heater_on": ({"heat_pump_backup_heater_entity": "binary_sensor.bu"}, {"binary_sensor.bu": "on"}, set()),
    "dhw_booster_on": ({"heat_pump_dhw_booster_entity": "binary_sensor.bo"}, {"binary_sensor.bo": "on"}, set()),
    "tuya_all_unmapped_states": ({"heat_pump_mode_entity": "select.mode", "heat_pump_defrost_entity": "binary_sensor.df",
                                  "heat_pump_fault_entity": "binary_sensor.f", "heat_pump_online_entity": "binary_sensor.online",
                                  "heat_pump_capacity_limited_entity": "switch.night", "heat_pump_backup_heater_entity": "binary_sensor.bu",
                                  "heat_pump_dhw_booster_entity": "binary_sensor.bo", "pump_duty_mode": "control"}, {}, set()),
}
IGNORED_DOMAINS = {"persistent_notification", "system_log", "logbook", "recorder"}


def configured_targets(cfg):
    out = set()
    for k, v in cfg.items():
        if isinstance(v, str) and ("." in v or "/" in v) and (k.endswith("_entity") or k.endswith("_topic")):
            out.add(v)
    return out


def _target(data):
    data = data or {}
    return data.get("entity_id") or data.get("topic")


def run_cell(cfg, states):
    saved = K.cm._run_in_process
    K.cm._run_in_process = K._inline_run
    dt_util.freeze(K.FROZEN_NOW)
    phases, err, plan = {}, None, False
    hass = None
    try:
        hass, coord = K.build(cfg, states, True)
        coord.entry.runtime_data = coord  # as async_setup_entry sets it: the releases find the runtime here

        async def go():
            nonlocal plan
            calls = hass.services.calls

            def mark(name, n0):
                phases[name] = list(calls[n0:])
            await asyncio.gather(*getattr(hass, "_tasks", []))
            n0 = len(calls)
            d = None
            for _ in range(2):
                d = await coord._async_update_data()
            plan = K.plan_published(d)
            mark("auto", n0)
            for m in ("comfort", "boost", "off"):
                n0 = len(calls)
                await coord.async_set_mode(m, refresh=False)
                await coord._async_update_data()
                await coord.async_publish_current_action("manual")
                mark(m, n0)
            n0 = len(calls)
            await coord.async_set_mode("auto", refresh=False)
            await coord._async_update_data()
            await off_restore.async_unload(hass, coord.entry, K.cm._ctx_of(coord)._config, final=True)
            mark("unload", n0)
            await asyncio.gather(*getattr(hass, "_tasks", []))
        asyncio.run(go())
    except Exception as e:  # noqa: BLE001
        err = f"{type(e).__name__}: {e} | {traceback.format_exc().splitlines()[-3]}"
    finally:
        dt_util.freeze(None)
        K.cm._run_in_process = saved
    return err, plan, phases


def judge(name, cfg, states, expect):
    err, plan, phases = run_cell(cfg, states)
    allowed = configured_targets(cfg)
    foreign = sorted({(p, d, s, _target(x)) for p, cs in phases.items() for d, s, x in cs
                      if d not in IGNORED_DOMAINS and _target(x) not in allowed})
    # reached in a plan or fixed-rule phase: a plan step that is off under a
    # frost hold writes no switch in auto by design, comfort/boost still do.
    reached = {_target(x) for p in ("auto", "comfort", "boost") for _d, _s, x in phases.get(p, [])}
    unreached = sorted(expect - reached)
    fail = bool(err) or not plan or bool(foreign) or bool(unreached)
    return {"name": name, "err": err, "plan": plan, "foreign": foreign, "unreached": unreached, "fail": fail,
            "n": {p: len(c) for p, c in phases.items()},
            "auto": sorted({(d, s, _target(x)) for d, s, x in phases.get("auto", [])})}


def apply_perturbation(kind):
    """In-memory production perturbations, each a one-line seam change."""
    if kind == "default_topic":
        orig = heat_curve.publish_ecl110_topics

        async def p(hass, set_topic, command_topic, *a, **k):
            return await orig(hass, set_topic or "ecl110/displace/set", command_topic, *a, **k)
        heat_curve.publish_ecl110_topics = p
    elif kind == "space_default":
        orig_e = pump_arbiter._entities

        def e(config):
            d = orig_e(config)
            if d.get("space_setpoint"):
                d["space_setpoint"] = "number.default_space"
            return d
        pump_arbiter._entities = e
    elif kind == "drop_switch":
        async def nop(*a, **k):
            return None
        pump_arbiter.write_supply = nop


def main():
    t0, c0 = time.time(), time.process_time()
    args = sys.argv[1:]
    for a in args:
        if a.startswith("--perturb="):
            apply_perturbation(a.split("=", 1)[1])
    cells = CELLS
    if "--null" in args:
        sys.path.insert(0, "tests")
        import golden
        ref = golden.coordinator_scenarios()["coord_all_features"]
        cfg, st, exp = {}, {}, set()
        for name in ("switch", "ecl_both_narrow", "displace_offset", "space_flow_both_limits", "mode_select_control",
                     "defrost_on", "online_off", "backup_heater_on", "dhw_booster_on", "capacity_limited_binary_sensor"):
            c, s, e = CELLS[name]
            cfg.update(c)
            st.update(s)
            exp |= e
        st["binary_sensor.online"] = "on"
        cells = {"null_all_features_all_surfaces": ({**ref, **cfg}, st, exp)}
    fails = 0
    foreign_total = unreached_total = 0
    for name, (cfg, st, exp) in cells.items():
        r = judge(name, cfg, st, exp)
        fails += r["fail"]
        foreign_total += len(r["foreign"])
        unreached_total += len(r["unreached"])
        print(f"CELL {name}: fail={int(r['fail'])} err={r['err']} plan={r['plan']} calls={r['n']} "
              f"auto={r['auto']} foreign={r['foreign']} unreached={r['unreached']}")
    print(f"RESULT cells={len(cells)} count")
    print(f"RESULT fail_cells={fails} count")
    print(f"RESULT foreign_writes={foreign_total} count")
    print(f"RESULT unreached_surfaces={unreached_total} count")
    K.footer(t0, c0)


if __name__ == "__main__":
    main()
