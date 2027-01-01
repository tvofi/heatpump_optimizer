"""The page's own path, `async_try` of the prototype, end to end in the integration's coordinator: page.py OUT.jsonl <letters> <part,..>

  null  : nothing asked 0, 15, 30 and 45 minutes after the plan; the action of today beside it
  saved : a tried setting against the house set up again with it stored, whole solves, at home, in economy and away
  turn  : asks that overtake each other and a background what-if, with the real worker process
"""
import json
import os
import sys
import time

sys.path.insert(0, os.environ["STUDY"])
from wlib import *
from asks import change
from saved import SIM, inline, ready, sees
from heatpump_optimizer import optimizer as om, solve_gate, whatif

om.KNOBS.update(cont=True, hold="plan", arms=1, seeds=0)
STORED = {**SIM, "compressor_cycling_cost": "cycling_cost"}
ask = lambda ch: {STORED[k]: v for k, v in ch.items()}


def nulls(h):
    coord = coordinator(h)
    with inline():
        asyncio.run(ready(coord, "plain"))
        for m in (0, 15, 30, 45):
            dt_util.freeze(DAY + timedelta(hours=6, minutes=m))
            old = asyncio.run(coord.async_simulate({}, limited=False))
            new = asyncio.run(coord.async_try({}))
            restated = asyncio.run(coord.async_try({"min_temp": 19.0}))
            yield dict(part="null", house=h, minutes=m, plan=old.get("baseline_cost"), today=old.get("cost_delta"), page=round(new["then"]["cost"] - new["now"]["cost"], 2), more=new["more"], restated_more=restated["more"],
                       restated=round(restated["then"]["cost"] - restated["now"]["cost"], 2), restated_low=round(restated["then"]["coldest"] - restated["now"]["coldest"], 2))


def saves(h):
    cfg = HOUSES[h]["cfg"]
    for state in os.environ.get("STATES", "plain,economy,away").split(","):
        for name in ("restated", "lowest +1", "lowest -1", "night +1", "strict x3", "start cost 1", "water need +5"):
            if "water" in name and "dhw_tank_volume" not in cfg:
                continue
            ch = {"min_temperature": 19.0} if name.startswith("restated") else change(cfg, name)
            if refused(h, ch):
                continue

            async def go():
                live, there = coordinator(h), coordinator(h, ch)
                await ready(live, state)
                card = None if "compressor_cycling_cost" in ch else sees(await live.async_simulate(ask(ch), limited=False))
                page = await live.async_try(ask(ch), whole=True)
                await ready(there, state)
                r = there._optimization_result
                return dict(now=live._optimization_result.predicted_cost, card=card, page=page.get("error") or [page["then"]["cost"], page["then"]["coldest"]],
                            saved=[round(r.predicted_cost, 2), round(facts(r)["low"], 2)])
            with inline():
                yield dict(part="saved", house=h, state=state, ask=name, **asyncio.run(go()))


def turns(h):
    """One worker process. Ten moves of a slider 50 ms apart, then a background what-if overtaken by an ask."""
    coord = coordinator(h)

    async def go():
        loop = asyncio.get_running_loop()
        coord.hass.async_add_executor_job = lambda fn, *a: loop.run_in_executor(None, fn, *a)
        await ready(coord, "plain")
        await coord.async_try({})
        t = time.monotonic()
        asks = []
        for k in range(10):
            asks.append(asyncio.ensure_future(coord.async_try({"min_temp": 17.5 + 0.1 * k})))
            await asyncio.sleep(0.05)
        got = await asyncio.gather(*asks)
        drag = round(time.monotonic() - t, 2)
        t = time.monotonic()
        alone = await coord.async_try({"min_temp": 18.2})
        single = round(time.monotonic() - t, 2)
        gate = solve_gate.gate_for(coord)

        async def background():
            async with solve_gate.what_if_time(gate, 30.0):
                gate.background_taken = True
                for _ in range(200):
                    await coord._await_whole()
        o, i, _ = None, None, None
        horizon = coord._forecast_arrays(dt_util.now())
        c, p, s = coord._solve_hubs(len(horizon.prices))
        o, i, _w = coord._whatif_solve({"min_temp": 18.0}, c, p, s, horizon, cm.plan_step_start(dt_util.now()), False, cm._capture_whatif(coord, horizon, p))
        coord._await_whole = lambda: cm._await_optimize(coord.hass, o, i)
        task = asyncio.ensure_future(background())
        await asyncio.sleep(0.5)
        t = time.monotonic()
        over = await coord.async_try({"min_temp": 18.4})
        behind = round(time.monotonic() - t, 2)
        await task
        return dict(part="turn", house=h, answered=[bool("then" in g) for g in got], last=got[-1].get("tried"), drag_s=drag, single_s=single, same_as_alone=None,
                    behind_background_s=behind, error=[g["error"] for g in (*got, alone, over) if "error" in g][:2], booked_slow=dict(gate.took), worker_falls=gate.worker_fallbacks)
    try:
        yield asyncio.run(go())
    finally:
        cm._shutdown_process_pool()


if __name__ == "__main__":
    parts = {"null": nulls, "saved": saves, "turn": turns}
    with open(sys.argv[1], "a") as f:
        for p in sys.argv[3].split(","):
            for letter in sys.argv[2]:
                h = next(x for x in HOUSES if x.startswith(letter))
                for row in parts[p](h):
                    f.write(json.dumps(row) + "\n")
                    f.flush()
                    print(json.dumps(row), flush=True)
