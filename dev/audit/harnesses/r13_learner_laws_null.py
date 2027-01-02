#!/usr/bin/env python3
"""What every kind of house learns on healthy inputs, for a tree-to-tree comparison (R13-LEARNER-LAWS's null control).

Four days of half-hour cycles through the production learners (``_record_accuracy``,
``DhwProfileLearner.async_learn_dynamics``, ``ThermalLearning.async_learn_buffer`` and
``track_comfort``) in 64 houses: one or two zones x no tank, a buffer, two joined tanks
or two separate ones x the four valve modes x hot water on or off. Every sensor moves each
interval, so no rule the group changed has anything to say: the two trees' files
differ in no key but ``updated_at``. Left out: ``drift_days``, the drift watch's new record,
and the sun's moments, which are kept in other units; its scale is compared apart.

Run in each tree, then compare:

    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r13_learner_laws_null.py OUT.json
    python3 dev/audit/harnesses/r13_learner_laws_null.py --compare BASE.json HEAD.json

EXPECTED RESULT houses=64
EXPECTED RESULT houses_with_coupling_samples=6
"""
from __future__ import annotations

import os

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

import asyncio
import itertools
import json
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS


def compare(base_path: str, head_path: str) -> None:
    def leaves(value, path=""):
        if isinstance(value, dict):
            for key, inner in value.items():
                yield from leaves(inner, f"{path}/{key}")
        else:
            yield path, value

    with open(base_path, encoding="utf-8") as one, open(head_path, encoding="utf-8") as two:
        base, head = (dict(leaves(json.load(f))) for f in (one, two))
    sun = {k for k in set(base) | set(head) if "/solar_aperture/" in k}
    moved = sorted(k for k in (set(base) | set(head)) - sun if base.get(k) != head.get(k) and not k.endswith("/updated_at"))
    scales = [abs(base[k] - head[k]) for k in sun if k.endswith("/scale")]
    print(f"leaves={len(set(base) - sun)} {moved[:10]}")
    print(f"RESULT leaves_differing={len(moved)}")
    print(f"RESULT sun_scale_moved_max={max(scales):.3f}")


async def _quiet(*_args, **_kwargs):
    return None


def _config(two: bool, tank: str, valve: str, dhw: bool) -> dict:
    config = dict(two_zone_mode="on" if two else "off", dhw_enabled=dhw, mixing_valve_mode=valve, power_entity="sensor.kw",
                  indoor_temp_entity="sensor.in", outdoor_temp_entity="sensor.out",
                  solar_aperture_learning_enabled=True, curve_learning_enabled=True)
    if dhw:
        config["dhw_temp_entity"] = "sensor.tank"
    if tank != "none":
        config.update(buffer_tank_volume=300.0, buffer_tank_temp_entity="sensor.buf")
    if tank in ("joined", "separate"):
        config.update(wood_furnace_enabled=True, wood_tank_volume=500.0, wood_tank_top_entity="sensor.wt",
                      wood_tank_bottom_entity="sensor.wb", topology_layout="two_tank_4way", tank_coupling=tank,
                      pump_inlet="joining_pipe")
    return config


def _house(config: dict) -> dict:
    import numpy as np
    import homeassistant.util.dt as dt
    from heatpump_optimizer import draw_range
    from plants import _t2_coord, learners_of

    c = _t2_coord(**config)
    learners, hot_water, state, rng = learners_of(c), c._dhw_learner, c._ctx._current_state, np.random.default_rng(4)
    learners.async_save = hot_water.async_save_profile = hot_water.async_save_draws = _quiet
    c._learning_frozen = lambda *_a, **_k: None
    tank, buffer, wood, real, bands = 54.0, 45.0, 55.0, dt.now, []
    try:
        for i in range(48 * 4):
            now = datetime(2026, 1, 5, tzinfo=timezone.utc) + timedelta(minutes=30 * i)
            dt.now = lambda now=now: now
            heat, slot = i % 12 < 4, i % 48
            ask = (1.0, 1.6, 2.4, 3.0)[(i // 2) % 4] if heat else 0.0
            charge = 2.0 if slot == 30 and config["dhw_enabled"] else 0.0
            c._current_action = {"mode": "auto", "power": ask, "dhw_power": charge}
            c._measured_power = (ask + charge) * rng.uniform(0.97, 1.03) if ask + charge else 0.06
            tank = min(tank + 9 * (charge > 0), 58) - (0.11 + (2.0 if slot in (14, 38) else 0.0))
            tank = 54.0 if tank < 40 else tank
            buffer, wood = min(buffer + 2.5 * heat, 55) - (0.45 + 0.004 * i % 0.05), wood - 0.07
            state.room_temperature = 21 + 0.3 * float(np.sin(i / 7))
            state.outdoor_temperature = 1 + 4 * float(np.sin(i / 24))
            state.solar_radiation = float(max(0, 500 * np.sin((slot - 16) / 16 * np.pi))) if 16 < slot < 32 else 0.0
            state.buffer_tank_temperature, state.dhw_temperature = buffer, tank
            state.wood_tank_temperature = wood if "wood_tank_volume" in config else None
            learners.flow_bias.last_supply_c, c._dhw_temperature = 40.0 + ask * 3, tank

            async def cycle() -> None:
                if config["dhw_enabled"]:
                    await hot_water.async_learn_dynamics(float(tank))
                if "buffer_tank_temp_entity" in config:
                    await learners.async_learn_buffer(float(buffer))
                c._record_accuracy()
                settle = getattr(learners.flow_bias.coupling, "async_settle", None)
                if settle is not None:
                    async def inline(fn, *args):
                        return fn(*args)
                    await settle(inline)

            asyncio.run(cycle())
            learners.track_comfort(now)
            if slot == 47:
                bands.append(draw_range.solve_band(c._accuracy.draw, c._ctx._thermal_params,
                                                   NS(plan_writes_power=lambda: False), now.timestamp()).as_dict())
    finally:
        dt.now = real
    accuracy, params = c._accuracy.as_dict(), c._ctx._thermal_params
    accuracy.pop("drift_days", None)
    return {"thermal": learners.payload(), "hot_water": hot_water.payload(), "draws": hot_water.draws_payload(),
            "accuracy": accuracy, "bands": dict(enumerate(bands)), "flow": learners.flow_bias.as_dict(),
            "asks": draw_range.ask_evidence(c._accuracy.draw), "floor": draw_range.power_floor_kw(c._accuracy.draw, params)}


def main() -> None:
    if "--compare" in sys.argv:
        compare(*sys.argv[2:4])
        return
    from heatpump_optimizer import mixing_valve

    out = {"/".join(map(str, cell)): _house(_config(*cell)) for cell in itertools.product(
        (False, True), ("none", "buffer", "joined", "separate"), mixing_valve.MODES, (False, True))}
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8") as f:
            json.dump(out, f, default=str, sort_keys=True)
    print(f"RESULT houses={len(out)}")
    print(f"RESULT houses_with_coupling_samples={sum(1 for house in out.values() if house['flow'].get('coupling'))}")


if __name__ == "__main__":
    main()
