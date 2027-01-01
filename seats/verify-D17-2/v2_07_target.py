"""V2 of D17-s3-07. Metric: K the planned mean room over the whole horizon moves per K of target_temperature, set (a) by apply_schedule and
(b) by the thermostat's set_temperature, at the default comfort weight, in auto and economy; beside the same step of comfort_temp_day;
and the action's set-point in comfort mode, where the target is documented to hold. Baseline 9b111749."""
from common import *  # noqa: F403


async def mean(via, mode="auto", **d):
    fresh(); r = await Rig(price=lambda t: .8, t_out=-2.0, t0=T0.replace(hour=6, minute=2)).start(); await r.call("set_mode", {"mode": mode}); await r.settle()
    if via == "svc": await r.call("apply_schedule", d); await r.reload()
    else: await r.ents["climate.climate"].async_set_temperature(temperature=d["target_temperature"]); await r.settle()
    h = r.c.data["horizon"]["room"] if mode in ("auto", "economy") else [0]; return sum(h) / len(h), r.c.data["current_action"]["setpoint"]


async def one(tag, via, mode, f):
    (a, sa), (b, sb) = await mean(via, mode, **f(20.0)), await mean(via, mode, **f(22.0))
    res(f"{tag}_room_K_per_K", (b - a) / 2, "K/K"); res(f"{tag}_setpoint_shift", sb - sa, "K")

T = lambda v: {"target_temperature": v}  # noqa: E731
go({"svc_auto": lambda: one("svc_auto", "svc", "auto", T), "climate_auto": lambda: one("climate_auto", "cl", "auto", T), "svc_economy": lambda: one("svc_economy", "svc", "economy", T),
    "ctl": lambda: one("control_day", "svc", "auto", lambda v: {"comfort_temp_day": v}), "comfort": lambda: one("comfort_mode", "svc", "comfort", T)})
