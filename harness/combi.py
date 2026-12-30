"""combi.py <base|head> <A..F> [k n]; cwd = that tree. One line per case. Shard k of n over the case list."""
import sys, os, time, logging, traceback
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
from dataclasses import replace
from datetime import datetime
import numpy as np
from harness import FakeEntry
from profiles import solve_inputs
from heatpump_optimizer import thermal_model as tm
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

TREE, LETTER = sys.argv[1], sys.argv[2]
K, N = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
WARN = []
class _H(logging.Handler):
    def emit(self, r): WARN.append(r.getMessage()[:160])
logging.getLogger().addHandler(_H(logging.WARNING))

COMMON = {'house_heat_loss_coefficient': 0.15, 'house_thermal_mass': 8.0, 'slab_thermal_mass': 5.0, 'heat_pump_max_power': 5.0,
          'dhw_enabled': True, 'dhw_setpoint': 50.0, 'dhw_min_temperature': 45.0, 'mixing_valve_mode': 'smart_write'}
COMBI = {**COMMON, 'dhw_combi_tank_enabled': True, 'dhw_combi_tank_type': 'internal_coil', 'buffer_tank_volume': 500.0, 'combi_potable_volume_l': 20}
SEP = {**COMMON, 'dhw_tank_volume': 200.0, 'buffer_tank_volume': 300.0}

def config(plant, extra):
    """plant: one (BASE one node) | unasked | layered | uniform | tit | sep."""
    if plant == 'sep':
        return {**SEP, **extra}
    base = {**COMBI, **extra}
    if plant == 'one':
        assert TREE == 'base'; return base
    assert TREE == 'head'
    out = tm.store_as_two_tanks(base)
    if plant == 'layered': out.update(combi_store='layered', combi_charge_below=0.0)
    if plant == 'uniform': out.update(combi_store='uniform', combi_charge_below=0.7)
    if plant == 'tit': out.update(combi_store='tank_in_tank', combi_charge_below=0.0)
    return out

PRICES = np.array([0.6 if h < 6 else 2.0 if h < 10 else 0.8 if h < 15 else 1.8 if h < 21 else 1.2 for h in np.arange(48) * 0.5])

def solve(cfg, out, *, top=48.0, low=35.0, hours=20.0, hyst=None, dt_emit=None):
    merged = dict(FakeEntry(data=cfg).data)
    p = ThermalParameters.from_config(merged)
    if dt_emit is not None:
        p = replace(p, emitter_design_delta_t=dt_emit)
    oc = replace(OptimizationConfig.from_mapping(merged), horizon_hours=24, time_step_minutes=30)
    opt = HeatPumpOptimizer(ThermalModel(p), oc)
    if TREE == 'base' and p.dhw_combi_tank_enabled:
        low = top
    st = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out), upper_floor_temperature=21.0,
                      lower_floor_temperature=21.0, dhw_temperature=top, buffer_tank_temperature=low, dhw_hours_since_legionella=hours)
    if hyst is not None:
        st = replace(st, dhw_start_hysteresis_k=hyst)
    res = opt.optimize(inputs=solve_inputs(initial_state=st, prices=PRICES.copy(), outdoor_temps=np.full(48, float(out)),
        wind_speeds=np.zeros(48), precipitation=np.zeros(48), solar_radiation=np.zeros(48), start_time=datetime(2026, 1, 15)))
    return p, res

def m(p, res):
    s = np.asarray(res.power_schedule, float); d = np.asarray(res.dhw_power_schedule or np.zeros_like(s), float)
    top = np.asarray(res.dhw_temp_trajectory, float); low = np.asarray(res.buffer_temp_trajectory or [np.nan], float)
    tap = np.array([p.dhw_store.tap_temp_for_store(float(t)) for t in top[1:]])
    zones = getattr(res, 'zone_temps', None) or {}
    rooms = np.concatenate([np.asarray(v, float) for v in zones.values()]) if zones else np.asarray(
        (list(res.upper_temp_trajectory) + list(res.lower_temp_trajectory)) if p.two_zone_enabled else res.room_temp_trajectory, float)
    n = min(len(top), len(low)); diff = low[:n] - top[:n]
    return (f"space {s.sum()*.5:.2f} hw {d.sum()*.5:.2f} kWh cost {res.predicted_cost:.2f} | max top {top.max():.1f} max low {np.max(low):.1f} "
            f"| room {rooms.min():.2f}..{rooms.max():.2f} | tapKh<45 {np.maximum(0, 45 - tap).sum()*.5:.2f} | low-top max {diff.max():.1f} "
            f"steps>1K {int((diff > 1).sum())} | kWmax {(s+d).max():.2f}/5 | status={res.status} dhw_breach={getattr(res,'dhw_breach_cost',0):.3f}")

def flags(res):
    info = getattr(res, 'predictive_info', {}) or {}
    keys = {k: v for k, v in info.items() if any(w in k.lower() for w in ('legion', 'warn', 'short', 'unreach', 'breach', 'comprom'))}
    extra = {k: getattr(res, k) for k in ('mode_blocked_space', 'mode_blocked_dhw') if getattr(res, k, False)}
    return f" flags={keys}{extra if extra else ''} warnings={sorted(set(WARN))}"

def volumes(p):
    return f"[top {p.dhw_tank_volume:g} L buf {p.buffer_tank_volume:g} L eps {p.dhw_effectiveness if hasattr(p,'dhw_effectiveness') else p.combi_dhw_effectiveness:g} setp {getattr(p,'dhw_tank_setpoint', p.dhw_setpoint):.2f} legio_active={getattr(p,'legionella_cycle_active', None)}]"

def cases():
    plants = ['one', 'sep'] if TREE == 'base' else ['unasked', 'layered', 'uniform', 'tit', 'sep']
    out = []
    if LETTER == 'A':
        for t in (-10, 0, 8):
            for pl in (['one'] if TREE == 'base' else ['unasked', 'layered', 'uniform', 'tit']):
                out.append((f"A out {t:>3} {pl}", pl, {}, t, {}))
    if LETTER == 'B':
        for pl in (['one'] if TREE == 'base' else ['unasked', 'layered', 'uniform', 'tit']):
            out.append((f"B nameplate-curve {pl}", pl, {}, -10, {}))
            out.append((f"B hot-curve55 {pl}", pl, {}, -10, {'hot': True}))
    if LETTER == 'C':
        due = {'hours': 336.0}
        for var, ex in (('plain', {}), ('outlet55', {'heat_pump_max_outlet_temp': 55.0}),
                        ('eps0.6+bufmax55', {'combi_dhw_effectiveness': 0.6, 'buffer_max_temperature': 55.0})):
            for t in (0, -15):
                for pl in (['sep', 'one'] if TREE == 'base' else ['sep', 'unasked']):
                    out.append((f"C {var} out {t} {pl}", pl, {'dhw_legionella_enabled': True, 'dhw_legionella_temperature': 60.0, **ex}, t, due))
    if LETTER in 'DE':
        if LETTER == 'D':
            def g(i, share, **kw):
                return {'group_id': i, 'label': i, 'thermal_mass_kwh_per_k': 13 * share, 'ua_share': share, 'emitter_share': share,
                        'solar_share': share, 'area_share': share, **kw}
            groups = [g('a', .45), g('b', .45), g('direct', .10, thermal_mass_kwh_per_k=0.8, emitter_kind='slab',
                        slab_mass_kwh_per_k=0.5, slab_transfer_kw_per_k=0.1)]
            ex = {'zone_groups': groups, 'topology_layout': 'valve_upper_direct_slab'}
        else:
            ex = {'zone_groups': [{'group_id': i, 'label': i, 'thermal_mass_kwh_per_k': 6.5, 'ua_share': .5, 'emitter_share': .5,
                                   'solar_share': .5, 'area_share': .5} for i in 'ab']}
        for t in (-10, 8):
            for liters in (150, 300):
                for pl in (['one'] if TREE == 'base' else ['unasked', 'sep']):
                    out.append((f"{LETTER} out {t:>3} draw {liters} {pl}", pl, {**ex, 'dhw_daily_consumption': float(liters)}, t, {}))
    if LETTER == 'F':
        for h in (0.0, 4.0, 8.0):
            for t in (-10, 0, 8):
                if TREE == 'head':
                    out.append((f"F hyst {h:g} out {t} unasked top53", 'unasked', {}, t, {'hyst': h, 'top': 53.0}))
                    out.append((f"F hyst {h:g} out {t} sep top48", 'sep', {}, t, {'hyst': h, 'top': 48.0}))
    return out

for name, pl, ex, t, kw in cases()[K::N]:
    name = f"{TREE.upper():4} {name}"
    WARN.clear(); t0 = time.time()
    try:
        cfg = config(pl, ex)
        kw = dict(kw)
        if kw.pop('hot', False):
            p0 = ThermalParameters.from_config(dict(FakeEntry(data=cfg).data))
            tgt = p0.mixing_valve_target or p0.comfort_ceiling
            lo, hi = 1.0, 500.0
            for _ in range(60):
                mid = (lo + hi) / 2
                f = ThermalModel(replace(p0, emitter_design_delta_t=mid)).flow_target_for_indoor(tgt, -10.0)
                lo, hi = (mid, hi) if f < 55 else (lo, mid)
            kw['dt_emit'] = lo
        p, res = solve(cfg, t, **kw)
        line = f"{name:44s} {volumes(p)} {m(p, res)}"
        md = ThermalModel(replace(p, emitter_design_delta_t=kw['dt_emit']) if 'dt_emit' in kw else p)
        if LETTER == 'B':
            line += f" | emitter_dT {md.params.emitter_design_delta_t:.1f} K flow(ceil {p.comfort_ceiling:g},-10) {md.flow_target_for_indoor(p.mixing_valve_target or p.comfort_ceiling, -10.0):.1f} C"
        if LETTER == 'C':
            top = np.asarray(res.dhw_temp_trajectory, float)[1:]
            out_lim = p.pump_max_outlet_c
            line += (f" | mins>=60 {int((top >= 60 - 1e-6).sum())*30} mins>=59.0 {int((top >= 59 - 1e-6).sum())*30} peak {top.max():.2f} "
                     f"hard_max {p.dhw_hard_max_temp:.2f} cycle_temp {getattr(p,'dhw_cycle_temp',None)} outlet {out_lim}")
        if LETTER in 'DE':
            z = {k: f"{min(v):.2f}..{max(v):.2f}" for k, v in (res.zone_temps or {}).items()}
            used = (np.sum(res.power_schedule) + np.sum(res.dhw_power_schedule)) * .5
            line += f" | zones {z} (max_temp {OptimizationConfig.from_mapping(cfg).max_temp:g}) bypass {[g.group_id for g in p.zone_groups if g.bypasses_valve]} used {used:.1f}/120 kWh"
        if LETTER == 'F':
            d = np.asarray(res.dhw_power_schedule, float); top = np.asarray(res.dhw_temp_trajectory, float)
            h = kw['hyst']; sp = p.dhw_tank_setpoint
            starts = [i for i in range(len(d)) if d[i] > 1e-6 and (i == 0 or d[i - 1] <= 1e-6)]
            vals = [(i, round(float(top[i] - (sp - h)), 2), round(float(top[i]), 2), round(float(d[i]), 2)) for i in starts]
            line += f" | setp {sp:.2f} line {sp - h:.2f} starts (step, top-line, top, kW) {vals} above_line {sum(v[1] > 0 for v in vals)}/{len(vals)}"
        print(line + flags(res) + f" [{time.time()-t0:.0f}s]", flush=True)
    except Exception:
        print(f"{name:44s} FAILED {traceback.format_exc().strip()[-600:]}", flush=True)
