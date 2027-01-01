#!/usr/bin/env python3
"""README.md, docs/configuration.md and RELEASE_NOTES.md statements the second session found production to contradict when driven.

Metric: per document, the number of listed statements whose stated value differs from the value production delivers.
Key: the delivered value (calls made, entities disabled, a count), never the text of the document.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/part2_probes.py [--perturb NAME]
--perturb NAME applies, in memory, the production change that would make statement NAME true; its document's count falls by one.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; exact; cloud box B1, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, importlib, re, sys, time
from types import SimpleNamespace
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeCoordinator, FakeEntry, FakeHass
from heatpump_optimizer import const, disinfection, entity, switch

PERT = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
PROBES = []


def probe(doc, name, line):
    def deco(fn):
        PROBES.append((doc, name, line, fn))
        return fn
    return deco


@probe("README.md", "six_more", "636-646")
def six_more():
    """'Without a hot water tank ... six more are disabled by default too'."""
    off = {}
    patch = mock.patch.object(switch.DHWEntityMixin, "entity_registry_enabled_default", True) if PERT == "six_more" else mock.patch.object(switch, "PERT", 0, create=True)
    with patch:
        for water in (False, True):
            names = set()
            for plat in ("sensor", "binary_sensor", "button", "climate", "switch", "datetime"):
                entry, added = FakeEntry(), []
                entry.runtime_data = FakeCoordinator({"mode": "auto", "dhw_enabled": water})
                asyncio.run(importlib.import_module(f"heatpump_optimizer.{plat}").async_setup_entry(FakeHass(), entry, lambda e, *a, **k: added.extend(e)))
                for e in added:
                    on = getattr(e, "_attr_entity_registry_enabled_default", None)
                    on = getattr(e, "entity_registry_enabled_default", True) if on is None else on
                    if not on:
                        names.add(type(e).__name__)
            off[water] = names
    more = sorted(off[False] - off[True])
    want = 6 if PERT != "six_more" else len([n for n in more if "Switch" not in n])
    return len(more) != want, f"{len(more)} more entities disabled without hot water: {more}"


@probe("README.md", "disinfection_retry", "1001")
def disinfection_retry():
    """'The pump's disinfection switch could not be set ... It is retried on every update'."""
    calls = []

    async def refuse(domain, service, data, blocking=True):
        calls.append(service)
        raise RuntimeError("refused")
    cfg = {const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.dis", "dhw_disinfection_mode": const.FREQ_MODE_CONTROL}
    made = disinfection.DisinfectionSwitch(cfg, refuse, lambda _e: SimpleNamespace(state="off"))

    async def updates():
        for _ in range(10):
            await made.turn_on(dhw_blocked=False)
    with mock.patch.object(disinfection, "ON_ATTEMPTS_PER_BOOST", 10 ** 6 if PERT in ("disinfection_retry", "disinfection_retry_doc") else disinfection.ON_ATTEMPTS_PER_BOOST), \
            mock.patch.object(disinfection.DisinfectionSwitch, "_flag_now", lambda self, e: False):
        asyncio.run(updates())
    return len(calls) != 10, f"{len(calls)} turn-on calls in 10 updates with a refusing service"


@probe("docs/configuration.md", "capacity_off", "1740")
def capacity_off():
    """'Plan within measured heat pump capacity ... an on/off compressor whose minimum power is above that ceiling ... keeps the pump off at those steps'."""
    import numpy as np
    from heatpump_optimizer import runs
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    from heatpump_optimizer.thermal_model import ThermalModel
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "capacity_curve_enabled": True, "compressor_modulation": "on_off",
           "heat_pump_max_power": 5.0, "heat_pump_min_power": 4.5}
    coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=cfg))
    params, config = coord._ctx._thermal_params, coord._ctx._opt_config
    temps = np.full(4, -5.0)
    coord._learned.capacity_envelope[int(np.floor(-5.0 / 3.0))] = [4.0, 1000]  # 4 kW of heat is all this pump delivered there
    floor = None if PERT == "capacity_off" else (params.min_electrical_power if config.clamp_planned_levels else None)
    caps = coord._capacity_caps(temps, None, ThermalModel(params), floor)
    raw = coord._capacity_caps(temps, None, ThermalModel(params), None)
    off = runs.off_under_floor(None, caps, params.min_electrical_power if config.clamp_planned_levels else None)
    steps = 0 if off is None else int(np.sum(off))
    return steps == 0, f"learned ceiling {None if raw is None else raw[0]:.2f} kW under a {params.min_electrical_power} kW minimum: solve gets {None if caps is None else round(float(caps[0]), 2)} kW, steps off {steps} of 4"


@probe("docs/configuration.md", "disinfection_retry_doc", "1665")
def disinfection_retry_doc():
    """'A write that fails ... is retried on the next update, and the notice clears on the first write that goes through'."""
    return disinfection_retry()


@probe("docs/configuration.md", "hp_feeds_dhw", "1914")
def hp_feeds_dhw():
    """'On every layout the heat pump also feeds the hot water tank directly whenever hot water is modelled'."""
    from heatpump_optimizer import topology
    cfg = {"mixing_valve_mode": "manual", "dhw_enabled": True, "buffer_tank_volume": 500, "dhw_tank_volume": 200, "combi_store": "layered"}
    real = topology.layout_edges
    with mock.patch.object(topology, "layout_edges", lambda key, **k: real(key, **{**k, "combi": False if PERT == "hp_feeds_dhw" else k["combi"]})):
        setup = topology.describe_setup(cfg)
    feeds = [e for e in setup["edges"] if e[1] == "dhw_tank"]
    return ["heat_pump", "dhw_tank"] not in feeds, f"source {setup['dhw_source']}, hot water on {setup['dhw']}: edges into the hot water tank {feeds}"


@probe("docs/configuration.md", "room_source_stale", "1420")
def room_source_stale():
    """'pauses learning as `room_source_unmodelled` if its numeric sensor goes stale past `60 min`'."""
    from heatpump_optimizer import inputs
    keys = (const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY, const.CONF_ROOM_SOURCE_A_POWER_ENTITY)
    table = {**const.INPUT_ON_CHANGE_MAX_AGE_MINUTES, **({k: 60.0 for k in keys} if PERT == "room_source_stale" else {})}
    with mock.patch.object(inputs, "INPUT_ON_CHANGE_MAX_AGE_MINUTES", table):
        got = [(inputs.max_age_for(k, 1.0, on_change=False), inputs.max_age_for(k, 1.0, on_change=True)) for k in keys]
    return any(b != 60.0 for _a, b in got), f"age limit in minutes (source that polls, source that reports on change): surface {got[0]}, power {got[1]}"


@probe("README.md", "quick_first", "393-430")
def quick_first():
    """Setup diagram: 'Quick setup (recommended)' leads to the house questions, and those lead to the device page."""
    from heatpump_optimizer import config_flow
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass, flow.context, flow._quick_path = FakeHass(), {"source": "user"}, PERT == "quick_first"
    first = asyncio.run(flow.async_step_quick_setup(None))["step_id"]
    return first != "quick_setup", f"first screen of Quick setup: {first}"


if __name__ == "__main__":
    t0, c0 = time.process_time(), time.thread_time()
    counts = {}
    for doc, name, line, fn in PROBES:
        false, got = fn()
        counts[doc] = counts.get(doc, 0) + bool(false)
        print("CONTRADICTED" if false else "HOLDS", doc, line, name, got, sep="\t", flush=True)
    for doc, n in counts.items():
        print(f"RESULT {re.sub(r'[^A-Za-z]+', '_', doc)}_contradicted={n} count")
    print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - c0, 1e-9):.2f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")) + " count")
