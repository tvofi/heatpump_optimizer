#!/usr/bin/env python3
# Metric: per-finding baseline and single-symbol-perturbation counts for D17-s3-71..D17-s3-76 (exact).
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h6_finding_probes.py
# Expected: baseline reports nonzero defect counts for each of the 6 findings; each targeted perturbation moves its own finding count down/to_zero.
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 (4 vCPU container)
from __future__ import annotations

import asyncio
import os
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import voluptuous as vol
import yaml

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

REPO = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "custom_components"))
sys.path.insert(0, str(REPO / "tests"))
sys.path.insert(0, str(REPO / "tests" / "hastub"))

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import SupportsResponse
from homeassistant.exceptions import ServiceValidationError

from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import boost, const, notifier, services
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.thermal_learning import ThermalLearning

try:
    from jinja2 import Environment as JinjaEnv
except ImportError:
    JinjaEnv = None


class _BlueprintLoader(yaml.SafeLoader):
    pass


_BlueprintLoader.add_constructor("!input", lambda loader, node: f"!input {loader.construct_scalar(node)}")


class _RecSvc:
    def __init__(self):
        self.handlers = {}
        self.schemas = {}

    def async_register(self, domain, name, handler, schema=None, supports_response=SupportsResponse.NONE):
        self.handlers[name] = handler
        self.schemas[name] = schema

    async def async_call(self, domain, service, service_data=None, blocking=False, **kwargs):
        return None


def _call(rec: _RecSvc, name: str, data: dict):
    validated = rec.schemas[name](data) if rec.schemas[name] is not None else data
    call = SimpleNamespace(domain=const.DOMAIN, service=name, data=validated, context=SimpleNamespace(user_id=None))
    return asyncio.run(rec.handlers[name](call))


def _make_single(extra_data=None, extra_options=None, states=None, eid="e1"):
    hass = FakeHass()
    rec = _RecSvc()
    hass.services = rec
    services.async_register_services(hass)
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("6.0"))
    for k, v in (states or {}).items():
        hass.states.set(k, v)
    data = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TANK_VOLUME: 180.0,
        const.CONF_DHW_SCHEDULE_ENABLED: False,
        const.CONF_DHW_SETPOINT: 55.0,
        const.CONF_DHW_MIN_TEMP: 45.0,
        const.CONF_TWO_ZONE_MODE: "auto",
    }
    data.update(extra_data or {})
    entry = FakeEntry(data=data, options=dict(extra_options or {}), entry_id=eid)
    entry.state = ConfigEntryState.LOADED
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    hass.config_entries.entries.append(entry)
    asyncio.run(boost.restore_session(coord, coord._adopt_away_override, coord.effective_config, lambda _: (None, {})))
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return hass, entry, coord, rec


def _probe_f71(perturbed: bool) -> tuple[int, str]:
    """D17-s3-71: boost._dhw_floor checks unmeasured default dhw_temperature=45.0 without reading_ok."""
    orig = boost._dhw_floor

    def _guarded_dhw_floor(coord, snap, now, resume=False):
        reading_ok = (coord.data or {}).get("reading_ok") or {}
        if not reading_ok.get("dhw_temperature", False):
            if snap.disinfecting:
                return boost.RELEASE_DISINFECTION
            if not getattr(snap, "cycle_refused", False) and boost._due_inside_horizon(coord):
                return boost.RELEASE_LEGIONELLA
            return None
        return orig(coord, snap, now, resume=resume)

    def run_case(extra: dict, states: dict) -> bool:
        _hass, _entry, coord, rec = _make_single(extra_data=extra, states=states)
        base_act = {"power": 1.0, "power_normalized": 0.4, "heat_pump_on": True, "mode": "heating", "dhw_power": 0.5, "dhw_heating_active": True}
        with mock.patch.object(boost, "_dhw_floor", _guarded_dhw_floor if perturbed else orig):
            boost.adopt_plan(coord, dict(base_act))
            _call(rec, "set_boost", {"channel": "all", "block": True, "duration": 120, "entry_id": "e1"})
            boost.apply(coord, boost.BoostOverlay(max_power=4.0, max_temp=24.0, ecl_max=10.0, ecl_min=-10.0))
            act = coord._current_action
            held = boost.held_for(coord)
            return bool(act.get("heat_pump_on", True)) or ("dhw" in held.held_off)

    no_sensor = run_case({}, {})
    unavail = run_case(
        {const.CONF_DHW_TEMP_ENTITY: "sensor.dhw_tank"},
        {"sensor.dhw_tank": FakeState("unavailable")},
    )
    return int(no_sensor) + int(unavail), f"no_sensor_still_on={no_sensor} unavail_still_on={unavail}"


def _probe_f72(perturbed: bool) -> tuple[int, str]:
    """D17-s3-72: services._refuse_house_fields_on_two_zones checks pre-call config."""
    _hass, entry, coord, rec = _make_single()
    orig = services._refuse_house_fields_on_two_zones

    def _post_call_guard(targets, params):
        field = next((k for k in services.SINGLE_ZONE_HOUSE_FIELDS if params.get(k) is not None), None)
        if field is None:
            return
        for _eid, c in targets:
            if services.two_zone_from_config({**c.effective_config, **params}):
                raise ServiceValidationError(f"{field} rejected under post-call two-zone config")

    was_2z = services.two_zone_from_config(coord.effective_config)
    try:
        with mock.patch.object(services, "_refuse_house_fields_on_two_zones", _post_call_guard if perturbed else orig):
            _call(rec, "set_thermal_parameters", {
                "entry_id": "e1",
                "house_thermal_mass": 15.0,
                "upper_floor_thermal_mass": 8.0,
            })
        now_2z = services.two_zone_from_config({**entry.data, **entry.options})
        accepted = int((not was_2z) and now_2z and const.CONF_HOUSE_THERMAL_MASS in entry.options and const.CONF_UPPER_FLOOR_THERMAL_MASS in entry.options)
        return accepted, f"was_2z={was_2z} now_2z={now_2z} wrote_both={bool(accepted)}"
    except ServiceValidationError as err:
        return 0, f"refused={err}"


def _extract_vol_bounds(schema: vol.Schema, key: str) -> tuple[float | None, float | None]:
    for k, v in schema.schema.items():
        if str(k) == key:
            lo = hi = None
            validators = v.validators if hasattr(v, "validators") else (v,)
            for sub in validators:
                if hasattr(sub, "validators"):
                    for leaf in sub.validators:
                        if isinstance(leaf, vol.Range):
                            lo, hi = leaf.min, leaf.max
                elif isinstance(sub, vol.Range):
                    lo, hi = sub.min, sub.max
            return lo, hi
    return None, None


def _probe_f73(perturbed: bool) -> tuple[int, str]:
    """D17-s3-73: services.yaml selector bounds drift from services.py schemas."""
    yaml_data = yaml.safe_load((REPO / "custom_components" / "heatpump_optimizer" / "services.yaml").read_text(encoding="utf-8"))
    checks = [
        ("set_thermal_parameters", "buffer_cooling_rate", services.SERVICE_SCHEMA_SET_THERMAL_PARAMS),
        ("simulate_plan", "wood_price_sek_m3", services.SERVICE_SCHEMA_SIMULATE_PLAN),
    ]
    mismatches = 0
    details = []
    for svc_name, field, schema in checks:
        sel = yaml_data[svc_name]["fields"][field]["selector"]["number"]
        ymin, ymax = sel.get("min"), sel.get("max")
        smin, smax = _extract_vol_bounds(schema, field)
        if perturbed and svc_name == "set_thermal_parameters" and field == "buffer_cooling_rate":
            smax = 30.0
        if ymin != smin:
            mismatches += 1
            details.append(f"{svc_name}.{field}.min:{ymin}!={smin}")
        if ymax != smax:
            mismatches += 1
            details.append(f"{svc_name}.{field}.max:{ymax}!={smax}")
    _hass, _entry, coord, _rec = _make_single()
    coord._learned.reset_buffer(6.0)
    details.append(f"example_6_0_clipped={coord._learned.buffer_cooling_rate:.3f}")
    return mismatches, " ".join(details)


def _probe_f74(perturbed: bool) -> tuple[int, str]:
    """D17-s3-74: notifier._manual returns {} instead of None when manual_plan is absent."""
    orig = notifier._manual

    def _fixed_manual(data):
        if data.get("manual_plan") is None:
            return None
        return orig(data)

    fired = []
    class _Bus:
        def async_fire(self, ev, data=None):
            fired.append((ev, data))
    hass = FakeHass()
    hass.bus = _Bus()
    patched_detectors = tuple(
        (prefix, _fixed_manual if fn is orig else fn)
        for prefix, fn in notifier._DETECTORS
    )
    with mock.patch.object(notifier, "_DETECTORS", patched_detectors if perturbed else notifier._DETECTORS):
        n = notifier.Notifier(hass, "e1", lambda c: c.close())
        p_with = {
            "manual_plan": {
                "active": True,
                "expires_at": "2027-01-01T12:00:00+00:00",
                "released_space": [{"step": 0, "reason": "safety"}],
                "released_dhw": [],
            }
        }
        n.handle(p_with)
        n.handle({})
        n.handle(p_with)
    rearms = max(0, len(fired) - 1)
    return rearms, f"events_fired={len(fired)} rearms={rearms}"


def _probe_f75(perturbed: bool) -> tuple[int, str]:
    """D17-s3-75: notify_on_manual_plan.yaml compares expires_at only."""
    bp = yaml.load(
        (REPO / "blueprints" / "automation" / "notify_on_manual_plan.yaml").read_text(encoding="utf-8"),
        Loader=_BlueprintLoader,
    )
    cond_tmpl = bp["condition"][1].strip()
    if perturbed:
        cond_tmpl = (
            "{{ trigger.from_state is none "
            "or (trigger.from_state.attributes.get('manual_override') or {}).get('expires_at') "
            "!= trigger.to_state.attributes.manual_override.expires_at "
            "or (trigger.from_state.attributes.get('manual_override') or {}).get('space_slots') "
            "!= trigger.to_state.attributes.manual_override.get('space_slots') "
            "or (trigger.from_state.attributes.get('manual_override') or {}).get('dhw_slots') "
            "!= trigger.to_state.attributes.manual_override.get('dhw_slots') }}"
        )
    exp = "2027-01-01T12:00:00+00:00"
    from_state = SimpleNamespace(attributes={"manual_override": {"expires_at": exp, "space_slots": [1, 2], "dhw_slots": [], "released_space": []}})
    to_state = SimpleNamespace(attributes={"manual_override": {"expires_at": exp, "space_slots": [3, 4], "dhw_slots": [], "released_space": []}})
    if JinjaEnv is not None:
        env = JinjaEnv()
        rendered = env.from_string(cond_tmpl).render(trigger=SimpleNamespace(from_state=from_state, to_state=to_state))
        notified = str(rendered).strip().lower() == "true"
        engine = "jinja2"
    else:
        f_mo = from_state.attributes.get("manual_override") or {}
        t_mo = to_state.attributes["manual_override"]
        if perturbed:
            notified = (
                f_mo.get("expires_at") != t_mo.get("expires_at")
                or f_mo.get("space_slots") != t_mo.get("space_slots")
                or f_mo.get("dhw_slots") != t_mo.get("dhw_slots")
            )
        else:
            notified = f_mo.get("expires_at") != t_mo["expires_at"]
        engine = "python-equiv"
    suppressed = 0 if notified else 1
    return suppressed, f"engine={engine} notified={notified} suppressed={suppressed}"


def _probe_f76(perturbed: bool) -> tuple[int, str]:
    """D17-s3-76: services.handle_simulate_plan runs entry_1 before validating entry_2."""
    hass = FakeHass()
    rec = _RecSvc()
    hass.services = rec
    services.async_register_services(hass)
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("6.0"))
    base = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TANK_VOLUME: 180.0,
        const.CONF_DHW_WINDOWS: "",
    }
    e1 = FakeEntry(data=dict(base), options={}, entry_id="entry_1")
    e2 = FakeEntry(data={**base, const.CONF_QUIET_OFF_WINDOWS: "14:00-18:00"}, options={}, entry_id="entry_2")
    e1.state = ConfigEntryState.LOADED
    e2.state = ConfigEntryState.LOADED
    c1 = HeatPumpOptimizerCoordinator(hass, e1)
    c2 = HeatPumpOptimizerCoordinator(hass, e2)
    e1.runtime_data = c1
    e2.runtime_data = c2
    hass.config_entries.entries.extend([e1, e2])

    calls: list[str] = []

    async def _fake_sim(eid: str, overrides: dict, steady: bool = True):
        calls.append(eid)
        return {"ok": True}

    c1.async_simulate = lambda ov, steady=True: _fake_sim("entry_1", ov, steady)
    c2.async_simulate = lambda ov, steady=True: _fake_sim("entry_2", ov, steady)

    async def _prevalidated_simulate(h, call):
        overrides = {k: v for k, v in call.data.items() if v is not None}
        targets = list(services._loaded_coordinators(h))
        merged: dict = dict(overrides)
        for _eid, c in targets:
            merged = {**merged, **services._refuse_quiet(overrides, c.effective_config)}
        results = {}
        for eid, c in targets:
            results[eid] = await c.async_simulate(merged, steady=True)
        return {"results": results}

    refused = False
    try:
        if perturbed:
            call = SimpleNamespace(domain=const.DOMAIN, service="simulate_plan", data=rec.schemas["simulate_plan"]({"quiet_silent_windows": "15:00-17:00"}), context=SimpleNamespace(user_id=None))
            asyncio.run(_prevalidated_simulate(hass, call))
        else:
            _call(rec, "simulate_plan", {"quiet_silent_windows": "15:00-17:00"})
    except ServiceValidationError:
        refused = True
    return len(calls), f"refused={refused} calls={calls}"


def main():
    t0 = time.thread_time()
    p0 = time.process_time()
    probes = [
        ("f71_dhw_floor", _probe_f71),
        ("f72_mixed_zones", _probe_f72),
        ("f73_yaml_bounds", _probe_f73),
        ("f74_manual_rearm", _probe_f74),
        ("f75_bp_same_expiry", _probe_f75),
        ("f76_simulate_prevalidate", _probe_f76),
    ]
    for name, fn in probes:
        base_val, base_detail = fn(False)
        pert_val, pert_detail = fn(True)
        print(f"PROBE {name}: base={base_val} ({base_detail}) | pert={pert_val} ({pert_detail})")
        print(f"RESULT {name}_base={base_val} count")
        print(f"RESULT {name}_perturbed={pert_val} count")
    dt_t = max(time.thread_time() - t0, 1e-9)
    dp = time.process_time() - p0
    load1 = os.getloadavg()[0]
    swapins = 0
    if Path("/proc/vmstat").exists():
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
    print(f"RESULT thread_factor={dp / dt_t:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
