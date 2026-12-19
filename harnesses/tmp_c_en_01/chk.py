"""c_en_01 claim checks. Run from the worktree root: PYTHONPATH=tests/hastub:. python3 chk.py NAME [ARGS]
Each NAME executes the production symbol deciding a claim and prints its value(s)."""
import sys, math, json
from datetime import datetime, timedelta, timezone
H = 'custom_components.heatpump_optimizer'
import importlib
def M(n): return importlib.import_module(f'{H}.{n}')
def reg(step, key):
    cf = M('config_flow')
    out = []
    for r in cf._OPTION_FIELDS:
        if r.step == step and r.key == key:
            c = dict(getattr(r.widget, 'config', {}) or {})
            d = r.default
            ds = d if not hasattr(d, 'of') and not hasattr(d, 'fallback') else (getattr(d, 'fallback', 'computed'))
            out.append(f"default={ds!r} min={c.get('min')} max={c.get('max')} unit={c.get('unit_of_measurement')} req={r.required} when={'y' if r.when else 'n'} group={r.group}")
    print(f'{step}.{key}: ' + ('; '.join(out) or 'NO ROW'))
def name(n, *a):
    globals()['c_' + n](*a)
# --- named checks -----------------------------------------------------------
def c_hyb_refusal():
    h = M('hybrid_source'); print(dict(h._LAYOUT_REFUSALS), h.REFUSED_WITH_WOOD)
def c_hyb_cost():
    h = M('hybrid_source')
    class R:  # an entity reading
        def __init__(s, v, ok): s.value, s.ok = v, ok
    cfg = {'hybrid_source_cost': 0.9}
    print('fresh entity 0.5 ->', h.cost_per_kwh(cfg, R(0.5, True)), '| stale entity ->', h.cost_per_kwh(cfg, R(0.5, False)), '| none ->', h.cost_per_kwh(cfg, None))
def c_hyb_avail():
    h = M('hybrid_source'); F = h.HybridFlags
    f = F(enabled=True, manual=False) if 'manual' in F.__dataclass_fields__ else F()
    print('unmapped ->', h.availability_reason(f, cooling=False, mapped=False, state=None, stale=False),
          '| mapped unknown ->', h.availability_reason(f, cooling=False, mapped=True, state=None, stale=False),
          '| mapped off ->', h.availability_reason(f, cooling=False, mapped=True, state=False, stale=False),
          '| mapped on ->', h.availability_reason(f, cooling=False, mapped=True, state=True, stale=False))
def c_hyb_step():
    h = M('hybrid_source'); s = h._available_step({'hybrid_source_capacity_kw': 0.0, 'hybrid_source_hold_temp': 0.0})
    print('capacity 0 ->', s.capacity_kw, '| hold 0 ->', s.hold_temp_c)
def c_circ():
    p = M('pump_schedule'); f = p.space_pump_should_run
    base = dict(plan_heat_now=False, plan_heat_next=False, curve_driven=False, zone_temps=[21.0], floor_temp=19.0, outdoor_temp=5.0)
    print('idle warm ->', f(**base)[0], '| heat planned ->', f(**{**base, 'plan_heat_now': True})[0],
          '| -1C outdoor ->', f(**{**base, 'outdoor_temp': -1.0})[0], '| zone 19.2 floor 19 ->', f(**{**base, 'zone_temps': [19.2]})[0])
def c_rs_kinds():
    c = M('const'); r = M('room_source')
    print(list(c.ROOM_SOURCE_KINDS), {k: (v.factor, v.rated_kw) for k, v in r._PRESETS.items() if not v.stored})
def c_curve_week():
    cl = M('curve_learning'); L = cl.CurveLearner() if hasattr(cl, 'CurveLearner') else None
    t0 = datetime(2026, 1, 1, 12, tzinfo=timezone.utc); hist = []
    for d in range(60):
        L.observe_day(t0 + timedelta(days=d), 1.0) if hasattr(L, 'observe_day') else L.record_day(t0 + timedelta(days=d), 1.0)
        hist.append(L.bias)
    worst = max(hist[i] - hist[i + 7] for i in range(len(hist) - 7))
    print(f'max fall over any 7 days = {worst:.2f} K; MAX_DOWN_PER_WEEK={cl.MAX_DOWN_PER_WEEK} STEP_K={cl.STEP_K} BIAS range [{cl.BIAS_MIN},{cl.BIAS_MAX}]')
def c_presets100():
    p = M('presets')
    for em in ('floor', 'radiators'):
        d = p.derive(p.BuildingPreset(structure='timber_slab', heated_area_m2=100.0, upper_emitter=em, lower_emitter=em))
        print(em, 'slab_mass', d['slab_thermal_mass'], 'slab_ua', d['slab_heat_transfer'], 'house_mass', d['house_thermal_mass'], end=' | ')
    d = p.derive(p.BuildingPreset(structure='masonry', heated_area_m2=100.0, upper_emitter='floor', lower_emitter='floor'))
    print('masonry floor house_mass', d['house_thermal_mass'])
def c_upper_em():
    p = M('presets'); B = p.BuildingPreset
    a, b = p.derive(B(upper_emitter='radiators', two_zone=False)), p.derive(B(upper_emitter='floor', two_zone=False))
    c, d = p.derive(B(upper_emitter='radiators', two_zone=True)), p.derive(B(upper_emitter='floor', two_zone=True))
    print('single-zone keys moved by upper emitter:', sorted(k for k in a if a[k] != b.get(k)), '| two-zone:', sorted(k for k in c if c[k] != d.get(k)), '| derived keys:', sorted(a))
def c_two_zone():
    t = M('thermal_model'); f = t.two_zone_from_config; z = {'upper_floor_thermal_mass': 3.0}
    print('auto+zone ->', f(z), '| auto none ->', f({}), '| off+zone ->', f({**z, 'two_zone_mode': 'off'}), '| on none ->', f({'two_zone_mode': 'on'}))
def c_partload():
    t = M('thermal_model'); print('limit(min=1,max=5) =', t.partload_derate_limit(1.0, 5.0), 'band/(band+max)=', 4 / 9)
def c_modulation():
    t = M('thermal_model')
    sw = {'heat_pump_switch_entity': 'switch.x', 'space_setpoint_entity': 'number.y'}
    print('switch+setpoint ->', t.probe_install(sw).can_duty_cycle(), '| +freq ->', t.probe_install({**sw, 'compressor_freq_entity': 'number.f'}).can_duty_cycle(), '| none ->', t.probe_install({}).can_duty_cycle())
def c_estimat():
    c = M('const'); t = M('thermal_model'); print('mark', c.ESTIMATE_ID_MARK, '| auto sensor.x_estimated_power ->', t._estimated('auto', 'sensor.x_estimated_power'), '| auto sensor.p ->', t._estimated('auto', 'sensor.p'))
def c_cop_range():
    print(M('flow_meter').COP_READING_RANGE)
def c_freq():
    f = M('freq_control'); print('write interval s', f.FREQ_WRITE_MIN_INTERVAL_S, '| watchdog ticks', f.FREQ_WATCHDOG_TICKS)
def c_rooms():
    r = M('rooms'); print('ROOMS_MAX', r.ROOMS_MAX, 'cap', r.ROOM_LIFT_CAP_C, 'modes', sorted(r.TARGET_COUNTS_IN), 'ramp', r.ROOM_LIFT_RAMP_C_PER_H)
    import inspect; print('gates:', [g for g in ('economy', 'open_window', 'away', 'manual_pin', 'two_zone') if g in inspect.signature(r.gate).parameters] if hasattr(r, 'gate') else 'n/a')
def c_arbiter():
    a = M('pump_arbiter'); d = M('duty_legs'); ar = M('arbiter_record')
    print('lease', a.LEASE_MINUTES, 'cold lease', a.COLD_LEASE_MINUTES, 'below', a.COLD_RAIL_C, '| dhw gate', a.DHW_GATE_C, 'flow gate', a.FLOW_GATE_C, 'return', a.FLOW_GATE_C - a.RETURN_SUPPLY_OFFSET_K, '| retry min', a.RETRY_MINUTES, '| split min', d.SPLIT_MIN_MINUTES, '| ledger steps', ar.log_steps(), 'x', M('plan_step').PLAN_STEP_MINUTES if hasattr(M('plan_step'), 'PLAN_STEP_MINUTES') else '?')
def c_hyst():
    print('TEMPERATURE_DELTA_MAX_K', M('inputs').TEMPERATURE_DELTA_MAX_K)
def c_fault():
    print('FAULT_HOLD_AFTER', M('fault_hold').FAULT_HOLD_AFTER, '| EPISODES_MAX', M('fault_log').EPISODES_MAX, '| FAULT_TEXT_ENTITIES_MAX', M('const').FAULT_TEXT_ENTITIES_MAX, '| DEFAULT_FAULT_HOLD', M('const').DEFAULT_FAULT_HOLD)
def c_dhw_ref():
    c = M('const'); print(c.DHW_COOLING_REFERENCE_TANK_TEMP, c.DHW_COOLING_REFERENCE_AMBIENT_TEMP, '| legionella hold min', c.DHW_LEGIONELLA_HOLD_MINUTES, '| tank room default', c.DEFAULT_TANK_ROOM_TEMP)
def c_inlet():
    t = M('thermal_model'); P = t.ThermalParameters(dhw_inlet_temp=10.0, dhw_inlet_seasonal_amplitude=4.0)
    v = [P.seasonal_inlet_temp(d) for d in range(1, 366)]
    print('coldest day', 1 + v.index(min(v)), 'warmest day', 1 + v.index(max(v)), '| amplitude 0 ->', t.ThermalParameters(dhw_inlet_temp=10.0).seasonal_inlet_temp(60))
def c_learnfeat():
    c = M('const'); s = M('sysid')
    print('open window relax', c.OPEN_WINDOW_RELAX_C, 'floor', c.ECONOMY_ABSOLUTE_FLOOR, '| outage h', c.OUTAGE_RECOVERY_HOURS, 'dhw delay', c.OUTAGE_DHW_DELAY_MINUTES, '| snow days', c.SNOW_ROOF_DAYS, 'damping', c.SNOW_ROOF_DAMPING, '| capacity floor', c.CAPACITY_FLOOR_FRACTION, '| aperture', c.SOLAR_APERTURE_MIN, c.SOLAR_APERTURE_MAX)
def c_sysid():
    s = M('sysid'); print('sweep levels', len(s.SWEEP_FRACTIONS), 'cycle h', s.CYCLE_HOURS, '-> sweep span h', len(s.SWEEP_FRACTIONS) * s.CYCLE_HOURS)
def c_debug():
    d = M('debugger'); print('span', d.COLLECT_SPAN, 'snapshot every', d.SNAPSHOT_EVERY, 'trace every', d.TRACE_EVERY, 'self-test budget', d.SELF_TEST_BUDGET)
def c_prefill_regs():
    m = M('modbus_prefill'); print({a: hex(a) for a in m._RAW_ADDRESSES}, '| tenths', m._TENTHS, '| interval(0b10000010)=', m._interval_days(0b10000010), '(0b11111110)=', m._interval_days(0b11111110), '| clock(6*256+30)=', m._clock(6 * 256 + 30))
def c_assist():
    a = M('assistant'); cf = M('config_flow'); s = sorted(r.key for r in cf._OPTION_FIELDS if r.suggest)
    print(a.ANSWER_FORMAT_VERSION, 'max', a._MAX_SUGGESTIONS, '| suggest keys with temp/comfort:', [k for k in s if 'temp' in k or 'comfort' in k])
def c_flowlift():
    f = M('flow_lift'); print('below clamp K', f.FLOW_BIAS_CLAMP_K, 'supply max C', f.FLOW_SUPPLY_MAX_C)
def c_combi():
    c = M('const'); print({k: v.effectiveness for k, v in c.COMBI_TANK_PRESETS.items()})
def c_price_ext():
    p = M('price_model'); ts = [datetime(2026, 1, 1, h, tzinfo=timezone.utc) for h in range(6)]
    pr, mask, sig = p.extend_price_series([1.0, 2.0, 3.0], 6, ts, None)
    print('no prior ->', list(pr), list(mask))
def c_grid_fee():
    g = M('grid_fee'); print(g.parse_rules('Nov-Mar Mon-Fri 06:00-22:00 = 0,25'), '|', g.parse_rules('= 0.1\nMon-Fri = 0.2'))
def c_heatcurve_budget():
    import inspect; h = M('heat_curve'); src = inspect.getsource(h)
    i = src.find('writes_today(state, now) + 2 > budget'); print('budget rule present:', i > 0, '| 19*365 =', 19 * 365, '20*365 =', 20 * 365)
def c_wood_mean():
    e = M('external_heat'); c = M('const'); print('top 60 bottom 40 ->', e.wood_mean_temperature(60.0, 40.0), '| top only 60 ->', e.wood_mean_temperature(60.0, None), '| bottom only ->', e.wood_mean_temperature(None, 40.0), '| margin', c.WOOD_TANK_MIN_MARGIN)
def c_quick_buffer():
    q = M('quick_setup'); c = M('const'); print('quick', q.QUICK_SETUP_BUFFER_VOLUME, 'shipped default', c.DEFAULT_BUFFER_TANK_VOLUME if hasattr(c, 'DEFAULT_BUFFER_TANK_VOLUME') else '?', 'store min', c.BUFFER_STORE_MIN_VOLUME)
def c_pv():
    pv = M('pv'); pf = M('pv_forecast'); c = M('const')
    print('MAX_PV_FORECAST_ENTITIES', pf.MAX_PV_FORECAST_ENTITIES, '| forecast max age', c.INPUT_MAX_AGE_MINUTES[c.CONF_PV_FORECAST_ENTITIES])
def c_price_tiles():
    p = M('price_tiles'); print(p.TILE_NAMES, 'horizon days', p.HORIZON_DAYS)
def c_conf_margin():
    print('cap', M('const').CONFIDENCE_MARGIN_CAP_C)
def c_snapshot():
    print('SNAPSHOT_INTERVAL_DAYS', M('snapshots').SNAPSHOT_INTERVAL_DAYS)
def c_away():
    a = M('away'); print("person not_home ->", a.interpret_presence('not_home', 'person.a', {}), "| home ->", a.interpret_presence('home', 'person.a', {}))
def c_tariff_mask():
    t = M('tariff'); import inspect
    C = t.CapacityTariff if hasattr(t, 'CapacityTariff') else None
    names = [n for n, o in vars(t).items() if inspect.isclass(o) and hasattr(o, 'weekdays_only')]
    cls = getattr(t, names[0])
    import dataclasses
    kw = {f.name: f.default for f in dataclasses.fields(cls) if f.default is not dataclasses.MISSING}
    o = cls(**{**kw, 'months': t.peak_tariff_months('Nov-Mar'), 'peak_hours': ((7.0, 19.0),), 'weekdays_only': True, 'offpeak_factor': 0.5})
    meth = ['sample_factor']
    f = getattr(o, meth[0])
    d = lambda *a: datetime(*a, tzinfo=timezone.utc)
    print(cls.__name__, meth[0], '| Jan Wed 10h', f(d(2026, 1, 7, 10)), '| Jan Wed 22h', f(d(2026, 1, 7, 22)), '| Jan Sat 10h', f(d(2026, 1, 10, 10)), '| Jun Wed 10h', f(d(2026, 6, 10, 10)), '| months("")', t.peak_tariff_months(''))
def c_dso():
    g = M('grid_fee'); print({p: (g.apply_catalog(p) or {}).get('grid_fee_mode') for p in ('ellevio_villa_effekt_2026', 'goteborg_energi_effekt_2026', 'no_such')}, '| peak on:', (g.apply_catalog('ellevio_villa_effekt_2026') or {}).get('peak_tariff_enabled'))

if __name__ == '__main__':
    if sys.argv[1] == 'reg': reg(sys.argv[2], sys.argv[3])
    else: name(sys.argv[1], *sys.argv[2:])
