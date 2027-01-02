"""R13-SEAM-LEARN-EVIDENCE: which intervals teach the house learners, by kind of house and by what happened inside the interval.

METRIC: house heat-loss folds and the learned scale, COP folds, the lower floor's folds, after N intervals of a delivered
  coordinator's own cycle over a house whose true scale is 1; an event stands on minutes 10-20 of the interval.
  KEY: the learners' own state, never a sensor attribute.
COMMAND (either tree's root): PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_learn_evidence.py houses | marks | flaps | duty | window
ARMS: houses, the null control: no event, every kind of house; marks, one state in every third interval; flaps, the online flag
  dropping between every two reads; duty, a duty sensor whose word changes inside every interval, and how many of them are seen; window, an opening of 8 h in a settled house (loss times 1.75).
EXPECT: houses equal on both trees, but for the scales that are still moving after they have settled; marks folds fall by the
  intervals a state was inside (offline: for three hours, then it flaps); flaps folds fall by the first three hours and no more; duty folds equal, with more intervals seen.
BASELINE 4989674191b5; Linux x86_64, 4 vCPU.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import copy
import logging
import sys
import types
from dataclasses import replace
from datetime import timedelta
from multiprocessing import Pool

sys.path[:0] = ["tests", "custom_components"]
import numpy as np  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_mod  # noqa: E402

from heatpump_optimizer import boost, coordinator as cm, heat_energy  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState  # noqa: E402

logging.disable(logging.CRITICAL)
START = dt_mod.parse_datetime("2026-01-05T00:00:00+00:00")
CFG = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
       "outdoor_temp_entity": "sensor.outdoor", "heat_pump_power_entity": "sensor.power", "optimization_interval": 30.0,
       "heat_pump_defrost_entity": "binary_sensor.defrost", "heat_pump_online_entity": "binary_sensor.online",
       "heat_pump_fault_entity": "binary_sensor.fault", "heat_pump_mode_entity": "select.mode",
       "external_heat_detection_enabled": True, "external_heat_entity": "binary_sensor.stove",
       "dhw_temp_entity": "sensor.tank", "dhw_tank_volume": 200.0, "buffer_tank_temp_entity": "sensor.buffer"}
#: signal: (entity, the state that stands, the state that does not)
SIGNALS = {"defrost": ("binary_sensor.defrost", "on", "off"), "offline": ("binary_sensor.online", "off", "on"),
           "fault": ("binary_sensor.fault", "on", "off"), "cooling": ("select.mode", "Cool", "Heat"),
           "stove": ("binary_sensor.stove", "on", "off")}
#: what a duty sensor says for ten minutes of every half hour
WORDS = {"none": "heating", "a rest": "idle", "a defrost": "defrost", "a charge": "dhw"}
FLOORS = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": .08,
          "lower_floor_heat_loss": .07, "lower_floor_temp_entity": "sensor.lower"}
VALVE = {"mixing_valve_mode": "manual", "mixing_valve_target": 30.0, "buffer_tank_volume": 500}
NO_TANK = {"dhw_enabled": False, "dhw_temp_entity": None}
HOUSES = {
    "one zone": {}, "no hot water": NO_TANK, "no buffer probe": {"buffer_tank_temp_entity": None},
    "indoor only": {k: None for k in CFG if k.endswith("_entity") and k not in ("weather_entity", "indoor_temp_entity")},
    "no mode": {"heat_pump_mode_entity": None}, "no power meter": {"heat_pump_power_entity": None},
    "heat meter": {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"},
    "two zones": FLOORS, "two zones, no hot water": {**FLOORS, **NO_TANK},
    "two zones, lower probe dead": {**FLOORS, "lower_floor_temp_entity": "sensor.gone"},
    "manual valve": VALVE, "manual valve, no hot water": {**VALVE, **NO_TANK}, "two zones, manual valve": {**FLOORS, **VALVE},
    "radiators": {"emitter_type": "radiators"}, "combi store": {"combi_store": True, "dhw_temp_entity": None},
}


class Rig:
    """One house on the delivered cycle: its true plant is the model's own step."""

    def __init__(self, out=-1.0, **cfg):
        self.co = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={**CFG, **cfg}))
        self.truth = ThermalModel(copy.deepcopy(self.co._ctx._thermal_params))
        self.state = ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=out,
                                  upper_floor_temperature=21.0, lower_floor_temperature=21.0)
        self.out, self.t, self.tank, self.mean, self.heat = out, START, 52.0, 0.0, 0.0
        self.flags = {name: sig[2] for name, sig in SIGNALS.items()}
        self.changed = {name: START - timedelta(days=2) for name in SIGNALS}
        self.co._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": out, "wind_speed": 0.0,
                                      "precipitation": 0.0, "humidity": 90.0} for h in range(-1, 400)]

    def put(self, at):
        states, two = self.co.hass.states, self.truth.params.two_zone_enabled
        for name, value, unit in (
                ("indoor", self.state.upper_floor_temperature if two else self.state.room_temperature, "°C"), ("outdoor", self.out, "°C"),
                ("power", self.mean, "kW"), ("lower", self.state.lower_floor_temperature, "°C"), ("tank", self.tank, "°C"),
                ("buffer", self.state.buffer_tank_temperature, "°C"), ("supply", 33.0 + 2.0 * self.mean, "°C"), ("heat", self.heat, "kW")):
            states.set(f"sensor.{name}", FakeState(f"{value:.3f}", last_updated=at, unit=unit))
        states.set("weather.home", FakeState("cloudy", attributes={"temperature": self.out, "wind_speed": 0.0, "humidity": 90.0,
                                                                  "wind_speed_unit": "m/s"}, last_updated=at))
        for name, (entity, _on, _off) in SIGNALS.items():
            states.set(entity, self.signal(name, at))

    def signal(self, name, at):
        state = FakeState(self.flags[name], last_updated=at, attributes={"options": ["Heat", "Cool"]} if name == "cooling" else {})
        state.last_changed = self.changed[name]
        return state

    def flag(self, name, on, at):
        """The signal changes at ``at``, and whoever listens to its entity hears it."""
        entity, was = SIGNALS[name][0], self.signal(name, at)
        self.flags[name], self.changed[name] = SIGNALS[name][1 if on else 2], at
        dt_mod.freeze(at)
        self.put(at)
        event = types.SimpleNamespace(data={"entity_id": entity, "old_state": was, "new_state": self.signal(name, at)})
        old = getattr(self.co, "_on_defrost_event", None)  # before the group: the one listener, registered by a spawned task
        for entities, action in [([entity], old)] if old else self.co.hass.state_listeners:
            if entity in entities and (old is None or name == "defrost"):
                action(event)

    def cycle(self):
        dt_mod.freeze(self.t)
        self.put(self.t)

        async def go():
            await self.co._resolve_away()
            await self.co._update_current_state()
            self.co._record_accuracy()
        asyncio.run(go())

    def interval(self, event=None, loss=1.0):
        """Half an hour of the true house at the power that holds it, ``event`` on minutes 10 to 20 (heat and draw unmoved)."""
        ua = self.truth.effective_heat_loss_coefficient(self.truth.params.house_heat_loss_base, 0.0, 0.0)
        cop = float(self.truth.compute_cop(self.out, humidity=90.0))
        need = ua * (21.0 - self.out) - self.truth.params.internal_gains + 21.0 - self.state.room_temperature
        power = float(np.clip(need / cop, 0.9, 5.0))
        boost.adopt_plan(self.co, {"power": power, "setpoint": 23.0, "mode": "auto", "power_normalized": power / 6.0,
                                   "heat_pump_on": True, "displace_value": 0.0, "space_reason": "plan"})
        plant = self.truth if loss == 1.0 else ThermalModel(replace(
            self.truth.params, house_heat_loss_scale=self.truth.params.house_heat_loss_scale * loss))
        for m in range(30):
            if event and m in (10, 20):
                self.flag(event, m == 10, self.t + timedelta(minutes=m))
            self.state = plant.simulate_step(self.state, power, self.out, wind_speed=0.0, dt_hours=1 / 60, humidity=90.0,
                                             measured_heat_kw=power * cop)
        self.tank -= 0.12
        self.mean, self.heat, self.t = power, power * cop, self.t + timedelta(minutes=30)

    def run(self, n, event=lambda i: None, loss=lambda i: 1.0):
        for i in range(n):
            self.cycle()
            self.interval(event(i), loss(i))
        self.cycle()
        return self.co._learned


def shown(learned):
    lower = next((s.samples for zone, s in learned.splits.items() if zone == "lower floor"), 0)
    return (f"house {learned.house_heat_loss_samples} scale {learned.house_heat_loss_scale:.4f} lower {lower} "
            f"cop {learned.cop_samples} buffer {learned.buffer_cooling_samples}")


def one(job):
    arm, name = job
    if arm == "houses":
        return f"RESULT house[{name}] {shown(Rig(**HOUSES[name]).run(200))}"
    if arm == "marks":
        return f"RESULT mark[{name}] {shown(Rig(**HOUSES['heat meter']).run(60, lambda i: name if i % 3 == 2 and name != 'none' else None))}"
    if arm == "flaps":
        return f"RESULT flap[{name}] {shown(Rig().run(60, lambda i: name if name != 'none' else None))}"
    if arm == "duty":
        SIGNALS["word"] = ("sensor.duty", WORDS[name], "heating")
        rig, seen = Rig(**HOUSES["heat meter"], heat_pump_duty_entity="sensor.duty"), 0
        for _ in range(60):
            rig.run(0)
            seen += heat_energy.meter_of(rig.co).attribution((1.0, 0.0)).observed
            rig.interval(None if name == "none" else "word")
        return f"RESULT duty[{name}] seen {seen} of 60; {shown(rig.co._learned)}"
    rig = Rig()
    before = rig.run(200).house_heat_loss_scale
    after = rig.run(16, loss=lambda i: float(name)).house_heat_loss_scale
    return f"RESULT window[x{name}] moved {after - before:+.4f}"


ARMS = {"houses": list(HOUSES), "marks": ["none", *SIGNALS], "flaps": ["none", *SIGNALS], "duty": list(WORDS), "window": ["1.0", "1.75"]}

if __name__ == "__main__":
    arm = sys.argv[1]
    with Pool(int(os.environ.get("JOBS", "4"))) as pool:
        for line in pool.imap(one, [(arm, name) for name in ARMS[arm]]):
            print(line, flush=True)
