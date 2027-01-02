"""A reload in the middle of an interval on a hybrid-source house: what the month's saving states after it. No solve runs:
the running action is set by hand, two intervals are settled by the cycle's own steps, the third is cut 12 minutes in."""
import sys
from lv import *
from heatpump_optimizer.ledger import build_savings_row, month_key
CONF = {**BASE, "heat_pump_power_entity": "sensor.p", "hybrid_source_enabled": True, "hybrid_source_capacity_kw": 6.0,
        "hybrid_source_hold_temp": 45.0, "hybrid_source_cost": 0.9, "mixing_valve_mode": "manual", "buffer_tank_volume": 750.0}
ACTION = {"power": 1.5, "dhw_power": 0.0, "mode": "heating", "baseline_kw": 1.8, "stored_kw_th": 0.0, "comfort_kw": 0.0, "steady_cop": 3.0}

def view(c):
    m = next(iter(c._ledger.months.values()), {})
    meta = m.get("meta") or {}
    row = build_savings_row(c._ledger, month_key(dt_util.now()), dt_util.now(), wood_configured=False, hybrid_configured=True)
    return {"unpriced_h": (meta.get("hybrid_unpriced_hours") or {}).get("sum"), "fuel": (m.get("lines") or {}).get("savings_fuel_hybrid"),
            "hours": (meta.get("settled_hours") or {}).get("sum"), "baseline": (m.get("lines") or {}).get("savings_baseline"),
            "row": None if row is None else (row["savings_sek"], row.get("saving_hybrid_cost"))}

def st():
    s = states({"sensor.p": "1.5"}); s["sensor.p"].attributes = {"unit_of_measurement": "kW"}
    return s

async def cycle(c, h, at):
    dt_util.freeze(at)
    for k, v in st().items():
        h.states.set(k, v)
    await c._async_read_inputs()
    c._pipeline.hub.action = dict(ACTION)
    c._record_accuracy()

async def run(name, cuts, hours):
    storage._reset_store_disk(); feed()
    t0 = datetime(2026, 12, 10, 1, 0, 5, tzinfo=timezone.utc)
    dt_util.freeze(t0)
    h, e = Hass(st()), Entry(data=dict(CONF))
    with no_refresh():
        await H.ha_setup_entry(integration, h, e); await settle(h)
        c = e.runtime_data
        n = int(hours * 2)
        for k in range(1, n + 1):
            await cycle(c, h, t0 + timedelta(minutes=30 * k))
        if name in ("left_alone",):
            one_line(f"{name}_hybrid_at_start", {k: v for k, v in (c._pending_prediction or {}).items() if "hybrid" in k})
        one_line(f"{name}_before", view(c))
        if cuts:
            dt_util.freeze(t0 + timedelta(minutes=30 * n + 12))
            await H.ha_unload_entry(integration, h, e); await settle(h)
            await H.ha_setup_entry(integration, h, e); await settle(h)
            c = e.runtime_data
        one_line(f"{name}_after", view(c))
        await H.ha_unload_entry(integration, h, e); await settle(h)

async def main():
    logging.disable(logging.ERROR); inline_model_work()
    hours = float(sys.argv[1]) if len(sys.argv) > 1 else 30
    await run("left_alone", False, hours)
    await run("reload", True, hours)
if __name__ in ("__main__",):
    asyncio.run(main())
