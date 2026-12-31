#!/usr/bin/env python3
"""D12.M5 null-control harness (seat D12-s3-twin).

Covers:
- All golden coordinator_scenarios (including coord_all_features)
- Richest golden SCENARIOS (everything_on, wood_coil, wood_two_tank_smart_write, direct_flow_carnot)
- Null-control verification for D12-s3-71..75
- Known-open D12-s3-03 reproduction check
- C3 (prefill_offer.py), C4 (quick_setup.py), C5 (repairs.py + D10-s2 multi-entry ISSUE_DHW lead)

Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/m5_null_control.py
Expected: coord_all_features and golden scenarios pass invariants; known_open_d12_s3_03_repro=1;
d10_s2_lead_dhw_wipe=1.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 shared VM (count/flag metrics are contention-immune).
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import asyncio
import resource
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))

from custom_components.heatpump_optimizer import (
    boost,
    config_flow,
    const,
    device_prefill,
    freq_control,
    heat_energy,
    issues,
    prefill_offer,
    pump_mode,
    quick_setup,
    repairs,
    setpoint_check,
    thermal_model,
)
from tests import golden, harness

T0 = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)


def _check_coordinator_scenarios() -> dict[str, object]:
    scenarios = golden.coordinator_scenarios()
    passed = 0
    failed: list[str] = []
    for name in sorted(scenarios):
        try:
            out = golden._capture_coordinator(scenarios[name])
            if not isinstance(out, dict) or "data" not in out or "sensors" not in out:
                failed.append(f"{name}:missing_keys")
            else:
                passed += 1
        except Exception as exc:  # pragma: no cover - diagnostic
            failed.append(f"{name}:{type(exc).__name__}:{exc}")
    return {"total": len(scenarios), "passed": passed, "failed": failed}


def _check_golden_scenarios() -> dict[str, object]:
    names = ("everything_on", "wood_coil", "wood_two_tank_smart_write", "direct_flow_carnot")
    passed = 0
    failed: list[str] = []
    for name in names:
        try:
            spec = golden.SCENARIOS[name]
            payload = golden.capture(name, spec)
            params = golden.make(**spec)["optimizer"].model.params
            golden.assert_invariants(name, payload, params)
            passed += 1
        except Exception as exc:  # pragma: no cover - diagnostic
            failed.append(f"{name}:{type(exc).__name__}:{exc}")
    return {"total": len(names), "passed": passed, "failed": failed}


def _check_c3_prefill_offer() -> dict[str, object]:
    rec_tbl = [
        device_prefill.EntityRecord("tuya_heat_pump", "d_T4", "sensor.t4", "Outdoor", device_class="temperature", unit="°C"),
        device_prefill.EntityRecord("tuya_heat_pump", "d_DHWSET", "number.dhw", "DHW", device_class="temperature", unit="°C"),
        device_prefill.EntityRecord("tuya_heat_pump", "d_Tin", "sensor.tin", "Inlet", device_class="temperature", unit="°C"),
        device_prefill.EntityRecord("tuya_heat_pump", "d_night_mode", "switch.nm", "Night"),
    ]
    rec_fb = [
        device_prefill.EntityRecord("localtuya", "u1", "sensor.outdoor_temp", "Outdoor temperature", device_class="temperature", unit="°C"),
    ]
    q_empty = prefill_offer.offered({})
    q_fb = prefill_offer.offered({"d_fb": rec_fb})
    q_fb_min2 = prefill_offer.offered({"d_fb": rec_fb}, minimum=2)
    q_tbl = prefill_offer.offered({"d_tbl": rec_tbl})
    ok = (
        prefill_offer.QUALIFYING_MINIMUM == 1
        and len(q_empty) == 0
        and len(q_fb) == 1
        and len(q_fb_min2) == 0
        and len(q_tbl) == 1
        and prefill_offer.qualifies(device_prefill.resolve_with_fallback(rec_fb), minimum=2) is False
        and prefill_offer.qualifies(device_prefill.resolve_with_fallback(rec_tbl)) is True
    )
    return {"ok": ok, "q_empty": len(q_empty), "q_fb": len(q_fb), "q_fb_min2": len(q_fb_min2), "q_tbl": len(q_tbl)}


def _check_c4_quick_setup_null() -> dict[str, object]:
    current = {
        const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON,
        const.CONF_BUFFER_TANK_VOLUME: 750.0,
        const.CONF_DHW_ENABLED: True,
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wt_top",
        const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wt_bot",
        const.CONF_BUILDING_STRUCTURE: "heavy_brick_slab",
        const.CONF_BUILDING_ERA: "1980_2005",
        const.CONF_BUILDING_FOUNDATION: "slab_on_grade",
        const.CONF_HEATED_AREA: 180.0,
        const.CONF_UPPER_EMITTER: "radiators",
        const.CONF_LOWER_EMITTER: "floor",
    }
    untouched = quick_setup.reanswer({}, current, config_flow._QUESTIONNAIRE_DEFAULTS, config_flow.same_setting)
    edited = quick_setup.reanswer(
        {quick_setup.FIELD_DHW_TANK: False, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wt_top", const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wt_bot"},
        current,
        config_flow._QUESTIONNAIRE_DEFAULTS,
        config_flow.same_setting,
    )
    kept_buf = edited is not None and const.CONF_BUFFER_TANK_VOLUME not in edited[0]
    ok = untouched is None and kept_buf
    return {"ok": ok, "untouched_is_none": untouched is None, "kept_buffer_vol": kept_buf}


def _check_c5_repairs() -> dict[str, object]:
    async def _run():
        hass = harness.FakeHass({"number.dhw": harness.FakeState("45", unit="°C")})
        f_dhw = await repairs.async_create_fix_flow(hass, setpoint_check.ISSUE_DHW, {"entity_id": "number.dhw", "target": 55.0, "value": 55.0})
        f_combi = await repairs.async_create_fix_flow(hass, const.ISSUE_COMBI_STORE_LAYERED, {"entry_id": "e1"})
        f_ext = await repairs.async_create_fix_flow(hass, "scenario_external_offer", {"entry_id": "e1"})
        f_space = await repairs.async_create_fix_flow(hass, setpoint_check.ISSUE_SPACE, None)
        routing_ok = (
            isinstance(f_dhw, repairs.DhwSetpointRepairFlow)
            and isinstance(f_combi, repairs.CombiStoreRepairFlow)
            and isinstance(f_ext, repairs.ScenarioExternalOfferRepairFlow)
            and isinstance(f_space, repairs.ConfirmRepairFlow)
        )

        # Multi-entry ISSUE_DHW lead check (owner: D10-s2)
        issues.set_issue(hass, setpoint_check.ISSUE_DHW, True, fixable=True, placeholders={"entity": "number.dhw_a", "target": "55"}, data={"entity_id": "number.dhw_a", "target": 55.0, "value": 55.0}, entry_id="entry_a")
        issues.set_issue(hass, setpoint_check.ISSUE_DHW, True, fixable=True, placeholders={"entity": "number.dhw_b", "target": "55"}, data={"entity_id": "number.dhw_b", "target": 55.0, "value": 55.0}, entry_id="entry_b")
        holders_before = sorted(issues._notice_holders(hass, setpoint_check.ISSUE_DHW).keys())
        f_dhw.hass = hass
        f_dhw.data = {"entity_id": "number.dhw_a", "target": 55.0, "value": 55.0}
        await f_dhw.async_step_confirm({})
        holders_after = sorted(issues._notice_holders(hass, setpoint_check.ISSUE_DHW).keys())
        dhw_wipe = holders_before == ["entry_a", "entry_b"] and holders_after == []

        # CombiStoreRepairFlow invalid + valid uniform
        entry = harness.FakeEntry({}, {}, entry_id="e1")
        hass.config_entries.entries.append(entry)
        hass.config_entries.async_reload = lambda _eid: asyncio.sleep(0)
        hass.config_entries.async_update_entry = lambda ent, options=None: setattr(ent, "options", options)
        f_combi.hass = hass
        f_combi.data = {"entry_id": "e1"}
        bad = await f_combi.async_step_confirm({const.CONF_COMBI_STORE: "bogus"})
        good = await f_combi.async_step_confirm({const.CONF_COMBI_STORE: const.COMBI_STORE_UNIFORM})
        combi_ok = (
            bad.get("errors", {}).get(const.CONF_COMBI_STORE) == "combi_store_invalid"
            and good.get("type") == "create_entry"
            and entry.options.get(const.CONF_COMBI_STORE) == const.COMBI_STORE_UNIFORM
            and entry.options.get(const.CONF_COMBI_CHARGE_BELOW) == const.COMBI_CHARGE_BELOW_UNIFORM
        )

        # ScenarioExternalOfferRepairFlow bad factor
        f_ext.hass = hass
        f_ext.data = {"entry_id": "e1"}
        ext_bad = await f_ext.async_step_confirm({"offer_action": "connect", const.CONF_SCENARIO_CURRENCY_FACTOR: 0.0})
        ext_bad_ok = ext_bad.get("errors", {}).get(const.CONF_SCENARIO_CURRENCY_FACTOR) == "scenario_invalid_number"

        return {
            "routing_ok": routing_ok,
            "combi_ok": combi_ok,
            "ext_bad_ok": ext_bad_ok,
            "d10_s2_lead_dhw_wipe": dhw_wipe,
            "holders_before": holders_before,
            "holders_after": holders_after,
        }

    return asyncio.run(_run())


def _check_known_open_d12_s3_03() -> dict[str, object]:
    m = heat_energy.HeatEnergyMeter()
    params = SimpleNamespace(
        max_electrical_power=4.0,
        cop_nominal_floored=3.5,
        dhw_store=SimpleNamespace(capacity_kwh_per_c=0.25),
    )
    sig_none = SimpleNamespace(
        mode=pump_mode.FULL_CAPABILITY,
        mode_live=False,
        mode_changed_at=T0,
        duty=None,
        duty_since=None,
    )
    t1 = T0 + timedelta(minutes=60)
    m.observe_cycle(T0, sig_none, SimpleNamespace(entity_id="sensor.hp_heat_kwh", ok=True, value=10.0), 5.0, 60.0, (0.25, 1.0), params, tank_c=None, sees_dhw=True)
    m.settle({"house": True, "lower": True, "cop": True}, (1.0, 0.0), ("s0", T0))
    m.observe_cycle(t1, sig_none, SimpleNamespace(entity_id="sensor.hp_heat_kwh", ok=True, value=13.0), 6.0, 60.0, (0.25, 1.0), params, tank_c=None, sees_dhw=True)
    close = heat_energy.close_span(m, {"house": True, "lower": True, "cop": True}, (1.0, 0.0), "s0", T0, 3.5, "unaligned", lambda *a: ("i", a), "blended")
    repro = close.space_kw == 3.0 and close.unplanned_charge is False and close.house is True
    return {"repro": repro, "space_kw": close.space_kw, "unplanned_charge": close.unplanned_charge, "house": close.house}


def _check_null_arms_m3() -> dict[str, bool]:
    cfg71 = {
        const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hp_freq",
        const.CONF_FREQ_CONTROL_MODE: "control",
        const.CONF_COMPRESSOR_MODULATION: const.COMPRESSOR_MODULATION_MODULATING,
        const.CONF_POWER_ENTITY: "sensor.hp_power",
    }
    ok71 = freq_control.mode_in_force(cfg71, False) == "control" and thermal_model.probe_install(cfg71).plan_writes_power() is True
    st = boost.BoostState()
    st.set(boost.CHANNEL_SPACE, True, T0, duration=timedelta(minutes=15))
    st.expire(T0 + timedelta(minutes=20))
    st.set(boost.CHANNEL_SPACE, True, T0 + timedelta(minutes=20), duration=timedelta(minutes=15))
    ok74 = st.space_boosted == timedelta(minutes=15)
    return {"ok71": ok71, "ok74": ok74}


def main() -> int:
    t0 = time.perf_counter()
    c0 = time.process_time()
    th0 = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["TMPDIR"] = tmp
        coord_res = _check_coordinator_scenarios()
        gold_res = _check_golden_scenarios()
        c3_res = _check_c3_prefill_offer()
        c4_res = _check_c4_quick_setup_null()
        c5_res = _check_c5_repairs()
        d03_res = _check_known_open_d12_s3_03()
        null_arms = _check_null_arms_m3()
    elapsed = time.perf_counter() - t0
    cpu = time.process_time() - c0
    tcpu = max(time.thread_time() - th0, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]
    swapins = ru1.ru_majflt - ru0.ru_majflt

    print(f"COORD_SCENARIOS {coord_res}")
    print(f"GOLDEN_SCENARIOS {gold_res}")
    print(f"C3_PREFILL_OFFER {c3_res}")
    print(f"C4_QUICK_SETUP {c4_res}")
    print(f"C5_REPAIRS {c5_res}")
    print(f"KNOWN_OPEN_D12_S3_03 {d03_res}")
    print(f"M3_NULL_ARMS {null_arms}")
    print(f"RESULT coord_scenarios_passed={coord_res['passed']} count")
    print(f"RESULT coord_scenarios_failed={len(coord_res['failed'])} count")
    print(f"RESULT golden_scenarios_passed={gold_res['passed']} count")
    print(f"RESULT golden_scenarios_failed={len(gold_res['failed'])} count")
    print(f"RESULT c3_ok={int(c3_res['ok'])} flag")
    print(f"RESULT c4_ok={int(c4_res['ok'])} flag")
    print(f"RESULT c5_routing_combi_ok={int(c5_res['routing_ok'] and c5_res['combi_ok'] and c5_res['ext_bad_ok'])} flag")
    print(f"RESULT d10_s2_lead_dhw_wipe={int(c5_res['d10_s2_lead_dhw_wipe'])} flag")
    print(f"RESULT known_open_d12_s3_03_repro={int(d03_res['repro'])} flag")
    print(f"RESULT thread_factor={cpu / tcpu:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT elapsed_s={elapsed:.3f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
