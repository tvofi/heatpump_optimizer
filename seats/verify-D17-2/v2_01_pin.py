"""V2 of D17-s3-01. Metric: hours of a forced-off request given back before they had to be.
For one house: T_ok = longest expiry (h) at which a pure off block is planned with 0 kWh inside it and the room never under
the floor; T_first = hour of the first planned heat when 20 h are forced off. early = T_ok - T_first (0 is ideal).
Own house set (t_out -5, 22 C start, three price shapes) and the expiry a caller gets who names none.
Hooks optimizer._safety_release_steps through the apply_manual_plan service. Baseline 9b111749; 4-core cloud box."""
from common import *  # noqa: F403
P = {"flat": lambda t: .8, "dear_now": lambda t: 3.0 if t.hour < 18 else .3, "cheap_now": lambda t: .2 if t.hour < 18 else 2.5}


async def plan(price, hours):
    fresh(); r = Rig({}, price=P[price], t_out=-5.0); r.vals["sensor.indoor"] = ("22.0", "°C"); r.vals["sensor.tank"] = ("54", "°C")
    await r.start(); d = {"space_slots": []}
    if hours: d["expires_at"] = (r.now + timedelta(hours=hours)).isoformat()
    r.writes(); await r.call("apply_manual_plan", d); await r.settle()
    h, mo = r.c.data["horizon"], r.c.data.get("manual_plan") or {}
    return h, mo, r.c.data["current_action"], r.now


async def one(name):
    ok = 0.0
    for hrs in (4, 8, 12, 16, 20):
        h, mo, act, now = await plan(name, hrs); n = hrs * 4 - 1
        kwh = sum(h["space_power"][:n]) / 4; low = min(h["room"][:n]); rel = len(mo.get("released_space") or [])
        first = next((i / 4 for i, p in enumerate(h["space_power"]) if p > .05), None)
        print(f"  {name} off {hrs} h: kWh inside {kwh:.1f}, first heat at h {first}, coldest {low:.2f}, released slots {rel}, now {act['power']:.2f} kW heat_pump_on {act.get('heat_pump_on')}")
        if kwh < .05 and low >= 19.0: ok = float(hrs)
    res(f"{name}_longest_feasible_off_h", ok, "h"); res(f"{name}_first_heat_when_off_20h", first, "h"); res(f"{name}_early_release_h", ok - first, "h")


async def default():
    h, mo, act, now = await plan("cheap_now", None)
    first = next((i / 4 for i, p in enumerate(h["space_power"]) if p > .05), None)
    exp = mo.get("expires_at"); print("  no expires_at:", exp, "now", now, "released", len(mo.get("released_space") or []), "first heat h", first)
    res("default_expiry_h", (datetime.fromisoformat(exp) - now).total_seconds() / 3600 if exp else -1.0, "h"); res("default_first_heat_h", first, "h")

go({**{k: (lambda k=k: one(k)) for k in P}, "default": default})
