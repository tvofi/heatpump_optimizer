"""Before and after, closed loop: the product's solver against an own plant (one-minute steps, own emitters, own valve).
usage: rows.py <tree> <row> <today|first|evidence|noise|today+N|evidence+N>   prints one line. PYTHONPATH=tests/hastub:tests:custom_components
today = the pump's nameplate over 15 K; first = first() of start.py at once; evidence = design.md section 3: start at
today's value, move towards first() only as windows of the tank's heat balance say so (outlet read; the pump's heat known to 15 %). noise = today, tank 0.2 K warmer.
today+N, evidence+N = minimum and target asked N K higher (N may be negative): to compare the bill at the same comfort.
The two direct-slab rows let the evidence in, against section 3.5, to show what it would do. TRACKS=<folder> saves the runs for score.py."""
import json, os, sys, dataclasses as dc
from datetime import datetime, timedelta
import numpy as np
import heatpump_optimizer.thermal_model as tm, heatpump_optimizer.valve_store as vs
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from profiles import house, prices, weather, solve_inputs
from start import first, with_ua, flow_target
START = datetime(2025, 1, 15); DAYS, REPLAN = 3, 6
# ua: true radiators and floor, kW/K (radiators at 30 K, output as excess^1.3); one: kind of a one-zone house
M = dict(ua=(.09, .24), loss=(.10, .08), kw=5., cop=4., tank=500.)
ROWS = {
 "measured": M, "measured_100L": {**M, "tank": 100.}, "measured_direct": {**M, "layout": "valve_upper_direct_slab"},
 "measured_flow_write": {**M, "mode": "smart_write"}, "measured_hot_water": {**M, "dhw": True},
 "large_emitters": dict(ua=(.35, .35), loss=(.10, .08), kw=3., cop=3.5, tank=500.),
 "large_emitters_direct": dict(ua=(.35, .35), loss=(.10, .08), kw=3., cop=3.5, tank=500., layout="valve_upper_direct_slab"),
 "large_emitters_flow_write": dict(ua=(.35, .35), loss=(.10, .08), kw=3., cop=3.5, tank=500., mode="smart_write"),
 "one_floor": dict(ua=(0., .70), loss=(.18, 0.), kw=3., cop=3.5, tank=500., one="floor"),
 "one_radiators": dict(ua=(.17, 0.), loss=(.18, 0.), kw=5., cop=4., tank=500., one="radiators"),
 "one_radiators_large": dict(ua=(.60, 0.), loss=(.18, 0.), kw=3., cop=3.5, tank=500., one="radiators"),
 "small_pump": dict(ua=(.09, .33), loss=(.10, .08), kw=2.5, cop=3., tank=500.),
}

class Evidence:
    """One number for the house, 0 (today's value) to 1 (the first value), each circuit between the two on a log scale."""
    GRID = np.linspace(0, 1, 11)
    def __init__(s, base):
        s.p = base; s.two = base.two_zone_enabled
        t = np.array(vs.two_zone_uas(base) if s.two else (0., vs.valve_ua(base)))
        f = np.array(first(base) if s.two else (0., first(base, s.kind)[0]))
        s.ua = np.array([[a ** (1 - g) * b ** g if a > 0 else 0. for a, b in zip(t, f)] for g in s.GRID])
        s.ll = np.zeros(11); s.n = 0; s.g = 0.; s.w = None
    kind = "floor"
    def read(s, h, heat, tank, mix, up, slab_room):
        """Every 5 min: hour, the pump's heat (kW, power times COP), tank, outlet, the two zones' thermometers (0.5 K steps)."""
        p = s.p
        if not hasattr(s, "S"): s.S = slab_room + 2.
        lift = np.array([max(0., mix - up) if s.two else 0., max(0., (tank if p.slab_fed_direct and s.two else mix) - s.S)])
        x = s.ua @ lift; i = int(round(s.g * 10)); q = x[i]
        share = s.ua[i, 1] * lift[1] / q if q > 0 else 0.
        s.S += (share * getattr(s, "draw", 2.5) - p.slab_heat_transfer * (s.S - slab_room)) / p.slab_thermal_mass / 12
        if s.w is None: s.w = [h, tank, np.zeros(11), 0.]; return
        s.w[2] += x / 12; s.w[3] += heat / 12; el = h - s.w[0]; c = p.buffer_tank_volume * 1.163e-3
        d = c * (s.w[1] - tank) - vs.buffer_loss_kw(p, tank) * el + s.w[3]
        if el >= .99 and d > max(c, .5):
            s.ll -= .5 * (d - s.w[2]) ** 2 / ((.1 + .3 * d) ** 2 + (.25 * s.w[3]) ** 2); s.n += 1; s.draw = d / el; s.w = None
            if s.n >= 3 and s.ll.max() - s.ll[int(round(s.g * 10))] > 3: s.g = float(s.GRID[s.ll.argmax()])
        elif el >= 6: s.w = None
    def params(s):
        u = s.ua[int(round(s.g * 10))]; return s.p if s.g == 0 else with_ua(s.p, *(u if s.two else (u[1],)))

def base_params(r):
    two = "one" not in r
    p = tm.ThermalParameters.from_config(house(two_zone=two, buffer_tank_volume=r["tank"], mixing_valve_mode=r.get("mode", "manual")))
    kw = dict(max_electrical_power=r["kw"], cop_nominal=r["cop"], internal_gains=.2, window_area=0., dhw_enabled=bool(r.get("dhw")), mixing_valve_target=21.)
    if two: kw |= dict(upper_floor_heat_loss=r["loss"][0], lower_floor_heat_loss=r["loss"][1], upper_floor_thermal_mass=6., lower_floor_thermal_mass=6.,
                       inter_zone_transfer=.25, upper_floor_area_ratio=.5, radiator_power_fraction=.5, slab_thermal_mass=5., slab_heat_transfer=.8)
    else: kw |= dict(heat_loss_coefficient=r["loss"][0], room_thermal_mass=12., slab_thermal_mass=8. if r["one"] == "floor" else .5, slab_heat_transfer=1.5 if r["one"] == "floor" else .3)
    if "layout" in r: kw["topology_layout_override"] = r["layout"]
    return dc.replace(p, **kw)

def run(name, variant):
    r = ROWS[name]; p0 = base_params(r); two = p0.two_zone_enabled; rad_one = r.get("one") == "radiators"
    up_k = float(variant.split("+")[1]) if "+" in variant else 0.
    ev = None
    if variant.startswith("evidence"): Evidence.kind = r.get("one", "floor"); ev = Evidence(p0)
    p = p0 if variant != "first" else with_ua(p0, *(first(p0) if two else first(p0, r["one"])[:1]))
    cfg = dc.replace(OptimizationConfig.from_mapping(house(two_zone=two)), horizon_hours=24., time_step_minutes=60., min_temp=20. + up_k, target_temp=21. + up_k, max_temp=23. + up_k,
                     comfort_temp_day=21. + up_k, comfort_temp_night=21. + up_k)
    ot = np.tile(np.asarray(weather("winter_cold", START)[0])[:96:4], DAYS + 2) + 10.; pr = np.tile(np.asarray(prices("winter_typical", START))[:96:4], DAYS + 2)
    ua_r, ua_f = r["ua"]; rad = lambda x: ua_r * 30 * (max(0., x) / 30) ** 1.3
    up = lo = 21.; S = 23.; Tb = 35. + .2 * (variant == "noise"); hw = 52.; C = r["tank"] * 1.163e-3; dt = 1 / 60
    ks = p0.slab_heat_transfer if not rad_one else 1e9
    cost = under = peak = starts = 0.; on = False; hw_min = 99.; hist = []; track = []
    L = sum(r["loss"])
    def curve(To):  # the installer's valve: right for the true emitters, 1 K to spare
        need = max(0., L * (21 - To) - .2); a, b = 21., 75.
        for _ in range(30):
            m = (a + b) / 2; k = p0.slab_heat_transfer
            got = rad(m - 21) + (ua_f * k / (ua_f + k) * (m - 21) if ua_f else 0.); a, b = (m, b) if got < need else (a, m)
        return a + 1.
    for h in range(DAYS * 24):
        if h % REPLAN == 0:
            if ev: p = ev.params()
            hist.append(ev.g if ev else 0.); model = tm.ThermalModel(p); sl = slice(h, h + 24)
            st = tm.ThermalState(room_temperature=(up + lo) / 2, slab_temperature=S, outdoor_temperature=ot[h], upper_floor_temperature=up, lower_floor_temperature=lo,
                                 buffer_tank_temperature=Tb, dhw_temperature=hw, dhw_hours_since_legionella=20.)
            z = np.zeros(24)
            plan = HeatPumpOptimizer(model, cfg).optimize(inputs=solve_inputs(initial_state=st, prices=pr[sl], outdoor_temps=ot[sl], wind_speeds=z, precipitation=z, solar_radiation=z, start_time=START + timedelta(hours=h)))
        i = h % REPLAN; kw = float(plan.power_schedule[i]); kd = float(plan.dhw_power_schedule[i]) if r.get("dhw") else 0.
        if kw + kd > .05 and not on: starts += 1
        on = kw + kd > .05
        flow = curve(ot[h])
        if r.get("mode") == "smart_write":
            vt = plan.valve_target_schedule[i] if len(plan.valve_target_schedule) else 21.
            flow = flow_target(model, float(vt), ot[h], True)
            if p is not p0: flow = min(flow, max(45., flow_target(tm.ThermalModel(p0), float(vt), ot[h], True)))
        for mnt in range(60):
            q = kw * model.marginal_cop(ot[h], "buffer", Tb) if Tb < p0.buffer_max_temp else 0.
            cost += pr[h] * ((kw if q else 0.) + kd) * dt; mix = min(Tb, flow)
            qr = rad(mix - up); qf = ua_f * max(0., (Tb if p0.slab_fed_direct and two else mix) - S)
            Tb += dt * (q - qr - qf - vs.buffer_loss_kw(p0, Tb)) / C
            if r.get("dhw"): hw += dt * (kd * 2.6 - (4. if h % 24 in (7, 20) and mnt < 45 else 0.) - .05) / .2326; hw_min = min(hw_min, hw)
            if two:
                f = ks * (S - lo); S += dt * (qf - f) / 5.; e = .25 * (up - lo)
                up += dt * (qr + .1 - r["loss"][0] * (up - ot[h]) - e) / 6.; lo += dt * (f + .1 - r["loss"][1] * (lo - ot[h]) + e) / 6.
            else:
                f = qr if rad_one else ks * (S - lo)
                if not rad_one: S += dt * (qf - f) / 8.
                up += dt * (f + .2 - L * (up - ot[h])) / 12.; lo = up
                if rad_one: S = up + qr / p0.slab_heat_transfer
            if mnt % 15 == 0: track.append((round(up, 4), round(lo, 4)))
            room = min(up, lo); under += dt * max(0., 20. - room); peak = max(peak, up, lo)
            if ev and mnt % 5 == 0: ev.read(h + mnt / 60, 1.15 * q, round(Tb, 1), round(mix, 1), round(2 * up) / 2, round(2 * lo) / 2)
    if "TRACKS" in os.environ:  # every quarter's two floors, and the end stores, for score.py
        json.dump(dict(row=name, variant=variant, two=two, track=track, bill=cost, prices=list(map(float, pr[:DAYS * 24])), out=list(map(float, ot[:DAYS * 24])), under=under, peak=peak, starts=starts,
                       hw_min=hw_min if r.get("dhw") else None, hw=hw, S=S, Tb=Tb, up=up, lo=lo, C=C, mass=(6., 6., 5.) if two else (12., 0., 8. if not rad_one else 0.), loss=r["loss"],
                       position=hist[-1], moved=next((k * REPLAN for k, g in enumerate(hist) if g), None), cop_room=float(model.compute_cop(float(ot[:24].mean()))),
                       cop_tank=float(model.marginal_cop(float(ot[:24].mean()), "buffer", Tb))), open(f"{os.environ['TRACKS']}/{name}.{variant}.json", "w"))
    held = C * Tb + (6. * (up + lo) + 5. * S if two else 12. * up + (8. * S if not rad_one else 0.)) + (.2326 * hw if r.get("dhw") else 0.)
    worth = float(np.quantile(pr[:24], .25)) / model.compute_cop(float(ot[:24].mean()))
    print(f"{name:26s} {variant:8s} under 20 C {under:6.2f} Kh  peak {peak:5.2f} C  net cost {cost-worth*held+worth*(C*35+12*21+(5 if two else 8)*23):7.2f}  starts {starts:3.0f}"
          + (f"  hot water min {hw_min:.1f} C" if r.get("dhw") else "") + (f"  number {hist[0]:.1f}->{hist[-1]:.1f}, first moved at hour {next((k*REPLAN for k, g in enumerate(hist) if g), None)}, windows {ev.n}" if ev else ""), flush=True)

if __name__ == "__main__":
    run(sys.argv[2], sys.argv[3])
