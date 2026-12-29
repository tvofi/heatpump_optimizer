#!/usr/bin/env python3
"""R11-D12-TWOZONE-NO-LOWER-LEARNER: the house scale on two zones with no lower-floor sensor.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py \
        [--power 1.43] [--cycles 96] [--truth-scale 1.0] [--restart-every K] [--warmup-from P0] [--no-oracle-slab] [--power-entity]

A closed loop of the real ``HeatPumpOptimizerCoordinator._update_current_state`` on a
two-zone plant stepped by a frozen copy of the coordinator's own ThermalModel (its
``house_heat_loss_scale`` set to --truth-scale). It runs at the plant's steady state under the
commanded --power, outdoor -3 C, dark 0.5 h cycles. The indoor sensor reads the true upper
floor and the interval's start slab is the true one (an oracle slab, both arms alike).
Arms: ``lower`` maps a lower-floor sensor reading the truth (the null control);
``no_lower`` maps none, the finder's ``indoor_no_lower`` cell
(dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py); ``no_lower_no_indoor`` maps
neither, where no learner reads the carry and it replays nothing.

Each arm prints one CELL line: the learned ``house_scale`` (a perfectly informed learner owes
--truth-scale), and the fabric baseline's lower zone (``coord._learned._last_house_sample``) beside the true
one. It also prints the carry's mean wall time per cycle and its count of replays
(``ThermalLearning._closed_interval``, timed whole, the interval's close included, and
``ThermalLearning._replay_interval`` calls labelled ``Lower zone carry``; ``-`` where the tree has no
carry). Perturbation: --truth-scale 1.2 or 0.8 moves both arms' house_scale
toward it, which a learner frozen on the no_lower arm (the losing alternative) cannot follow.

R11-D12-TWOZONE-LEARNER-P2 axes, each off by default (the cells above unchanged).
Flag --restart-every K replaces the coordinator every K cycles by a fresh one holding the learnt
``house_heat_loss_scale`` and ``house_heat_loss_samples`` (a Home Assistant restart: what the
thermal store restores, nothing else). Flag --warmup-from P0 starts the plant at its steady state
under P0 kW, then commands --power, so the lower zone is out of rest at the first close. Flag
--no-oracle-slab leaves the interval's start slab the tree's own estimate (an unsensed slab), which
with no solve and no power entity never moves from its first seed (room + 1 K). Flag --power-entity
maps a power entity reading --power kW, so the tree advances that slab
(``ThermalLearning._propagated_slab``). Each CELL also prints ``min_scale``, the house
scale's farthest point from --truth-scale over the run, and the published slab beside the true one.
"""
import asyncio
import copy
import os
import sys
import time
from dataclasses import replace
from datetime import timedelta

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
argv = sys.argv[1:]


#: each member's name on the coordinator, where not ``_`` + its own
_BEFORE = {"_apply_house_scale": "_apply_house_heat_loss_scale", "_last_house_sample": "_last_house_sample"}


class _LearnersBefore:
    """The learners' members on a tree where the coordinator holds them itself."""

    def __init__(self, coord):
        object.__setattr__(self, "_coord", coord)

    def __getattr__(self, name):
        return getattr(self._coord, _BEFORE.get(name, "_" + name))

    def __setattr__(self, name, value):
        setattr(self._coord, _BEFORE.get(name, "_" + name), value)


def learners_of(coord):
    """``coord._learned``, or ``coord``'s own members on a tree without ``thermal_learning``."""
    return getattr(coord, "_learned", None) or _LearnersBefore(coord)


def opt(n, d):
    return float(argv[argv.index(n) + 1]) if n in argv else d


P, N, SCALE = opt("--power", 1.43), int(opt("--cycles", 96)), opt("--truth-scale", 1.0)
POWER_ENT = "--power-entity" in argv
RESTART, P0, ORACLE = int(opt("--restart-every", 0)), opt("--warmup-from", P), "--no-oracle-slab" not in argv
sys.argv = sys.argv[:1]
import logging  # noqa: E402

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import coordinator as C  # noqa: E402
import solve_state  # noqa: E402,F401  (setters for the pipeline's read-only names)
from heatpump_optimizer.thermal_model import ThermalState  # noqa: E402

logging.disable(logging.CRITICAL)
OUT, DT = -3.0, 0.5
spent = []
replays = []
_moved = getattr(C, "thermal_learning", None)
_home, _carry_name = ((_moved.ThermalLearning, "_closed_interval") if _moved
                      else (C, "_closed_carrying_lower_zone"))
_carry, _replay = getattr(_home, _carry_name, None), _home._replay_interval
if _carry is not None:
    async def _timed(*a, **k):
        t0 = time.perf_counter()
        try:
            return await _carry(*a, **k)
        finally:
            spent.append(time.perf_counter() - t0)

    async def _counted(coord, *a):
        if "Lower zone carry" in a:
            replays.append(1)
        return await _replay(coord, *a)
    setattr(_home, _carry_name, _timed)
    _home._replay_interval = _counted


def read(hass, entity, value):
    hass.states.set(entity, FakeState(str(round(value, 3)), attributes={"unit_of_measurement": "°C"}))


def arm(name, lower, indoor=True):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home",
           "outdoor_temp_entity": "sensor.outdoor", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
    if indoor:
        cfg["indoor_temp_entity"] = "sensor.indoor"
    if lower:
        cfg["lower_floor_temp_entity"] = "sensor.lower"
    if POWER_ENT:
        cfg["heat_pump_power_entity"] = "sensor.power"
    hass = FakeHass()

    def setup(learnt=None):
        fresh = C.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"tlc_{name}"))
        if learnt is not None:
            learners_of(fresh)._apply_house_scale(learners_of(learnt).house_heat_loss_scale)
            learners_of(fresh).house_heat_loss_samples = learners_of(learnt).house_heat_loss_samples
        return fresh
    coord = setup()
    assert coord._ctx._thermal_params.two_zone_enabled
    truth_model = copy.deepcopy(coord._thermal_model)
    truth_model.params = replace(truth_model.params, house_heat_loss_scale=SCALE)
    truth = ThermalState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0,
                         slab_temperature=24.0, outdoor_temperature=OUT)
    for _ in range(3000):
        truth = truth_model.simulate_step(truth, P0, OUT, wind_speed=0.0, precipitation=0.0, solar_radiation=0.0,
                                          dt_hours=DT, hour_of_day=1.0)
    truth = replace(truth, room_temperature=truth.upper_floor_temperature)
    t = dt_util.now().replace(hour=1, minute=0, second=0, microsecond=0)
    spent.clear()
    replays.clear()
    prev, worst = None, SCALE
    for i in range(N):
        if RESTART and i and i % RESTART == 0:
            coord = setup(coord)
        read(hass, "sensor.outdoor", OUT)
        if POWER_ENT:
            hass.states.set("sensor.power", FakeState(str(P), attributes={"unit_of_measurement": "kW"}))
        read(hass, "sensor.indoor", truth.upper_floor_temperature)
        if lower:
            read(hass, "sensor.lower", truth.lower_floor_temperature)
        dt_util.freeze(t)
        if ORACLE and learners_of(coord)._last_house_sample is not None and prev is not None:
            learners_of(coord)._last_house_sample = replace(learners_of(coord)._last_house_sample, slab_temperature=prev.slab_temperature)
        coord._current_action = {"power": P}
        asyncio.run(coord._update_current_state())
        worst = max(worst, learners_of(coord).house_heat_loss_scale, key=lambda v: abs(v - SCALE))
        prev = truth
        w = coord._current_weather()
        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=w[0], precipitation=w[1], solar_radiation=0.0,
                                          dt_hours=DT, hour_of_day=t.hour + t.minute / 60.0)
        truth = replace(truth, room_temperature=truth.upper_floor_temperature)
        t += timedelta(hours=DT)
    dt_util.freeze(None)
    carry = f"{1e3 * sum(spent) / len(spent):.3f}ms/{len(spent)}\treplays={len(replays)}" if spent else "-"
    print(f"CELL {name}\thouse_scale={learners_of(coord).house_heat_loss_scale:.4f}\ttruth_scale={SCALE}"
          f"\tbaseline_lower={learners_of(coord)._last_house_sample.lower_floor_temperature:.3f}"
          f"\ttrue_lower={truth.lower_floor_temperature:.3f}\ttrue_upper={truth.upper_floor_temperature:.3f}"
          f"\tslab={coord._ctx._current_state.slab_temperature:.3f}\ttrue_slab={truth.slab_temperature:.3f}\tcarry={carry}\tpower={P}\tcycles={N}\tmin_scale={worst:.4f}"
          f"\trestart_every={RESTART}\twarmup_from={P0}\toracle_slab={ORACLE}")


arm("lower", True)
arm("no_lower", False)
arm("no_lower_no_indoor", False, indoor=False)
