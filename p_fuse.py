"""The stored fuse advice after the fuse option is changed. HPO_TREE names the tree."""
from lv import *
from heatpump_optimizer import const
AMP = [getattr(const, n) for n in dir(const) if n.startswith("CONF_") and "FUSE" in n and "PHASE" not in n and "VOLT" not in n]
OLD = {"month": "2026-12", "current_fuse_a": 20, "candidate_fuse_a": 16, "candidate_kw": 11.04, "feasible": True,
       "comfort_shortfall_c": 0.0, "worst_margin_kw": 2.0, "cost_delta_sek_month": -100.0}
T0 = datetime(2026, 12, 10, 1, 0, 5, tzinfo=timezone.utc)

def conf(amps):
    c = {**BASE, "heat_pump_power_entity": "sensor.p", "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0}
    return c if amps is None else {**c, **{k: amps for k in AMP}}

def st():
    s = states({"sensor.p": "1.5"}); s["sensor.p"].attributes = {"unit_of_measurement": "kW"}
    return s

async def start(amps):
    h, e = Hass(st()), Entry(data=conf(amps))
    await H.ha_setup_entry(integration, h, e); await settle(h)
    return h, e, e.runtime_data

async def run(new, later):
    storage._reset_store_disk(); feed(); dt_util.freeze(T0)
    h, e, c = await start(20)
    seen = [C._ctx_of(c)._config.main_fuse_amperes]
    c._fuse.verdict, c._fuse.due = dict(OLD), T0 + timedelta(days=3)
    await c._async_save_ledger()
    await H.ha_unload_entry(integration, h, e); await settle(h)
    for days in later:
        dt_util.freeze(T0 + timedelta(days=days, minutes=5))
        try:
            h, e, c = await start(new)
        except Exception as x:
            seen.append((days, "setup", type(x).__name__)); break
        err = ""
        try:
            await c._maybe_run_fuse_advisor(None)
        except Exception as x:
            err = type(x).__name__
        a = c._fuse_advisor
        seen.append((days, C._ctx_of(c)._config.main_fuse_amperes, a.get("current_fuse_a"), a.get("candidate_fuse_a"), err))
        await c._async_save_ledger()
        await H.ha_unload_entry(integration, h, e); await settle(h)
    one_line(f"fuse_20_to_{new}", seen)

async def main():
    logging.disable(logging.ERROR); inline_model_work(); print("keys", AMP)
    with no_refresh():
        await run(16, (0, 40)); await run(None, (0, 40)); await run(25, (0,))
asyncio.run(main())
