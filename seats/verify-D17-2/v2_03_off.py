"""V2 of D17-s3-03. Metric: kWh and SEK the energy totals gain in Off while a boost is pressed through set_boost and the switch.hp /
number.flow states stay as they were; four arms: no meter, a meter reading 0.05 kW, a meter unavailable, and a restart halfway.
Price 2.0/kWh, 60 min boost, 15 min cycles. Baseline 9b111749."""
from common import *  # noqa: F403


async def arm(tag, drop=(), power=None, restart=False, channel="space", mode="off"):
    fresh(); r = Rig(drop=drop, price=lambda t: 2.0, t_out=0.0); r.vals["sensor.tank"] = ("55", "°C")
    if power is not None: r.vals["sensor.power"] = (power, "kW" if power != "unavailable" else None)
    await r.start(); await r.call("set_mode", {"mode": mode}); await r.settle(); await r.cycle(15, 2); r.writes(); act0 = dict(r.act)
    e0, c0 = r.c.data["total_energy_kwh"], r.c.data["total_cost"]
    bad = await r.refused("set_boost", {"channel": channel, "active": True, "duration": 60}) ; await r.settle()
    print(f"  {tag}: refused={bad} sensor {r.ents['sensor.current_power'].native_value} action {r.ents['sensor.heat_pump_action'].native_value} heat_pump_on {r.c.data['current_action'].get('heat_pump_on')}")
    await r.cycle(15, 2)
    if restart: await r.restart(5)
    await r.cycle(15, 4); w = [x for x in r.writes() if x[0] in ("number", "select") or x[1] == "turn_on" and "hp" in str(x[2])]
    res(tag + "_energy", r.c.data["total_energy_kwh"] - e0, "kWh"); res(tag + "_cost", r.c.data["total_cost"] - c0, "SEK"); res(tag + "_pump_state_changed", int({k: v[0] for k, v in r.act.items()} != {k: v[0] for k, v in act0.items()}), "count"); print("   writes", w[:4])

NM = ("heat_pump_power_entity",)
go({"nometer": lambda: arm("nometer", NM), "meter": lambda: arm("meter_0.05kW", power="0.05"), "unavail": lambda: arm("meter_unavailable", power="unavailable"),
    "dhw": lambda: arm("nometer_dhw", NM, channel="dhw"), "restart": lambda: arm("nometer_restart", NM, restart=True), "auto": lambda: arm("control_auto", NM, mode="auto")})
