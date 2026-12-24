"""D17 r12 k2 (d_): zones/dhw steps reached on every path, and kept by reconfigure.

Metric (one line): count of zones+dhw page keys that (a) the real flow persists
into the created entry on the expert path, (b) on the questionnaire path (dhw
only; zones is documented as skipped), (c) survive a reconfigure round trip
(config_flow.HeatPumpOptimizerConfigFlow.async_step_reconfigure ->
_async_save_reconfigure) of an entry carrying them; plus the dhw window grammar
the docs name (day selectors accepted, < 15 min refused).
Count key: keys present with the submitted value in {**entry.data, **entry.options}.

Run:      PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/d_paths.py
Expected: expert_persisted=24/24, questionnaire_zones_shown=0,
questionnaire_dhw_persisted=12/12, reconfigure_kept=24/24, window_grammar_ok=5/5.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (Linux sandbox).
Perturbation: `--perturb` makes the zones step drop its input (in memory, the
step's `self._data.update` sees an empty dict) -> expert_persisted falls to 12/24.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d_rig as R  # noqa: E402
from harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer import config_flow, const  # noqa: E402

ZONES = {
    "two_zone": True,
    const.CONF_UPPER_FLOOR_THERMAL_MASS: 4.5, const.CONF_LOWER_FLOOR_THERMAL_MASS: 9.5,
    const.CONF_UPPER_FLOOR_HEAT_LOSS: 0.09, const.CONF_LOWER_FLOOR_HEAT_LOSS: 0.06,
    const.CONF_INTER_ZONE_TRANSFER: 0.7, const.CONF_RADIATOR_POWER_FRACTION: 0.35,
    const.CONF_UPPER_FLOOR_AREA_RATIO: 0.45, const.CONF_BUFFER_TANK_VOLUME: 150.0,
    const.CONF_WINDOW_AREA: 12.5, const.CONF_SOLAR_ORIENTATION_FACTOR: 0.8,
    const.CONF_SOLAR_HEAT_GAIN_COEFF: 0.55,
}
DHW = {
    const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 250.0,
    const.CONF_DHW_SETPOINT: 53.0, const.CONF_DHW_MIN_TEMP: 44.0,
    const.CONF_DHW_DAILY_CONSUMPTION: 180.0, const.CONF_DHW_COOLING_RATE: 0.25,
    const.CONF_DHW_SCHEDULE_ENABLED: True, const.CONF_DHW_WINDOWS: "06:30-08:00, 18:00-21:00",
    const.CONF_DHW_IDLE_MIN_TEMP: 25.0, const.CONF_DHW_LEGIONELLA_ENABLED: False,
    const.CONF_DHW_LEGIONELLA_TEMP: 62.0, const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 10,
}


def _stored_key(k):
    return const.CONF_TWO_ZONE_MODE if k == "two_zone" else k


def _stored_val(k, v):
    return (const.TWO_ZONE_MODE_ON if v else const.TWO_ZONE_MODE_OFF) if k == "two_zone" else v


def count(merged, answers):
    return sum(1 for k, v in answers.items() if merged.get(_stored_key(k)) == _stored_val(k, v))


async def questionnaire():
    from heatpump_optimizer import presets
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = FakeHass()
    flow._data.update(R.SEED)
    shown = await flow.async_step_building_describe(None)
    answers = {
        const.CONF_BUILDING_STRUCTURE: presets.STRUCTURE_TIMBER_SLAB,
        const.CONF_BUILDING_ERA: presets.ERA_1980_2005,
        const.CONF_BUILDING_FOUNDATION: presets.FOUNDATION_NONE,
        const.CONF_HEATED_AREA: 140.0,
        const.CONF_UPPER_EMITTER: presets.EMITTER_RADIATORS,
        const.CONF_LOWER_EMITTER: presets.EMITTER_FLOOR,
    }
    shown = await flow.async_step_building_describe(R._through_schema(shown, answers))
    seen = [shown.get("step_id")]
    shown = await flow.async_step_building_extras(R._through_schema(shown, {
        const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5, const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
        const.CONF_HEAT_PUMP_MIN_POWER: 1.0}))
    seen.append(shown.get("step_id"))
    shown = await flow.async_step_dhw(R._through_schema(shown, DHW))
    seen.append(shown.get("step_id"))
    shown = await flow.async_step_weather_sensitivity(R._through_schema(shown, {}))
    made = await flow.async_step_setup_overview({})
    return seen, {**made["data"], **made["options"]}


async def reconfigure(data, options):
    hass = FakeHass()
    entry = FakeEntry(data=data, options=options, entry_id="plant_a",
                      unique_id=config_flow.entry_identity({**data, **options}))
    hass.config_entries.entries.append(entry)
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    flow.context = {"source": "reconfigure", "entry_id": "plant_a"}
    merged = {**data, **options}
    first = {k: merged[k] for k in ("name", const.CONF_TIBBER_TOKEN, const.CONF_WEATHER_ENTITY) if k in merged}
    res = await flow.async_step_reconfigure(first)
    if res.get("step_id") == "user_sensors":
        res = await flow.async_step_user_sensors({
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"})
    return res, {**entry.data, **entry.options}


async def grammar():
    out = []
    for spec, want_ok in (("weekdays 06:00-08:30, weekend 08:00-09:30", True),
                          ("Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30", True),
                          ("06:00-08:30, 17:00-22:00", True),
                          ("12:00-12:10", False), ("", True)):
        flow = config_flow.HeatPumpOptimizerConfigFlow()
        flow.hass = FakeHass()
        flow._data.update(R.SEED)
        shown = await flow.async_step_dhw(None)
        res = await flow.async_step_dhw(R._through_schema(shown, {const.CONF_DHW_ENABLED: True,
                                                                   const.CONF_DHW_WINDOWS: spec}))
        accepted = res.get("step_id") == "weather_sensitivity"
        out.append(accepted == want_ok)
        print(f"RESULT window_{spec.replace(' ', '_') or 'empty'}_accepted={int(accepted)}")
    return out


def main():
    data, options = R.walk(ZONES, DHW)
    merged = {**data, **options}
    total = len(ZONES) + len(DHW)
    print(f"RESULT expert_persisted={count(merged, ZONES) + count(merged, DHW)}/{total}")
    seen, qmerged = asyncio.run(questionnaire())
    print(f"RESULT questionnaire_steps={'>'.join(map(str, seen))}")
    print(f"RESULT questionnaire_zones_shown={int('zones' in seen)}")
    print(f"RESULT questionnaire_dhw_persisted={count(qmerged, DHW)}/{len(DHW)}")
    res, after = asyncio.run(reconfigure(data, options))
    print(f"RESULT reconfigure_result={res.get('type')}:{res.get('reason')}")
    print(f"RESULT reconfigure_kept={count(after, ZONES) + count(after, DHW)}/{total}")
    g = asyncio.run(grammar())
    print(f"RESULT window_grammar_ok={sum(g)}/{len(g)}")


if __name__ == "__main__":
    if "--perturb" in sys.argv:
        real = config_flow.HeatPumpOptimizerConfigFlow.async_step_zones

        async def dropping(self, user_input=None):
            if user_input is not None:
                self._data.update({})
                return await self.async_step_dhw()
            return await real(self, None)

        with mock.patch.object(config_flow.HeatPumpOptimizerConfigFlow, "async_step_zones", dropping):
            main()
    else:
        main()
    R.tail_lines()
