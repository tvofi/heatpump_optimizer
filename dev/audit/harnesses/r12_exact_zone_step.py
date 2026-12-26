#!/usr/bin/env python3
"""R12-ONE-ENGINE-P2: closed plans of houses with stored zone groups, the exact zone step against the backward-Euler step it replaced.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py run OUT.jsonl PART/OF ROWS [VARIANTS]
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py read OUT.jsonl...
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py time GROUPS...
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py follow OUT.jsonl HOUSE STEPS VARIANTS [LOSS]
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py live OUT.jsonl HOUSE STEPS DRAWS LOSS [ARMS]
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py refine HOUSE VARIANTS

``run`` takes the first ROWS (``all``) of the installs of ``tests/plant_cells.py`` that between them meet every option level of its population, gives each stored zone groups, lets a thermostat run the
house for five days, solves a day with either step, and plays both plans in one plant of 30 s steps. That plant moves by the OLD step, so its
rounding of time favours the old plan if any. A row's number is the product's own objective of the plan in that plant: the bill, the comfort terms
at the product's weights, starts and end heat. VARIANTS solves run at prices moved by a millionth, both arms on the same ones: their spread is the null.
A stored key that changes neither the solver's parameters nor its settings is named; a row whose groups were not read is refused.
``read`` marks a row worse when the new step's mean rises over the old one's by more than the spread of either arm, and names houses whose numbers
are the same. ``time`` prints the CPU seconds of a whole solve for that many groups under either step.
``follow`` lives a day of a ``FOLLOWED`` house in the same plant, planning anew from the plant's state every STEPS quarter-hours (2 is the product's
own interval, 8 the form's longest), and scores what was run; its lines are ``read``'s rows. The plant loses LOSS times what is planned.
HOUSE is a name of ``FOLLOWED``, or NAME:SEED for that plant with other groups. VARIANTS is a count, or FIRST-END for further draws of the same day, which ``read`` joins to the earlier ones.
``live`` is ``follow`` as the product runs it. The house is a real coordinator with its stored groups: at every plan it closes the interval,
replays it, learns the loss of the house (``_async_learn_interval``) and carries the slabs no thermometer reads; the next plan starts from the
air it measured, those slabs and the loss it learned. It has done so through ``SETTLE`` days of a thermostat in the same plant before the day
that counts. ARMS, joined by commas, are of ``LAWS``; ``old/4`` is the old step cut in 4, the draw through the valve too.
``refine`` plans one day with either step, whole and cut in 2 or 4, and plays it in plants that lose 0.9 to 1.1 times the plan. A lead the old step
loses as it is cut finer is its own error, not a better plan.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import dataclasses
import json
import random
import sys
import time
import warnings
from datetime import datetime, timedelta
from types import SimpleNamespace


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests" / "hastub"), str(ROOT / "custom_components")]
import numpy as np  # noqa: E402
import plant_cells  # noqa: E402
from profiles import prices as price_day, solve_inputs, weather as weather_day  # noqa: E402

from harness import FakeEntry, FakeHass  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import optimizer as O, thermal_model as TM, zone_learning as ZL, zone_physics as ZP  # noqa: E402
from heatpump_optimizer import coordinator as CM  # noqa: E402
from heatpump_optimizer.zone_groups import ZoneGroupSpec, serialize_zone_groups, with_zone_temperatures  # noqa: E402

START, N, CUT = datetime(2026, 1, 15), 96, 30
NEW = ZP.build_step_operators, ZP.step_air_slab


@dataclasses.dataclass(frozen=True)
class _Euler:
    s_inv: np.ndarray
    alpha: np.ndarray
    k_eff: np.ndarray
    beta: np.ndarray
    zones: object
    u_eff: np.ndarray
    dt: float


def _euler_build(zones, u_eff, dt):
    held = np.where(zones.is_slab, zones.c_slab + dt * zones.k_slab, 1.0)
    k_eff = zones.k_slab * zones.c_slab / held
    diagonal = zones.c_air + dt * (u_eff + zones.conductance.sum(axis=1) + k_eff)
    s_inv = np.linalg.inv(diagonal[..., None] * np.eye(len(zones.c_air)) - dt * zones.conductance)
    return _Euler(s_inv, dt * zones.k_slab / held, k_eff, np.where(zones.is_slab, dt / held, 0.0), zones, u_eff, dt)


def _euler_step(ops, i, air, slab, emitter_kw, free_kw, outdoor):
    held = ops.zones.c_air * air + ops.dt * (
        ops.u_eff[i] * outdoor + ops.k_eff * slab + np.where(ops.zones.is_slab, ops.alpha, 1.0) * emitter_kw + free_kw)
    new_air = np.einsum("bk,kj->bj", held, ops.s_inv[i])
    return new_air, (1.0 - ops.alpha) * slab + ops.alpha * new_air + ops.beta * emitter_kw


OLD = _euler_build, _euler_step


SUBSTEPS = ZP.nzone_substeps
#: The arms of ``live``: a step, and into how many it is cut.
LAWS = {"old": (OLD, 1), "new": (NEW, 1), "old/4": (OLD, 4), "new/4": (NEW, 4)}


def use(law, cut=1):
    ZP.build_step_operators, ZP.step_air_slab = law
    ZP.nzone_substeps = SUBSTEPS if cut == 1 else lambda *a: cut * SUBSTEPS(*a)


class Fine(TM.ThermalModel):
    """The product's plant with each step cut in ``CUT``."""

    def simulate_trajectory_batch(self, initial_state, power_matrix, weather, **kw):
        a = np.asarray(power_matrix, dtype=float)
        n = a.shape[1]

        def cut(x):
            return None if x is None else np.repeat(np.asarray(x)[:n], CUT, axis=0)

        w = dataclasses.replace(weather, **{f.name: cut(getattr(weather, f.name)) for f in dataclasses.fields(weather)
                                            if isinstance(getattr(weather, f.name), (np.ndarray, list, tuple))})
        kw = {**kw, "dt_hours": kw.get("dt_hours", 0.25) / CUT,
              **{key: cut(kw[key]) for key in ("valve_targets", "step_hours") if kw.get(key) is not None}}
        out = super().simulate_trajectory_batch(initial_state, np.repeat(a, CUT, axis=1), w, **kw)
        return {k: None if v is None else v[..., ::CUT] if v.shape[-1] == n * CUT + 1
                else v.reshape(*v.shape[:-1], n, CUT).mean(axis=-1) for k, v in out.items()}


def groups(k, rng, bypass):
    """``k`` groups of one house: its mass, loss and slab shared unevenly, each on a slab by the draw; no mass under the parameters' own floor."""
    cut, out = [rng.uniform(0.5, 1.5) for _ in range(k)], []
    for i, part in enumerate(cut):
        share, slab = part / sum(cut), rng.random() < 0.5
        out.append(ZoneGroupSpec(
            f"g{i}", f"g{i}", thermal_mass_kwh_per_k=max(0.1, rng.choice((4.0, 10.0, 20.0)) * share), ua_share=share * rng.uniform(0.7, 1.3), emitter_share=share,
            emitter_kind="slab" if slab else "direct", slab_mass_kwh_per_k=8.0 * share if slab else 0.0,
            slab_transfer_kw_per_k=1.2 * share if slab else 0.0, bypasses_valve=bool(slab and bypass), area_share=share,
            solar_share=share * rng.uniform(0.2, 1.8), exposure_factor=rng.choice((0.5, 1.0)), adjacency=((f"g{i - 1}", 0.05),) if i else (),
            comfort_day_c=rng.choice((None, None, 20.0, 22.0))))
    return tuple(out)


def house(config, specs):
    stored = {**config, "zone_groups": serialize_zone_groups(specs)}
    params, cfg = TM.ThermalParameters.from_config(stored), O.OptimizationConfig.from_mapping(stored)
    if tuple(params.zone_groups) != tuple(specs):
        raise ValueError("the groups were not read")
    unread = [key for key in config if (lambda rest: TM.ThermalParameters.from_config(rest) == params and O.OptimizationConfig.from_mapping(rest) == cfg)(
        {name: value for name, value in stored.items() if name != key})]
    return params, dataclasses.replace(cfg, horizon_hours=24, time_step_minutes=15), unread


def covering():
    """The population's installs, each next one the one that adds most option levels not yet met (ties by the seeded order), until none adds any."""
    cells = list(plant_cells.cells())
    random.Random(12).shuffle(cells)
    sets, met, order = [{(key, str(value)) for key, value in config.items()} for _label, config in cells], set(), []
    while (best := max(range(len(cells)), key=lambda i: len(sets[i] - met))) is not None and sets[best] - met:
        order.append(cells[best])
        met |= sets[best]
    return order


def row(j):
    """The ``j``-th install of the covering order, with its groups, climate and prices."""
    label, config = covering()[j]
    rng = random.Random(j)
    k = (4, 1, 2, 3)[j % 4]
    bypass = config.get("topology_layout") == "valve_upper_direct_slab" and not config.get("wood_furnace_enabled")
    return f"{label} | {k} groups", config, groups(k, rng, bypass), rng.choice(("winter_cold", "winter_mild")), rng.choice(("winter_typical", "winter_extreme"))


def settled(params, cfg, w):
    """Where a thermostat on the house's mean leaves it after five days of this weather."""
    use(OLD)
    model = TM.ThermalModel(params)
    state = TM.ThermalState(
        room_temperature=21.0, slab_temperature=23.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, outdoor_temperature=float(w[0][0]),
        dhw_temperature=50.0, buffer_tank_temperature=50.0 if params.combi_tank_active else 38.0, dhw_hours_since_legionella=20.0,
        wood_tank_temperature=45.0 if params.wood_tank_configured else None)
    for i in range(5 * N):
        x = i % N
        kw = float(np.clip(1.0 + 2.0 * (cfg.target_temp - state.room_temperature), 0.0, params.max_electrical_power))
        state = model.simulate_step(state, kw, float(w[0][x]), wind_speed=float(w[1][x]), precipitation=float(w[2][x]), solar_radiation=float(w[3][x]))
    tanks = {} if params.combi_tank_active else {"dhw_temperature": 50.0}
    return dataclasses.replace(state, dhw_hours_since_legionella=20.0, **tanks,
                               wood_tank_temperature=45.0 if params.wood_tank_configured else None)


SEEN = []
_real = O.HeatPumpOptimizer._solve_objectives


def _spy(self, h):
    SEEN[:] = [h]
    return _real(self, h)


def solve(law, problem, variant=0):
    params, cfg, state, px, w = problem
    use(law)
    moved = px * (1.0 + 1e-6 * np.random.default_rng(variant).uniform(-1, 1, len(px)) * (variant > 0))
    opt = O.HeatPumpOptimizer(TM.ThermalModel(params), cfg)
    t = time.process_time()
    got = opt.optimize(inputs=solve_inputs(initial_state=state, prices=moved, outdoor_temps=w[0], wind_speeds=w[1], precipitation=w[2],
                                           solar_radiation=w[3], start_time=START))
    return got, time.process_time() - t, SEEN[0]


def judge(plan, h, problem):
    params, cfg, _state, px, _w = problem
    use(OLD)
    model = Fine(params)
    opt = O.HeatPumpOptimizer(model, cfg)
    space = np.asarray(plan.power_schedule, float)
    hot = np.asarray(plan.dhw_power_schedule, float) if len(plan.dhw_power_schedule or ()) else np.zeros(N)
    valve = np.asarray(plan.valve_target_schedule, float) if len(plan.valve_target_schedule or ()) else None
    h = dataclasses.replace(h, prices=px, valve_targets=valve)
    traj, objective = _real(opt, h)[:2]
    run = traj(space, None, hot if params.dhw_enabled else None)
    room, tank = np.asarray(run[0])[1:], np.asarray(plan.dhw_temp_trajectory or [99.0], float)
    return {"number": float(objective(space, hot if params.dhw_enabled else None)), "bill": 0.25 * float(((space + hot) * px).sum()),
            "cold_kh": 0.25 * float(np.maximum(cfg.min_temp - room, 0.0).sum()), "hot_kh": 0.25 * float(np.maximum(room - cfg.max_temp, 0.0).sum()),
            "dhw_min_c": float(tank.min()) if params.dhw_enabled else None, "miss_k": float(np.abs(np.asarray(plan.room_temp_trajectory, float)[-N:] - room).max())}


def problem_of(config, specs, climate, price):
    params, cfg, unread = house(config, specs)
    w = [np.asarray(x, float)[:N] for x in weather_day(climate, START)]
    return (params, cfg, settled(params, cfg, w), np.asarray(price_day(price, START), float)[:N], w), unread


def run(out, part, rows, variants=5):
    O.HeatPumpOptimizer._solve_objectives = _spy
    k, of = map(int, part.split("/"))
    with open(out, "a", encoding="utf-8") as f:
        for j in range(k, len(covering()) if rows == "all" else int(rows), of):
            label, *how = row(j)
            d = {"row": j, "label": label, "climate": how[2]}
            try:
                problem, d["unread"] = problem_of(*how)
                p = problem[0]
                d |= {"valve": p.mixing_valve_mode, "dhw": p.dhw_enabled, "combi": bool(p.combi_tank_active), "wood": p.wood_tank_configured, "k": len(p.zone_groups)}
                h = None
                for v in range(int(variants)):
                    for name, law in (("old", OLD), ("new", NEW)):
                        plan, cpu, seen = solve(law, problem, v)
                        h = h or seen
                        d.setdefault(name, []).append({"cpu": round(cpu, 2), "status": str(plan.status)[:30], **judge(plan, h, problem)})
            except Exception as err:  # noqa: BLE001 - a row that cannot run is a row of the report
                d["error"] = f"{type(err).__name__}: {err}"[:300]
            print(json.dumps(d), file=f, flush=True)


#: Houses without hot water, whose tanks and rooms the plant alone moves.
FOLLOWED = {"no valve": {}, "valve": {"mixing_valve_mode": "smart_write", "buffer_tank_volume": 300.0},
            "direct slab": {"topology_layout": "valve_upper_direct_slab", "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0}}


def follow(out, name, steps, variants=5, loss=1.0):
    O.HeatPumpOptimizer._solve_objectives = _spy
    every = int(steps)
    name, _, seed = name.partition(":")
    problem, unread = problem_of(FOLLOWED[name], groups(4, random.Random(int(seed or 4)), name == "direct slab"), "winter_cold", "winter_typical")
    params, cfg, start, px, w = problem
    lossy = dataclasses.replace(params, house_heat_loss_scale=params.house_heat_loss_scale * float(loss))
    fine = Fine(lossy)
    d = {"row": 1000 + 10000 * int(seed or 0) + 10 * list(FOLLOWED).index(name) + every + round(1000 * (float(loss) - 1.0)), "label": f"{name}{seed and f' (house {seed})'}, followed, planned every {every * 15} min, losing {loss} times the plan", "unread": unread,
         "valve": params.mixing_valve_mode, "dhw": False}
    h = None
    first, end = map(int, str(variants).split("-")) if "-" in str(variants) else (0, int(variants))
    for v in range(first, end):
        for arm, law in (("old", OLD), ("new", NEW)):
            state, space, valve, cpu = start, np.zeros(N), np.full(N, np.nan), 0.0
            for at in range(0, N, every):
                ahead = (params, cfg, state, np.roll(px, -at), [np.roll(x, -at) for x in w])
                use(law)
                moved = ahead[3] * (1.0 + 1e-6 * np.random.default_rng(1000 * v + at).uniform(-1, 1, N) * (v > 0))
                opt = O.HeatPumpOptimizer(TM.ThermalModel(params), cfg)
                t = time.process_time()
                plan = opt.optimize(inputs=solve_inputs(initial_state=state, prices=moved, outdoor_temps=ahead[4][0], wind_speeds=ahead[4][1],
                                                        precipitation=ahead[4][2], solar_radiation=ahead[4][3], start_time=START + timedelta(hours=at / 4)))
                cpu, h = cpu + time.process_time() - t, h or SEEN[0]
                space[at:at + every] = np.asarray(plan.power_schedule, float)[:every]
                targets = np.asarray(plan.valve_target_schedule, float)[:every] if len(plan.valve_target_schedule or ()) else np.full(every, np.nan)
                valve[at:at + every] = targets
                use(OLD)
                run = fine.simulate_trajectory_batch(
                    state, space[None, at:at + every], TM.WeatherSeries(outdoor_temps=w[0][at:at + every], wind_speeds=w[1][at:at + every],
                                                                        precipitation=w[2][at:at + every], solar_radiation=w[3][at:at + every]),
                    dt_hours=0.25, valve_targets=None if np.isnan(targets).any() else targets)
                state = dataclasses.replace(with_zone_temperatures(params, state, run["zone_air"][0, :, -1], run["zone_slab"][0, :, -1]),
                                            buffer_tank_temperature=float(run["buffer"][0, -1]), outdoor_temperature=float(w[0][(at + every) % N]))
            lived = SimpleNamespace(power_schedule=space, dhw_power_schedule=(), dhw_temp_trajectory=None, room_temp_trajectory=np.zeros(N),
                                    valve_target_schedule=() if np.isnan(valve).any() else valve)
            d.setdefault(arm, []).append({"cpu": round(cpu, 2), "status": "followed", **judge(lived, h, (lossy, *problem[1:])), "miss_k": 0.0})
    with open(out, "a", encoding="utf-8") as f:
        print(json.dumps(d), file=f, flush=True)


#: Days of a thermostat before the day ``live`` scores: the learner takes 2 % of its error an interval, so it has found the loss to 1 % at the
#: longest interval too (1.089 of 1.1, and 1.0995 at 30 minutes).
SETTLE = 12


class Live:
    """One house on the product's coordinator, in a plant of its own that loses more than the coordinator was told."""

    def __init__(self, stored, params, cfg, every, plant, state, w):
        self.w, self.plant, self.state, self.every, self.at = w, plant, state, every, 0
        self.coord = CM.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={
            **stored, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", "optimization_interval": 15 * every}))
        own = dataclasses.replace(self.coord._opt_config, horizon_hours=24, time_step_minutes=15)
        if tuple(self.coord._thermal_params.zone_groups) != tuple(params.zone_groups) or own != cfg:
            raise ValueError("the coordinator does not hold the stored configuration")
        self.told = self.coord._thermal_params.house_heat_loss_base
        self.known = dataclasses.replace(state, zone_slab_temperatures=None)
        self.read(0.0)

    def read(self, kw):
        """The cycle at this instant: its readings, the interval's learners, and the state the next plan starts from."""
        coord, x = self.coord, self.at % N
        dt_util.freeze(START + timedelta(hours=self.at / 4))
        params = coord._thermal_params
        now = dataclasses.replace(
            self.state, outdoor_temperature=float(self.w[0][x]), solar_radiation=float(self.w[3][x]),
            zone_slab_temperatures=self.known.zone_slab_temperatures, slab_temperature=self.known.slab_temperature)
        ZL.watch_of(coord, params).observe(now, params, list(self.state.zone_temperatures), ())
        coord._current_state, coord._current_action = now, {"power": kw, "dhw_power": 0.0}
        coord._weather_forecast = [{"wind_speed": float(self.w[1][x]), "precipitation": float(self.w[2][x])}]
        fields = asyncio.run(coord._async_learn_interval(self.known, slab_unsensed=True))
        self.known = dataclasses.replace(now, **{key: value for key, value in fields.items() if value is not None})
        coord._current_state = self.known
        coord._refresh_model_corrections()

    def move(self, powers, targets, law):
        """The plant lives ``powers``, by 30 s steps; then the coordinator reads it, by its own step."""
        i = np.arange(self.at, self.at + len(powers)) % N
        use(OLD)
        run = self.plant.simulate_trajectory_batch(
            self.state, np.asarray(powers, float)[None], TM.WeatherSeries(**dict(zip(
                ("outdoor_temps", "wind_speeds", "precipitation", "solar_radiation"), (x[i] for x in self.w)))), dt_hours=0.25, valve_targets=targets)
        self.at += len(powers)
        self.state = dataclasses.replace(
            with_zone_temperatures(self.plant.params, self.state, run["zone_air"][0, :, -1], run["zone_slab"][0, :, -1]),
            buffer_tank_temperature=float(run["buffer"][0, -1]))
        use(*law)
        self.read(float(np.mean(powers)))

    def scale(self):
        p = self.coord._thermal_params
        return p.house_heat_loss_scale * p.house_heat_loss_base / self.told


async def _here(_hass, job, *args):
    """The replay in this process: the product's worker imports the step of its own, so either arm would learn by the new one."""
    return job(*args)


def live(out, name, steps, draws, loss, arms="old,new"):
    O.HeatPumpOptimizer._solve_objectives, CM._await_off_loop = _spy, _here
    every, loss = int(steps), float(loss)
    kind, _, seed = name.partition(":")
    specs = groups(4, random.Random(int(seed or 4)), kind == "direct slab")
    problem, unread = problem_of(FOLLOWED[kind], specs, "winter_cold", "winter_typical")
    params, cfg, start, px, w = problem
    lossy = dataclasses.replace(params, house_heat_loss_scale=params.house_heat_loss_scale * loss)
    h = solve(OLD, (lossy, *problem[1:]))[2]  # the one ruler of every arm and draw: the day as the plant itself would be planned
    first, end = map(int, draws.split("-")) if "-" in draws else (0, int(draws))
    for v in range(first, end):
        d = {"row": 100000 + 10000 * int(seed or 0) + 10 * list(FOLLOWED).index(kind) + every + round(1000 * (loss - 1.0)), "unread": unread, "draw": v,
             "label": f"{kind} (house {seed or 4}), live, planned every {every * 15} min, losing {loss} times the plan", "valve": params.mixing_valve_mode, "dhw": False}
        for arm in arms.split(","):
            law = LAWS[arm]
            use(*law)
            house_ = Live({**FOLLOWED[kind], "zone_groups": serialize_zone_groups(specs)}, params, cfg, every, Fine(lossy), start, w)
            while house_.at < SETTLE * N:
                kw = float(np.clip(1.0 + 2.0 * (cfg.target_temp - house_.state.room_temperature), 0.0, params.max_electrical_power))
                house_.move([kw] * every, None, law)
            began, scale, space, valve, cpu = house_.state, house_.scale(), [], [], 0.0
            for at in range(0, N, every):
                use(*law)
                moved = np.roll(px, -at) * (1.0 + 1e-6 * np.random.default_rng(1000 * v + at).uniform(-1, 1, N) * (v > 0))
                ahead = [np.roll(x, -at) for x in w]
                t = time.process_time()
                plan = O.HeatPumpOptimizer(TM.ThermalModel(house_.coord._thermal_params), cfg).optimize(inputs=solve_inputs(
                    initial_state=house_.known, prices=moved, outdoor_temps=ahead[0], wind_speeds=ahead[1], precipitation=ahead[2],
                    solar_radiation=ahead[3], start_time=START + timedelta(hours=at / 4)))
                cpu += time.process_time() - t
                powers = np.asarray(plan.power_schedule, float)[:every]
                targets = np.asarray(plan.valve_target_schedule, float)[:every] if len(plan.valve_target_schedule or ()) else None
                space.extend(powers)
                valve.extend([] if targets is None else targets)
                house_.move(powers, targets, law)
            lived = SimpleNamespace(power_schedule=space, dhw_power_schedule=(), dhw_temp_trajectory=None, room_temp_trajectory=np.zeros(N),
                                    valve_target_schedule=valve)
            d[arm] = [{"cpu": round(cpu, 2), "status": "live", **judge(lived, h, (lossy, cfg, began, px, w)), "miss_k": 0.0,
                       "scale": [round(scale, 4), round(house_.scale(), 4)]}]
        with open(out, "a", encoding="utf-8") as f:
            print(json.dumps(d), file=f, flush=True)


def refine(name, variants=4):
    global CUT
    O.HeatPumpOptimizer._solve_objectives = _spy
    kind, _, seed = name.partition(":")
    problem, _ = problem_of(FOLLOWED[kind], groups(4, random.Random(int(seed or 4)), kind == "direct slab"), "winter_cold", "winter_typical")
    params, whole, h, plant_cut = problem[0], TM.ThermalModel, None, CUT
    losses = (0.9, 1.0, 1.05, 1.1)
    for label, law, cut in (("old", OLD, 1), ("new", NEW, 1), ("old, cut in 2", OLD, 2), ("old, cut in 4", OLD, 4), ("new, cut in 4", NEW, 4)):
        got = []
        for v in range(int(variants)):
            CUT, TM.ThermalModel = cut, Fine if cut > 1 else whole
            try:
                plan, _cpu, seen = solve(law, problem, v)
            finally:
                CUT, TM.ThermalModel = plant_cut, whole
            h = h or seen
            got.append([judge(plan, h, (dataclasses.replace(params, house_heat_loss_scale=params.house_heat_loss_scale * loss), *problem[1:]))["number"]
                        for loss in losses])
        print(f"{name}, planned by {label}: losing {losses} times the plan, mean {np.round(np.mean(got, axis=0), 2).tolist()} "
              f"spread {np.round(np.ptp(got, axis=0), 2).tolist()}", flush=True)


def read(*paths):
    joined = {}
    for d in (json.loads(line) for path in paths for line in open(path, encoding="utf-8")):
        same = joined.setdefault(d["row"], d)
        for arm in ("old", "new") if same is not d else ():
            same[arm] += d[arm]
    rows = sorted(joined.values(), key=lambda d: d["row"])
    print("| row | setup | valve | number old | new - old | spread old / new | cold K.h old / new | hot K.h old / new | plan off by, K old / new | verdict |\n" + "|---" * 10 + "|")
    tally, seen, cpu = {}, {}, []
    for d in rows:
        if "error" in d:
            tally["error"] = tally.get("error", 0) + 1
            print(f"| {d['row']} | {d['label']} | | {d['error']} |")
            continue
        got = {a: {key: np.array([x[key] for x in d[a]], float) for key in ("number", "cold_kh", "hot_kh", "miss_k", "cpu", "bill")} for a in ("old", "new")}
        gap = got["new"]["number"].mean() - got["old"]["number"].mean()
        spread = [float(np.ptp(got[a]["number"])) for a in ("old", "new")]
        tanks = [min(x["dhw_min_c"] for x in d[a]) if d["dhw"] else 0.0 for a in ("old", "new")]
        verdict = "equal" if abs(gap) <= max(*spread, 1e-9) else "worse" if gap > 0 else "better"
        verdict += " HOT WATER" if tanks[1] < tanks[0] - 0.5 else ""
        tally[verdict] = tally.get(verdict, 0) + 1
        cpu.append(got["new"]["cpu"].mean() / got["old"]["cpu"].mean())
        key = tuple(x["number"] for x in d["old"])
        if key in seen:
            print(f"SUSPECT: rows {seen[key]} and {d['row']} are different houses with the same numbers")
        seen[key] = d["row"]
        pair = " | ".join(f"{got['old'][n].mean():.3f} / {got['new'][n].mean():.3f}" for n in ("cold_kh", "hot_kh", "miss_k"))
        print(f"| {d['row']} | {d['label']} | {d['valve']} | {got['old']['number'].mean():.3f} | {gap:+.4f} | {spread[0]:.4f} / {spread[1]:.4f} | {pair} | {verdict} |")
    good = [d for d in rows if "error" not in d]
    print("rows", len(rows), tally)
    for name in ("number", "bill", "cold_kh", "hot_kh"):
        print(f"sum {name}: old {sum(np.mean([x[name] for x in d['old']]) for d in good):.3f} new {sum(np.mean([x[name] for x in d['new']]) for d in good):.3f}")
    print(f"solve time new / old, median {np.median(cpu):.2f}; longest new solve {max(x['cpu'] for d in good for x in d['new']):.1f} s")
    print("keys neither step's solve reads:", sorted({key for d in good for key in d["unread"]}))


def timing(*counts):
    for k in map(int, counts):
        for label, config in (("no valve", {}), ("valve, 300 L", {"mixing_valve_mode": "smart_write", "buffer_tank_volume": 300.0})):
            problem, _ = problem_of(config, groups(k, random.Random(k), False), "winter_cold", "winter_typical")
            O.HeatPumpOptimizer._solve_objectives = _spy
            cpu = {name: min(solve(law, problem)[1] for _ in range(2)) for name, law in (("old", OLD), ("new", NEW))}
            print(f"{k} groups, {label}: old {cpu['old']:.1f} s, new {cpu['new']:.1f} s, ratio {cpu['new'] / cpu['old']:.2f}", flush=True)
    print(f"RESULT thread_factor={time.process_time() / time.thread_time():.2f}")


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    modes = {"run": run, "follow": follow, "live": live, "refine": refine, "read": read, "time": timing}
    if len(sys.argv) < 3 or sys.argv[1] not in modes:
        sys.exit(__doc__)
    modes[sys.argv[1]](*sys.argv[2:])
