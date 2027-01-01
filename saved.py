"""What a tried setting answers against what the same setting saved gives: saved.py OUT.jsonl <letters>

REPO is the solve-inputs head, unpatched. For a house in one state (plain, economy, away without a return in the plan):
  card : async_simulate(ask) in the running house, its simulated cost and coldest room
  page : the ask applied to the stored settings of the running house first, then the same one path (`_price_ask` with {})
  saved: the house set up again with the setting stored, same readings and state, its own plan. That is the truth.
"""
import json
import os
import sys

sys.path.insert(0, os.environ["STUDY"])
from contextlib import contextmanager
from dataclasses import replace

from wlib import *
from heatpump_optimizer import away as away_mode
from heatpump_optimizer import whatif
from asks import change

#: page name -> what the card's action calls it, and what it is stored as
SIM = {"min_temperature": "min_temp", "comfort_temp_night": "comfort_temp_night", "comfort_weight": "comfort_weight",
       "dhw_min_temperature": "dhw_min_temperature", "dhw_setpoint": "dhw_setpoint"}


@contextmanager
def inline():
    async def solved(_hass, o, i):
        return optimize_in_process(o, i)

    async def off(_hass, fn, *a):
        return fn(*a)
    real = cm._await_optimize, cm._await_off_loop
    cm._await_optimize, cm._await_off_loop = solved, off
    try:
        yield
    finally:
        cm._await_optimize, cm._await_off_loop = real


async def ready(coord, state):
    await coord._update_current_state()
    if state == "economy":
        await coord.async_set_mode("economy", refresh=False)
    if state == "away":
        coord._away_state = away_mode.AwayState(active=True, override_active=True, source="override", target_temperature=16.0, setback_temperature=16.0, dhw_min_temperature=35.0)
    await coord.async_run_optimization()
    assert coord._away_state.active == (state == "away"), "the solve must have planned the state asked for"


def sees(a):
    return dict(cost=a.get("simulated_cost"), delta=a.get("cost_delta"), low=a.get("min_room_temperature"), error=a.get("error"))


@contextmanager
def as_saved(coord, ch):
    """The running house with ``ch`` stored: its own hubs rebuilt from the changed options, nothing else touched."""
    ctx = cm._ctx_of(coord)
    was = ctx._opt_config, ctx._thermal_params
    other = coordinator(h, ch)
    o = cm._ctx_of(other)
    ctx._opt_config, ctx._thermal_params = o._opt_config, o._thermal_params
    try:
        yield
    finally:
        ctx._opt_config, ctx._thermal_params = was


if __name__ == "__main__":
    f = open(sys.argv[1], "a")
    for letter in sys.argv[2]:
        h = next(x for x in HOUSES if x.startswith(letter))
        cfg = HOUSES[h]["cfg"]
        for state in ("plain", "economy", "away"):
            for name in ("restated lowest", "lowest +1", "lowest -1", "night +1", "strict x3", "water need +5"):
                if "water" in name and "dhw_tank_volume" not in cfg:
                    continue
                ch = {"min_temperature": 19.0} if name.startswith("restated") else change(cfg, name)
                if refused(h, ch):
                    continue

                async def go():
                    live = coordinator(h)
                    await ready(live, state)
                    card = await live.async_simulate({SIM[k]: v for k, v in ch.items()}, limited=False)
                    with as_saved(live, ch):
                        page = await live.async_simulate({}, limited=False)
                    there = coordinator(h, ch)
                    await ready(there, state)
                    return card, page, there._optimization_result

                with inline():
                    try:
                        card, page, r = asyncio.run(go())
                        row = dict(card=sees(card), page=sees(page), saved=dict(cost=round(r.predicted_cost, 2), low=round(facts(r)["low"], 2)))
                    except Exception as e:  # noqa: BLE001
                        row = dict(error=f"{type(e).__name__}: {e}"[:200])
                f.write(json.dumps(dict(house=h, state=state, ask=name, **row)) + "\n")
                f.flush()
