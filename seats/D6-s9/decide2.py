"""D6-s9 harness: five further doc/UI claims (defaults, shower, second heat source, combi tank, open plan), decided by production code.
Metric (one line): per case the figures named in its CELL lines, from the production classes; RESULT lines carry them.
Command (export root): PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D6/s9/decide2.py [--perturb]
A: ThermalParameters.from_config({}) against presets.derive over every era, structure and foundation.
B: thermal_model.dhw_mixed_litres at 38 degC, default tank at 45 degC, cold water 10 and 5 degC.
C: HeatPumpOptimizer.optimize with SolveLimits.power_caps_extra, then the same with extra internal_gains (loss x breach, then 0.5, 1 and 2 kW).
   Breach is min_temperature minus the lowest planned room; "published" is the optimizer's own power_cap_breach_c (its per-step floor).
D: combi store (uniform, valve manual, 300 L buffer, legionella overdue and forced), capped pump, constant -20 against +5 degC.
E: ThermalModel.simulate_trajectory, two zones, upper 22 / lower 19, pump off, 6 h, outdoor 0 and 20 degC.
--perturb: C no cap (breach_without -> 0); D large pump; E equal transfer values (gap_low = gap_high). A starts from the post_2005 concrete-slab preset (ratio -> 1). B has none.
Expected: default_loss_over_post_2005=1.95, breach_without_K=0.831, breach_with_2kW_K=0.000 (1 %); --perturb 1.00, 0, 0. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: box B12.
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v, "1")
sys.path[:0] = [os.getcwd(), "tests"]
from concurrent.futures import ProcessPoolExecutor
import numpy as np
P = "--perturb" in sys.argv
CAPS = (1.0, 1.5)  # kW electrical, case C
D_CAPS = (1.0, 2.0, 3.0)  # kW electrical, case D; --perturb uses 12

def solve_c(a):
    weather, price, cap, extra = a
    import golden
    b = golden.make(dhw=False, weather_profile=weather, price_profile=price, param_overrides={"internal_gains": 0.3 + extra})
    n = len(b["prices"])
    i = golden.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
        precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START, power_caps_extra=None if cap is None else np.full(n, cap))
    r = b["optimizer"].optimize(inputs=i)
    t = np.asarray(r.room_temp_trajectory, float)
    floor = b["optimizer"].config.min_temp
    return dict(breach=float(max(0.0, floor - t.min())), tmin=float(t.min()), floor=floor, status=r.status, pmax=float(np.max(r.power_schedule)),
                published=r.predictive_info.get("power_cap_breach_c"), causes=r.predictive_info.get("power_cap_breach_causes"),
                ua=b["optimizer"].model.params.house_heat_loss_base)

def solve_d(a):
    outdoor, cap, hours = a
    import golden
    cfg = {"dhw_combi_tank_enabled": True, "combi_store": "uniform", "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0,
           "dhw_legionella_enabled": True, "dhw_combi_legionella_force": True, "heat_pump_max_power": cap}
    b = golden.make(dhw=True, hours=hours, config_overrides=cfg,
                    state_overrides={"dhw_hours_since_legionella": 500.0, "dhw_temperature": 40.0, "buffer_tank_temperature": 40.0})
    n = len(b["prices"])
    i = golden.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=np.full(n, outdoor), wind_speeds=b["wind"],
        precipitation=np.zeros(n), solar_radiation=np.zeros(n), start_time=golden.START)
    r = b["optimizer"].optimize(inputs=i)
    p = b["optimizer"].model.params
    d, buf, room = (np.asarray(x, float) for x in (r.dhw_temp_trajectory, r.buffer_temp_trajectory, r.room_temp_trajectory))
    info = {k: v for k, v in r.predictive_info.items() if "legionella" in k or "breach" in k or "disinf" in k}
    return dict(one=p.one_store, target=p.dhw_cycle_temp, dhw=float(d[1:].max()) if len(d) else float("nan"), buf=float(buf[1:].max()) if len(buf) else float("nan"),
                room=float(room.min()), dhw_kwh=float(np.sum(r.dhw_power_schedule or [0])) / 4, space_kwh=float(np.sum(r.power_schedule)) / 4, status=r.status, info=info)

def case_a():
    from custom_components.heatpump_optimizer import presets, const
    from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
    modern = presets.derive(presets.BuildingPreset(era="post_2005", structure="concrete_slab"))
    d = ThermalParameters.from_config({k: modern[k] for k in ("house_heat_loss_coefficient", "house_thermal_mass", "slab_thermal_mass", "slab_heat_transfer")} if P else {})
    area = const.DEFAULT_HEATED_AREA
    print(f"CELL defaults two_zone={d.two_zone_enabled} loss={d.house_heat_loss_base:.4f} kW/K ({1000 * d.house_heat_loss_base / area:.3f} W/m2K at the preset's default {area:.0f} m2) "
          f"room_mass={d.room_thermal_mass} slab_mass={d.slab_thermal_mass} slab_transfer={d.slab_heat_transfer} kWh/K,kW/K internal_gains={d.internal_gains} kW window_area={d.window_area} m2 shgc={d.solar_heat_gain_coefficient}")
    rows = []
    for era in presets.ERAS:
        x = presets.derive(presets.BuildingPreset(era=era))
        v = x["house_heat_loss_coefficient"]
        rows.append((era, v))
        print(f"CELL era {era} (timber_slab, no basement, {area:.0f} m2): loss={v:.4f} kW/K = {1000 * v / area:.2f} W/m2K -> default/preset = {d.house_heat_loss_base / v:.2f}")
    for s in presets.STRUCTURES:
        x = presets.derive(presets.BuildingPreset(structure=s))
        print(f"CELL structure {s} (1980_2005, {area:.0f} m2): loss={x['house_heat_loss_coefficient']} room_mass={x['house_thermal_mass']} slab_mass={x['slab_thermal_mass']} slab_transfer={x['slab_heat_transfer']}")
    for f in presets.FOUNDATIONS:
        print(f"CELL foundation {f} (1980_2005): loss={presets.derive(presets.BuildingPreset(foundation=f))['house_heat_loss_coefficient']} kW/K")
    near = min(rows, key=lambda r: abs(np.log(r[1] / d.house_heat_loss_base)))
    print(f"CELL nearest era preset {near[0]} at {near[1]:.4f} kW/K")
    print(f"RESULT default_heat_loss_w_per_k={1000 * d.house_heat_loss_base:.1f} W/K\nRESULT nearest_preset={near[0]} name\nRESULT default_loss_over_post_2005={d.house_heat_loss_base / dict(rows)['post_2005']:.2f} ratio")

def case_b():
    from dataclasses import replace
    from custom_components.heatpump_optimizer import const
    from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, dhw_mixed_litres
    for inlet in (10.0, 5.0):
        p = replace(ThermalParameters.from_config({}), dhw_inlet_temp=inlet)
        l = dhw_mixed_litres(p, 45.0, 38.0)
        m = l / const.DEFAULT_SHOWER_FLOW_LPM
        print(f"CELL shower tank {p.dhw_tank_volume:.0f} L at 45 degC, cold {inlet:.0f}: {l:.1f} L at 38 degC = {m:.1f} min at the default {const.DEFAULT_SHOWER_FLOW_LPM} L/min")
        print(f"RESULT shower_litres_38_inlet{inlet:.0f}={l:.1f} litre")

def case_c(ex):
    cells = [("winter_cold", price, cap) for price in ("winter_typical", "winter_extreme") for cap in CAPS]
    base = list(ex.map(solve_c, [(w, p, None if P else c, 0.0) for w, p, c in cells]))
    extras = lambda r: (("ua x breach", r["ua"] * r["breach"]), ("fixed", 0.5), ("fixed", 1.0), ("fixed", 2.0))
    jobs = [(w, p, None if P else c, x) for (w, p, c), r in zip(cells, base) for _, x in extras(r)]
    more = list(ex.map(solve_c, jobs))
    for k, ((w, p, c), r) in enumerate(zip(cells, base)):
        print(f"CELL second source {w}/{p} cap={None if P else c} floor={r['floor']} tmin={r['tmin']:.2f} breach={r['breach']:.3f} published={r['published']} causes={r['causes']} pmax={r['pmax']:.2f} ua={r['ua']:.3f} {r['status']}")
        for (how, x), s in zip(extras(r), more[4 * k:4 * k + 4]):
            print(f"CELL   +{x:.3f} kW non-pump heat ({how}): tmin={s['tmin']:.2f} breach={s['breach']:.3f} published={s['published']}")
    print(f"RESULT breach_without_K={base[0]['breach']:.3f} K\nRESULT breach_with_K={more[0]['breach']:.3f} K\nRESULT breach_with_1kW_K={more[2]['breach']:.3f} K\nRESULT breach_with_2kW_K={more[3]['breach']:.3f} K")

def case_d(ex):
    caps = (12.0,) if P else D_CAPS
    jobs = [(o, c, h) for h in (24, 48) for c in caps for o in (-20.0, 5.0)]
    res = list(ex.map(solve_d, jobs))
    for (o, c, h), r in zip(jobs, res):
        print(f"CELL combi out={o:+.0f} cap={c} kW hours={h} one_store={r['one']} target={r['target']} peak dhw={r['dhw']:.2f} peak buffer={r['buf']:.2f} room min={r['room']:.2f} dhw_kwh={r['dhw_kwh']:.2f} space_kwh={r['space_kwh']:.2f} {r['status']} {r['info']}")
    print(f"RESULT tank_peak_cold={res[0]['dhw']:.2f} degC\nRESULT tank_peak_mild={res[1]['dhw']:.2f} degC\nRESULT legionella_target={res[0]['target']} degC")

def case_e():
    from profiles import house
    from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
    n = 24
    for out, tag in ((0.0, ""), (20.0, "_outdoor20")):
        gaps = []
        for k in ((0.5, 0.5) if P else (0.1, 1.5)):
            p = ThermalParameters.from_config(house(two_zone=True, dhw=False, inter_zone_heat_transfer=k))
            st = ThermalState(room_temperature=20.5, slab_temperature=19.0, outdoor_temperature=out, upper_floor_temperature=22.0, lower_floor_temperature=19.0)
            t = ThermalModel(p).simulate_trajectory(st, np.zeros(n), WeatherSeries(outdoor_temps=np.full(n, out)))
            u, l = float(t.upper[-1]), float(t.lower[-1])
            gaps.append(u - l)
            print(f"CELL zones transfer={p.inter_zone_transfer} kW/K outdoor {out:.0f}, no pump: after 6 h upper {u:.2f} lower {l:.2f} gap {u - l:.2f} (start 3.00)")
        print(f"RESULT gap_low{tag}_K={gaps[0]:.3f} K\nRESULT gap_high{tag}_K={gaps[1]:.3f} K")

if __name__ == "__main__":
    swapped = lambda: next(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin "))
    before = swapped()
    case_a()
    case_b()
    case_e()
    with ProcessPoolExecutor(4) as ex:
        case_c(ex)
        case_d(ex)
    print(f"RESULT thread_factor=1.0 ratio\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT swapins={swapped() - before} count")
