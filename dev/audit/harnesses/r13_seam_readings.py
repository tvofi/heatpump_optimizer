#!/usr/bin/env python3
"""What the readings seam changes in a house whose sensors all live, and what it does with one that died (R13-SEAM-READINGS).

Metric: ``houses`` prints, per house, a hash of the plan's own configuration, house and inputs, and one of the published
    data, after two cycles with every configured sensor alive: equal lines from two trees are equal houses. Houses: every
    install row of ``tests/generality_matrix.py`` (zones, tanks, valve modes, hot water);
    ``dead`` kills every sensor of the same installs and prints how many they named as a problem;
    ``silence`` hears a source that never repeats a value for two days, then nothing for four, and prints per slot after
    how many hours its last value is refused, if it is;
    ``switchback`` runs a hot-water cycle and then a heating one with the floor return reading 27 °C, and prints how far
    the slab moved in the second.
Source: the real coordinator and ``inputs.InputReader`` of ``--repo`` on ``tests/plants.py``'s injected series; no solve runs.
Run: PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_seam_readings.py houses|dead|silence|switchback [--repo DIR] [--perturb]
Expect: every ``plan`` hash of ``houses`` is the same at the head and at 4989674191b5; the ``published`` ones differ where the
    export price of a house without panels, or the name a frequency or buffer-room reading is aged under, does. ``silence`` prints ``house_meter_believed=24.5``
    at the head and ``never`` there, and ``machines_refused=0`` at both; ``switchback`` prints 0 there and the loop's own merge at the head.
Null control: ``silence`` also lets the house meter rest at 0, which is never refused at either end, and every slot of one
    machine, which may hold a value for as long as it runs steadily (``machines_refused``).
    ``--perturb`` moves the indoor reading by 0.1 K (``houses``) or has the source repeat a value (``silence``): every hash
    moves, and both ends refuse every slot after its polling limit. In ``switchback`` it heats in both cycles, and both ends move the slab alike.
"""
from __future__ import annotations

import argparse
import asyncio
import dataclasses
import hashlib
import logging
import os
import sys
from datetime import timedelta
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

args = argparse.ArgumentParser()
args.add_argument("arm", choices=("houses", "dead", "silence", "switchback"))
args.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
args.add_argument("--perturb", action="store_true")
args.add_argument("--dump", default="", help="write each house's fields to this folder")
OPT = args.parse_args()
sys.path[:0] = [f"{OPT.repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)

import generality_matrix as gm  # noqa: E402
import numpy as np  # noqa: E402
from harness import FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from plants import _R9F13_NOW as NOW, _r9f13_make as make  # noqa: E402

from heatpump_optimizer import const, coordinator as cm, inputs  # noqa: E402

#: What one machine shows, by the unit of the reading.
MACHINE = {
    **dict.fromkeys((const.CONF_POWER_ENTITY, const.CONF_THERMAL_POWER_ENTITY,
                     const.CONF_ROOM_SOURCE_A_POWER_ENTITY, const.CONF_ROOM_SOURCE_B_POWER_ENTITY), "kW"),
    **dict.fromkeys((const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
                     const.CONF_HOUSE_SUPPLY_TEMP_ENTITY, const.CONF_HOUSE_RETURN_TEMP_ENTITY), "°C"),
    const.CONF_COP_ENTITY: None, const.CONF_COMPRESSOR_FREQ_ENTITY: "Hz",
    const.CONF_FLOW_METER_ENTITY: "L/min", const.CONF_HOUSE_FLOW_METER_ENTITY: "L/min",
}
#: A plausible live reading by what the slot's name says it is, first match first.
LIVE = (("online", "on", None), *((flag, "off", None) for flag in ("defrost", "fault", "backup", "booster", "limited", "disinfection")),
        ("pump_entity", "on", None), ("humidity", "45", "%"), ("solar", "120", "W/m²"), ("price", "0.9", "SEK/kWh"), ("fee", "0.4", "SEK/kWh"),
        ("cost", "0.7", "SEK/kWh"), ("freq", "45", "Hz"), ("flow_meter", "15", "L/min"), ("cop", "3.4", None),
        ("energy", "1234", "kWh"), ("power", "1500", "W"), ("production", "800", "W"), ("dhw_inlet", "8", "°C"),
        ("dhw", "50", "°C"), ("tank", "42", "°C"), ("surface", "60", "°C"), ("supply", "36", "°C"), ("return", "27", "°C"),
        ("outlet", "33", "°C"), ("flag", "off", None), ("switch", "on", None), ("mode", "heating", None), ("", "20.5", "°C"))


def installs(dead: bool):
    """Each install the integration takes, its configured entities alive, or all but the house's own two gone."""
    axes, _totals, spec = gm.load_population(gm.ROOT)
    for index, row in enumerate(gm.generate_covering_array(axes)):
        config = gm.row_to_config(row, spec)
        for key in ("indoor_temp_entity", "outdoor_temp_entity", "price_source"):
            config.pop(key, None)
        try:
            hass, _entry, coord = make(f"matrix_{index}", config)
        except Exception as err:  # noqa: BLE001 - a refused install has no plan at either end
            print(f"HOUSE row {index:03d}: refused {type(err).__name__}", flush=True)
            continue
        ids = {value: key for key, value in config.items() if isinstance(value, str) and ".matrix_" in value}

        def at(now, hass=hass, ids=ids):
            for entity, key in {**ids, "sensor.indoor": "indoor", "sensor.outdoor": "outdoor"}.items():
                value, unit = next((v, u) for part, v, u in LIVE if part in key)
                value = {"sensor.indoor": "21.1" if OPT.perturb else "21.0", "sensor.outdoor": "-3.0"}.get(entity, value)
                gone = dead and entity in ids
                hass.states.set(entity, FakeState("unavailable" if gone else value, unit=unit, last_updated=now, last_reported=now))

        yield f"row {index:03d}", coord, at, len(ids)


def leaves(o, path=""):
    if dataclasses.is_dataclass(o):
        return [x for f in dataclasses.fields(o) if not f.name.endswith(("_cache", "_memo"))
                for x in leaves(getattr(o, f.name), f"{path}.{f.name}")]
    if isinstance(o, dict):
        return [x for k in sorted(o, key=str) for x in leaves(o[k], f"{path}.{k}")]
    return [f"{path}={o.tolist() if isinstance(o, np.ndarray) else getattr(o, '__dict__', o)!r}"]


async def cycles(coord, at):
    for i in range(2):
        now = NOW + timedelta(minutes=30 * i)
        dt_util.freeze(now)
        at(now)
        await coord._update_current_state()
    return now


def houses() -> None:
    count = 0
    for name, coord, at, _n in installs(False):
        async def planned():
            now = await cycles(coord, at)
            record = coord._solve_record(cm.plan_step_start(now), coord._forecast_arrays(now))
            panels = coord.effective_config.pv_enabled  # an export price prices nothing without a surplus (pv.paid_price)
            plan = [x for part in (record.config, record.params, record.inputs) for x in leaves(part)
                    if panels or not x.startswith(".pv_export_price=")]
            return {"plan": plan, "published": leaves(coord._build_data_dict())}

        got = asyncio.run(planned())
        if OPT.dump:
            Path(OPT.dump, name.replace(" ", "_")).write_text("\n".join(x for fields in got.values() for x in fields))
        told = " ".join(f"{what} {hashlib.sha256(chr(10).join(fields).encode()).hexdigest()[:16]} of {len(fields)}" for what, fields in got.items())
        print(f"HOUSE {name}: {told}", flush=True)
        count += 1
    print(f"RESULT houses={count} count")


def dead() -> None:
    named = slots = 0
    for name, coord, at, configured in installs(True):
        asyncio.run(cycles(coord, at))
        problems = sorted(p["input"] for p in coord._build_data_dict()["input_problems"])
        print(f"HOUSE {name}: {len(problems)} of {configured} {problems}", flush=True)
        named, slots = named + len(problems), slots + configured
    print(f"RESULT named={named} count")
    print(f"RESULT configured={slots} count")


def believed_h(key: str, unit: str | None, last: str) -> float | None:
    """Hours the last value is taken as current after a source that changed every ten minutes went silent; None: all four days."""
    hass, clock = FakeHass({}), [NOW]
    reader = inputs.InputReader(hass, {key: "sensor.x"}, now=lambda: clock[0])
    for i in range(289):
        clock[0] = NOW + timedelta(minutes=10 * i)
        repeat = OPT.perturb and i == 5
        hass.states.set("sensor.x", FakeState(last if i == 288 else str(20 + i / 100), unit=unit, last_reported=clock[0],
                                              last_updated=clock[0] - timedelta(minutes=5 if repeat else 0)))
        reader.read(key)
    died = clock[0]
    for half_hours in range(193):
        clock[0] = died + timedelta(minutes=30 * half_hours)
        if not reader.read(key).ok:
            return half_hours / 2
    return None


def silence() -> None:
    machines = {key: believed_h(key, unit, "34.5") for key, unit in MACHINE.items()}
    for key, hours in machines.items():
        print(f"SLOT {key}: refused after {hours} h" if hours is not None else f"SLOT {key}: believed")
    house, rest = (believed_h(const.CONF_HOUSE_POWER_ENTITY, "kW", last) for last in ("6.4", "0"))
    print(f"RESULT machines_refused={sum(h is not None for h in machines.values())} count")
    print(f"RESULT house_meter_believed={'never refused' if house is None else house} h")
    print(f"RESULT resting_house_meter_believed={'never refused' if rest is None else rest} h")


def switchback() -> None:
    hass, _entry, coord = make("switchback", {const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.ret", const.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode"})
    slab = []

    async def both():
        for i, mode in enumerate(("heat" if OPT.perturb else "DHW", "heat")):
            now = NOW + timedelta(minutes=30 * i)
            dt_util.freeze(now)
            hass.states.set("sensor.ret", FakeState("27.0", unit="°C", last_updated=now, last_reported=now))
            hass.states.set("select.mode", FakeState(mode, attributes={"options": ["heat", "DHW"]}, last_updated=now, last_reported=now))
            await coord._update_current_state()
            slab.append(coord._ctx._current_state.slab_temperature)

    asyncio.run(both())
    print(f"RESULT slab_moved={slab[1] - slab[0]:.4f} K")


{"houses": houses, "dead": dead, "silence": silence, "switchback": switchback}[OPT.arm]()
