"""The named refusals of section 4, as judged: exec'd after cycles.py's head (problem, brought, np). Reads only what a solve is given."""
def why_not(kind, name, w):
    """The named reason a shortened plan stays out of force, or ''."""
    p, cfg, st, px, ot, wi, ra, so = problem(kind, w); two = p.two_zone_enabled; c = w["config"]
    loss = p.upper_floor_heat_loss + p.lower_floor_heat_loss if two else p.heat_loss_coefficient; cap = float(p.max_electrical_power)
    lost = loss * (cfg.target_temp - ot) - 0.3; need = float(np.maximum(lost, 0).sum()) / 4; off = brought(w.get("add", {}).get("bring", ()), len(px)).get("off_steps")
    # what the day asks for beyond what house and tank already hold: the sun counted, the house free to sink to its minimum, the tank to its own
    mass = p.slab_thermal_mass + (p.upper_floor_thermal_mass + p.lower_floor_thermal_mass if two else p.room_thermal_mass)
    ask = max(0.0, float(np.maximum(lost - so * float(c.get("window_area", 18.0)) * 2.5e-4, 0).sum()) / 4 - mass * (cfg.target_temp - cfg.min_temp))
    if p.dhw_enabled: ask += max(0.0, float(c.get("dhw_daily_consumption", 200.0)) * 1.163e-3 * 35.0 - max(p.dhw_tank_volume, 50.0) * 1.163e-3 * (st.dhw_temperature - float(p.dhw_min_temp)))
    if p.combi_tank_active or p.dhw_wood_coil_enabled: return "store makes hot water"   # the option, ticked, whether or not the plan models the coil (dhw_coil_active)
    if p.topology_layout == "two_tank_4way": return "four-way valve"
    if (two or getattr(p, "nzone_active", False)) and not p.buffer_is_store: return "two zones and no store"
    if off is not None and np.any(off): return "quiet hours"
    if np.max(px) - np.min(px) < 0.5 * max(np.mean(px), 0.01): return "flat prices"
    if np.min(px) < 0: return "negative prices"
    if need < 8.0 or ask < 5.0: return "nothing to heat"
    if need > cap * 24 * 2.0: return "pump too small"
    return ""
