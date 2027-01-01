"""V2 of D17-s3-72. Metric: does the mixed call (house_thermal_mass + upper_floor_thermal_mass) on an auto one-zone entry (a) get accepted, (b) leave a
house_thermal_mass the plan does not read (K and kWh the plan moves for 15 vs 60 kWh/K after the flip), and (c) differ from two legal calls in
sequence (house first, then upper). Control: the same 15 vs 60 on the one-zone entry. Baseline 9b111749."""
from common import *  # noqa: F403
from heatpump_optimizer.entry_config import two_zone_from_config as tz


async def run(*calls):
    fresh(); r = await Rig(price=lambda t: .8, t_out=-2.0).start(); z0 = tz(r.c.effective_config); ref = []
    for d in calls: ref.append(await r.refused("set_thermal_parameters", d)); await r.reload()
    h = r.c.data["horizon"]; return r, ref, z0, tz(r.c.effective_config), h["room"], sum(h["space_power"]) / 4


async def mixed():
    H, U = "house_thermal_mass", "upper_floor_thermal_mass"
    a = await run({H: 15.0, U: 8.0}); b = await run({H: 60.0, U: 8.0}); s = await run({H: 15.0}, {U: 8.0}); c = await run({H: 15.0}); d = await run({H: 60.0}); u = await run({U: 8.0})
    res("mixed_accepted", int(a[1] == [None]), "count"); res("flipped_to_two_zones", int(not a[2] and a[3]), "count"); res("upper_alone_accepted_and_flips", int(u[1] == [None] and u[3]), "count")
    res("sequence_accepted", int(s[1] == [None, None]), "count"); pick = lambda x: {k: v for k, v in x[0].cfg().items() if "thermal_mass" in k}  # noqa: E731
    print("  mixed cfg", pick(a), "| sequence cfg", pick(s), "| refusals", a[1], s[1], u[1]); res("sequence_same_stored_config", int(pick(a) == pick(s)), "count")
    g = lambda x, y: max(abs(p - q) for p, q in zip(x[4], y[4]))  # noqa: E731
    res("mixed_15_vs_60_room_shift", g(a, b), "K"); res("mixed_15_vs_60_energy_shift", abs(a[5] - b[5]), "kWh"); res("control_one_zone_15_vs_60_room_shift", g(c, d), "K")
go({"mixed": mixed})
