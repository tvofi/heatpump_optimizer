"""V2 of D17-s3-71, second harness. Metric: share of the day's half-hour cycles at which a Block DHW would be held off for "the tank is at its
minimum" (boost.block_release_reason asked each cycle, no block pressed), no tank sensor against a sensor reading 54 C (control, 0) and 45 C
(positive control), in each mode, 24 h; `boot` = the press in the first cycle after a start; `held_*` presses the switch in the evening hot-water window and reads the
switch's own block_release. Arms with the finder's perturbation: --perturb (the tank test is skipped without a reading). Baseline 9b111749."""
from common import *  # noqa: F403
from heatpump_optimizer import boost
if "--perturb" in sys.argv:
    _o = boost._dhw_floor
    def g(coord, snap, now, resume=False):
        w = _o(coord, snap, now, resume); return None if w == boost.RELEASE_TANK and not ((coord.data or {}).get("reading_ok") or {}).get("dhw_temperature") else w
    boost._dhw_floor = g


async def one(tag, mode="auto", tank=None, hours=24, fixed=None):
    fresh(); r = Rig(drop=() if tank else ("dhw_temp_entity",), price=lambda t: .6 + .5 * (t.hour % 12) / 12, t_out=0.0)
    if tank: r.vals["sensor.tank"] = (tank, "°C")
    await r.start(); await r.call("set_mode", {"mode": mode}); await r.settle(); hit = []; T = []
    for _ in range(hours * 2):
        await r.cycle(30); w = boost.block_release_reason(r.c, "dhw"); T.append(r.c._current_state.dhw_temperature); hit.append(r.now.strftime("%H") if w == boost.RELEASE_TANK else ("" if w is None else w[:12]))
    k = [h for h in hit if h.isdigit()]; print(f"  {tag}: held off at hours {sorted(set(k))}, other reasons {sorted(set(h for h in hit if h and not h.isdigit()))}; internal tank {min(T):.1f}..{max(T):.1f}")
    res(f"{tag}_share_held_off", len(k) / len(hit), ""); return r


async def boot():
    fresh(); r = Rig(drop=("dhw_temp_entity",), price=lambda t: .8, t0=T0.replace(hour=18, minute=7)); await r.start(); print("  tank after boot", r.c._current_state.dhw_temperature, boost.block_release_reason(r.c, "dhw"))
    res("boot_first_cycle_held_off", int(boost.block_release_reason(r.c, "dhw") == boost.RELEASE_TANK), "count")


async def held(tag, tank, mode):
    fresh(); r = Rig(drop=() if tank else ("dhw_temp_entity",), price=lambda t: .8, t0=T0.replace(hour=18, minute=7))
    if tank: r.vals["sensor.tank"] = (tank, "°C")
    await r.start(); await r.call("set_mode", {"mode": mode}); await r.settle(); await r.ents["switch.block_dhw"].async_turn_on(); await r.settle(); n = h = hot = 0; why = set()
    for _ in range(4):
        e = r.ents["switch.block_dhw"]; a = r.c.data["current_action"]; w = (e.extra_state_attributes or {}).get("block_release"); n += e.is_on; h += bool(w); hot += a.get("dhw_power", 0) > .05; why.add(w); await r.cycle(30)
    print(f"  {tag}: {why} dhw select {r.act['select.mode'][0]}"); res(f"{tag}_held_off_of_4", h, "count"); res(f"{tag}_hot_water_on_of_4", hot, "count")

go({"auto": lambda: one("no_sensor_auto"), "economy": lambda: one("no_sensor_economy", "economy"), "comfort": lambda: one("no_sensor_comfort", "comfort"), "c54": lambda: one("measured54_comfort", "comfort", "54"), "c45": lambda: one("measured45_comfort", "comfort", "45"), "boot": boot,
    "held_none": lambda: held("held_no_sensor_comfort", None, "comfort"), "held_auto": lambda: held("held_no_sensor_auto", None, "auto"), "held_54": lambda: held("held_54_comfort", "54", "comfort"), "held_45": lambda: held("held_45_comfort", "45", "comfort")})
