#!/usr/bin/env python3
# Metric: count of blueprint contract/runtime oracle failures across all 5 blueprints (exact).
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h4_blueprints_e2e.py
# Expected: failures >= 0; perturbation drops a required event key / entity mismatch and moves count.
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 (4 vCPU container)
from __future__ import annotations

import asyncio
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tests"))

import yaml
from homeassistant.util import dt as dt_util

from harness import FakeCoordinator, FakeEntry, FakeHass
from heatpump_optimizer import (
    binary_sensor as bs_mod,
    const,
    notifier,
    sensor as sensor_mod,
    services,
    wood_fuel,
)

BLUEPRINTS_DIR = ROOT / "blueprints" / "automation"
EXPECTED_BLUEPRINTS = [
    "charge_ev_from_grid_headroom.yaml",
    "economy_mode_on_price_peak.yaml",
    "notifications.yaml",
    "notify_on_manual_plan.yaml",
    "notify_wood_cheaper_window.yaml",
]


def _load_bp(name: str):
    """Load HA blueprint YAML supporting !input tags."""
    class _Loader(yaml.SafeLoader):
        pass

    _Loader.add_constructor("!input", lambda loader, node: f"!input:{loader.construct_scalar(node)}")
    return yaml.load((BLUEPRINTS_DIR / name).read_text(encoding="utf-8"), Loader=_Loader)


def _collect_entities(module, data=None, extra_config=None):
    hass = FakeHass()
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.in", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out", **(extra_config or {})}
    entry = FakeEntry(data=cfg)
    coord = FakeCoordinator(data or {}, config=cfg)
    coord.hass = hass
    coord.entry = entry
    entry.runtime_data = coord
    added = []
    asyncio.run(module.async_setup_entry(hass, entry, added.extend))
    return added


def _run(perturb_drop_event_key=False):
    passed = []
    failures = []
    notes = []

    def check(label, ok, detail=""):
        if ok:
            passed.append(f"{label}: {detail}" if detail else label)
        else:
            failures.append(f"{label}: {detail}" if detail else label)

    actual_bps = sorted(p.name for p in BLUEPRINTS_DIR.glob("*.yaml"))
    check("blueprints.count_5", actual_bps == EXPECTED_BLUEPRINTS, str(actual_bps))

    # Build real sensor & binary_sensor entities to verify every blueprint default entity_id and attribute
    sensors = _collect_entities(sensor_mod, data={
        "manual_plan": {"expires_at": "2027-01-01T12:00:00+00:00", "released_space": [], "released_dhw": []},
    }, extra_config={const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 180.0})
    sensor_by_tk = {getattr(e, "_attr_translation_key", None): e for e in sensors}
    sensor_by_uid = {getattr(e, "_attr_unique_id", None): e for e in sensors}

    bins = _collect_entities(bs_mod, data={
        "wood_fuel": {
            "ready": True, "cheaper": True, "show_whatif": True,
            "sek_per_kwh": 0.4, "cheaper_hour_count": 2,
            "cheaper_windows": [{"start": "2027-01-01T10:00:00+00:00", "end": "2027-01-01T12:00:00+00:00"}],
            "lighting_start": "2027-01-01T09:00:00+00:00",
            "lighting_end": "2027-01-01T10:00:00+00:00",
        },
    }, extra_config={const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wtop"})
    bin_by_tk = {getattr(e, "_attr_translation_key", None): e for e in bins}

    # Verify default entity_ids from translation_keys + strings.json (entity_id = <domain>.heat_pump_optimizer_<tk>)
    # 1. charge_ev_from_grid_headroom.yaml
    bp_ev = _load_bp("charge_ev_from_grid_headroom.yaml")
    ev_def = bp_ev["blueprint"]["input"]["headroom_sensor"]["default"]
    check("ev.default_entity_matches", ev_def == "sensor.heat_pump_optimizer_cost_power_headroom" and "cost_power_headroom" in sensor_by_tk,
          f"default={ev_def} found={'cost_power_headroom' in sensor_by_tk}")
    # Check EV hysteresis logic (as encoded in blueprint lines 55-75)
    def ev_action(val, start=5.0, stop=2.0):
        # triggered if val > start or val < stop
        if val > start or val < stop:
            return "turn_on" if val > stop else "turn_off"
        return "noop"
    check("ev.hysteresis_normal", ev_action(6.0) == "turn_on" and ev_action(3.0) == "noop" and ev_action(1.5) == "turn_off")
    # Check what happens when sensor equals stop_below_kw (2.0) after falling below or when start < stop
    check("ev.inverted_thresholds_documented_warning", ev_action(3.0, start=2.0, stop=5.0) == "turn_off",
          "if start < stop, rising above start turns charger off (blueprint warns to keep stop < start)")

    # 2. economy_mode_on_price_peak.yaml
    bp_ec = _load_bp("economy_mode_on_price_peak.yaml")
    ec_def = bp_ec["blueprint"]["input"]["price_sensor"]["default"]
    check("economy.default_entity_matches", ec_def == "sensor.heat_pump_optimizer_cost_current_electricity_price" and "cost_current_electricity_price" in sensor_by_tk,
          f"default={ec_def} found={'cost_current_electricity_price' in sensor_by_tk}")
    exp_opts = list(bp_ec["blueprint"]["input"]["expensive_mode"]["selector"]["select"]["options"])
    norm_opts = list(bp_ec["blueprint"]["input"]["normal_mode"]["selector"]["select"]["options"])
    check("economy.mode_options_match_const", set(exp_opts) == set(const.OPERATION_MODES) and set(norm_opts) == set(const.OPERATION_MODES),
          f"exp={exp_opts} norm={norm_opts} const={list(const.OPERATION_MODES)}")
    # Validate service call against schema
    for m in exp_opts:
        try:
            services.SERVICE_SCHEMA_SET_MODE({"mode": m})
        except Exception as err:
            check(f"economy.schema_accepts_{m}", False, str(err))

    # 3. notify_on_manual_plan.yaml
    bp_mp = _load_bp("notify_on_manual_plan.yaml")
    mp_def = bp_mp["blueprint"]["input"]["plan_sensor"]["default"]
    sp_sensor = sensor_by_tk.get("plan_space_heating")
    sp_attrs = sp_sensor.extra_state_attributes if sp_sensor is not None else {}
    check("manual_plan.default_entity_and_attr",
          mp_def == "sensor.heat_pump_optimizer_plan_space_heating" and sp_sensor is not None and "manual_override" in sp_attrs,
          f"default={mp_def} attrs={sorted(sp_attrs.keys())}")
    # Also test old entity_id mentioned in blueprint description exists as unique_id/comment
    check("manual_plan.legacy_key_known", any("space_heating_plan" in str(u) for u in sensor_by_uid),
          "legacy space_heating_plan unique_id present")
    # Evaluate condition logic: replacing override with DIFFERENT slots but SAME expires_at!
    def mp_notifies(from_mo, to_mo):
        if to_mo is None:
            return False
        return from_mo is None or (from_mo or {}).get("expires_at") != to_mo.get("expires_at")
    check("manual_plan.release_change_suppressed", mp_notifies({"expires_at": "T1", "released_space": []}, {"expires_at": "T1", "released_space": [{"step": 1}]}) is False)
    check("manual_plan.new_expiry_notifies", mp_notifies({"expires_at": "T1"}, {"expires_at": "T2"}) is True)
    check("manual_plan.clear_suppressed", mp_notifies({"expires_at": "T1"}, None) is False)
    check("manual_plan.same_expiry_different_slots_suppressed", mp_notifies({"expires_at": "T1", "space_slots": [{"start": "a", "end": "b"}]}, {"expires_at": "T1", "space_slots": [{"start": "c", "end": "d"}]}) is True,
          "blueprint compares expires_at only (if user replaces override with same expires_at, it will not notify)")

    # 4. notifications.yaml + live Notifier end-to-end
    bp_n = _load_bp("notifications.yaml")
    bp_events = [t["event_type"] for t in bp_n["trigger"]]
    if perturb_drop_event_key:
        ev_map = {k: v for k, v in notifier.EVENT_DATA.items() if k != notifier.EVENT_PLAN_STALE}
    else:
        ev_map = dict(notifier.EVENT_DATA)
    check("notifications.event_types_exact_match", set(bp_events) == set(ev_map.keys()), f"bp={bp_events} code={list(ev_map.keys())}")
    # Check every data.<key> referenced in blueprint text exists in EVENT_DATA[event]
    bp_raw = (BLUEPRINTS_DIR / "notifications.yaml").read_text(encoding="utf-8")
    for ch in bp_n["action"][1]["choose"]:
        cond0 = ch["conditions"][0]
        m = re.search(r"heatpump_optimizer_[a-z_]+", cond0)
        ev_name = m.group(0)
        msg_block = json.dumps(ch["sequence"][0]["data"])
        used_keys = set(re.findall(r"\bdata\.([a-z_]+)", msg_block))
        known_keys = set(ev_map.get(ev_name, ()))
        missing = sorted(used_keys - known_keys)
        check(f"notifications.{ev_name}.keys_exist", not missing, f"used={sorted(used_keys)} missing={missing}")

    # Drive real Notifier end-to-end: adoption, receipt, comfort, input_stale, plan_stale, manual_plan_released, restart
    hass_n = FakeHass()
    fired = []
    class _Bus:
        def async_fire(self, ev, data):
            fired.append((ev, data))
    hass_n.bus = _Bus()
    pending_tasks = []
    def spawn(coro):
        pending_tasks.append(coro)
    n1 = notifier.Notifier(hass_n, "entry_n", spawn)
    asyncio.run(n1.async_load())
    base_payload = {
        "insight": {"monthly_report": {"month": "2026-11", "total_sek": 1200.5}},
        "savings_months": [{"month": "2026-11", "savings_sek": 250.0, "savings_pct": 17.2, "saving_wood_cost": "estimated"}],
        "currency": "SEK",
        "wood_fuel": {"show_whatif": True},
        "min_temperature": 20.0,
        "horizon": {
            "t": ["2026-12-31T10:00:00+00:00", "2026-12-31T10:15:00+00:00"],
            "room": [21.0, 18.5],
            "space_reason": ["heating", "idle_fuse"],
        },
        "peak_guard_suppressing": False,
        "input_problems": [{"input": "outdoor_temp_entity", "problem": "stale", "age_minutes": None, "max_age_minutes": 60}],
        "plan_stale": True,
        "plan_age_minutes": 105.0,
        "manual_plan": {
            "expires_at": "2027-01-01T12:00:00+00:00",
            "released_space": [{"step": 2, "reason": "comfort_floor"}],
            "released_dhw": [],
        },
    }
    n1.handle(base_payload)
    for coro in pending_tasks:
        asyncio.run(coro)
    pending_tasks.clear()
    fired_types = [e for e, _ in fired]
    check("notifier.first_payload_adopts_receipt", notifier.EVENT_MONTHLY_RECEIPT not in fired_types, str(fired_types))
    check("notifier.fires_other_four_on_first_payload",
          {notifier.EVENT_COMFORT_AT_RISK, notifier.EVENT_INPUT_STALE, notifier.EVENT_PLAN_STALE, notifier.EVENT_MANUAL_PLAN_RELEASED} <= set(fired_types),
          str(fired_types))
    # Verify entry_id on every fired event
    check("notifier.all_events_have_entry_id", all(d.get("entry_id") == "entry_n" for _, d in fired), str(fired_types))

    # Restart notifier over same FakeHass storage -> unchanged payload fires NOTHING
    fired.clear()
    n2 = notifier.Notifier(hass_n, "entry_n", spawn)
    asyncio.run(n2.async_load())
    n2.handle(base_payload)
    check("notifier.restart_suppresses_standing", len(fired) == 0, str([e for e, _ in fired]))

    # New month receipt fires with saving_wood_cost='estimated'
    p2 = {**base_payload, "insight": {"monthly_report": {"month": "2026-12", "total_sek": 1400.0}},
          "savings_months": [{"month": "2026-12", "savings_sek": None, "savings_pct": None, "saving_wood_cost": "not_counted"}]}
    n2.handle(p2)
    for coro in pending_tasks:
        coro.close()
    pending_tasks.clear()
    mr = [d for e, d in fired if e == notifier.EVENT_MONTHLY_RECEIPT]
    check("notifier.new_month_fires_with_wood_cost", len(mr) == 1 and mr[0].get("saving_wood_cost") == "not_counted", str(mr))

    # PROBE A: defensive note on _comfort zip over empty space_reason (published_plan.column pads space_reason to n in solved payloads)
    fired.clear()
    n_c = notifier.Notifier(FakeHass(), "entry_c", lambda c: c.close())
    n_c._hass.bus = _Bus()
    n_c.handle({
        "min_temperature": 20.0,
        "horizon": {"t": ["2026-12-31T10:00:00+00:00"], "room": [15.0], "space_reason": []},
    })
    notes.append(f"notifier._comfort with empty space_reason fired={len(fired)} (published_plan.column pads space_reason to n in solved payloads)")

    # PROBE B: manual_plan_released re-arms on a payload missing 'manual_plan' key!
    fired.clear()
    n_m = notifier.Notifier(FakeHass(), "entry_m", lambda c: c.close())
    n_m._hass.bus = _Bus()
    mp_payload = {"manual_plan": {"expires_at": "2027-01-01T12:00:00+00:00", "released_space": [{"step": 2, "reason": "comfort_floor"}], "released_dhw": []}}
    n_m.handle(mp_payload)
    n1_count = sum(1 for e, _ in fired if e == notifier.EVENT_MANUAL_PLAN_RELEASED)
    n_m.handle({})  # payload that does not carry manual_plan signal at all!
    n_m.handle(mp_payload)
    n2_count = sum(1 for e, _ in fired if e == notifier.EVENT_MANUAL_PLAN_RELEASED)
    check("notifier.manual_plan_missing_key_does_not_rearm", n1_count == 1 and n2_count == 1,
          f"first_count={n1_count} after_absent_key_count={n2_count} (docstring: absent signal leaves state alone)")

    # PROBE C: check notifications.yaml template safety on plan_stale with age_minutes=None or monthly_receipt with total_sek=None
    notes.append("notifications.yaml:185 uses `data.age_minutes | round(0)` with no None guard; :119 uses `data.total_sek | round(0)` with no None guard")

    # 5. notify_wood_cheaper_window.yaml
    bp_w = _load_bp("notify_wood_cheaper_window.yaml")
    w_def = bp_w["blueprint"]["input"]["wood_sensor"]["default"]
    w_bin = bin_by_tk.get("wood_cheaper")
    w_attrs = w_bin.extra_state_attributes if w_bin is not None else {}
    check("wood_bp.default_entity_and_attrs",
          w_def == "binary_sensor.heat_pump_optimizer_wood_cheaper"
          and w_bin is not None
          and {"cheaper_windows", "lighting_start", "lighting_end"} <= set(w_attrs),
          f"default={w_def} attrs={sorted(w_attrs.keys())}")
    # Also verify wood_fuel_from_parts produces ISO strings with tz for cheaper_windows, lighting_start, lighting_end
    now = datetime(2026, 12, 31, 6, 0, tzinfo=timezone.utc)
    wf = wood_fuel.build_wood_fuel_view(
        {const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wtop",
         const.CONF_EXTERNAL_HEAT_ENABLED: True, const.CONF_WOOD_TYPE: "birch",
         const.CONF_WOOD_PACKING: "packed", const.CONF_WOOD_PRICE_SEK_M3: 400.0,
         const.CONF_WOOD_FURNACE_EFFICIENCY: 80.0, const.CONF_WOOD_LIGHTING_LEAD_MINUTES: 60},
        prices=[3.0, 3.0, 0.5, 0.5],
        cops=[3.0, 3.0, 3.0, 3.0],
        runs=[True, True, True, True],
        timestamps=[now + timedelta(hours=i) for i in range(4)],
        forecast_kw=[],
        local_tz=timezone.utc,
    )
    check("wood_bp.real_wood_fuel_payload",
          wf.get("cheaper") is True and len(wf.get("cheaper_windows") or []) == 1 and wf.get("lighting_start") is not None and wf.get("lighting_end") is not None,
          f"windows={wf.get('cheaper_windows')} light=({wf.get('lighting_start')}, {wf.get('lighting_end')})")
    # Check what build_wood_fuel_view produces on a day with NO cheaper windows
    wf_none = wood_fuel.build_wood_fuel_view(
        {const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wtop",
         const.CONF_EXTERNAL_HEAT_ENABLED: True, const.CONF_WOOD_TYPE: "birch",
         const.CONF_WOOD_PACKING: "packed", const.CONF_WOOD_PRICE_SEK_M3: 4000.0,
         const.CONF_WOOD_FURNACE_EFFICIENCY: 80.0},
        prices=[0.2, 0.2], cops=[4.0, 4.0], runs=[True, True],
        timestamps=[now, now + timedelta(hours=1)], forecast_kw=[], local_tz=timezone.utc,
    )
    check("wood_bp.no_cheaper_window_silent", not wf_none.get("cheaper_windows") and wf_none.get("lighting_start") is None,
          f"wf_none={ {k: wf_none.get(k) for k in ('cheaper','cheaper_windows','lighting_start','lighting_end')} }")

    # Check if Jinja2 is available (e.g. under venv-ha) to execute exact blueprint templates!
    try:
        import jinja2
        env = jinja2.Environment()
        env.filters["timestamp_custom"] = lambda ts, fmt="%H:%M": datetime.fromtimestamp(ts, timezone.utc).strftime(fmt)
        env.globals["as_timestamp"] = lambda v: datetime.fromisoformat(str(v).replace("Z", "+00:00")).timestamp() if v else None
        # Test notifications.yaml monthly_receipt template with total_sek=None
        mr_msg = bp_n["action"][1]["choose"][0]["sequence"][0]["data"]["message"]
        try:
            env.from_string(mr_msg).render(data={"total_sek": None, "currency": "SEK", "saving_sek": None, "saving_pct": None, "saving_wood_cost": None, "saving_includes_wood": False, "saving_below_meter_floor": False})
        except Exception as err:
            notes.append(f"jinja2.notifications.monthly_receipt(total_sek=None) raised {type(err).__name__}: {err}")
        ps_msg = bp_n["action"][1]["choose"][3]["sequence"][0]["data"]["message"]
        try:
            env.from_string(ps_msg).render(data={"age_minutes": None})
        except Exception as err:
            notes.append(f"jinja2.notifications.plan_stale(age_minutes=None) raised {type(err).__name__}: {err}")
    except ImportError:
        notes.append("jinja2 not in venv-ci; run template render probe in venv-ha separately")

    return passed, failures, notes


def main():
    t0 = time.thread_time()
    p0 = time.process_time()
    passed, failures, notes = _run(perturb_drop_event_key=False)
    _, pf, _ = _run(perturb_drop_event_key=True)
    dt = max(time.thread_time() - t0, 1e-9)
    dp = time.process_time() - p0
    load1 = os.getloadavg()[0]
    swapins = 0
    if Path("/proc/vmstat").exists():
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])

    for f in failures:
        print(f"FAIL: {f}")
    for n in notes:
        print(f"NOTE: {n}")
    print(f"RESULT blueprints_examined=5 count")
    print(f"RESULT checks_passed={len(passed)} count")
    print(f"RESULT failures={len(failures)} count")
    print(f"RESULT perturbed_failures={len(pf)} count")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
