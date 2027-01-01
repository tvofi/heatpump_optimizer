"""V2 of D17-s3-04. Metric: fall in commanded kW over the 3 h after switch.away is turned on, per mode; and the
Away Mode binary sensor beside the switch. Modes comfort, boost, economy, auto, off. Baseline 9b111749."""
from common import *  # noqa: F403


async def one(m):
    fresh(); r = await Rig(price=lambda t: .8, t_out=-2.0).start(); await r.call("set_mode", {"mode": m}); await r.settle(); await r.cycle(15)
    a = dict(r.c.data["current_action"]); await r.ents["switch.away"].async_turn_on()
    await r.settle(); tot = 0.0
    for _ in range(12):
        await r.cycle(15); tot += r.c.data["current_action"]["power"] / 4
    b = r.c.data["current_action"]; aw = r.ents.get("binary_sensor.away_mode") or r.ents.get("binary_sensor.away_active")
    print(f"  {m}: switch {r.ents['switch.away'].is_on} binary {aw.is_on if aw else None} data {r.c.data['away_active']} set-point {a['setpoint']}->{b['setpoint']} power {a['power']:.2f}->{b['power']:.2f} flow {r.act['number.flow'][0]}")
    res(f"{m}_kwh_commanded_in_3h_away", tot, "kWh"); res(f"{m}_switch_on_sensor_off", int(r.ents["switch.away"].is_on and not r.c.data["away_active"]), "count")

go({m: (lambda m=m: one(m)) for m in ("comfort", "boost", "economy", "auto", "off")})
