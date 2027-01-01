"""Run probes, second file: each drives a named production symbol and prints what it does against a sentence of this seat.
Metric: per probe, the observed production value (<id>_observed) and the same value under one in-memory perturbation (<id>_perturbed).
Run: PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes_b.py [probe ...]
Expected: RESULT lines as in REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64 cloud box.
"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '1')
import asyncio, sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), 'tests', 'custom_components']
from unittest import mock
import numpy as np
P = {}
def probe(f): P[f.__name__] = f; return f
def out(name, val, unit='count'): print(f'RESULT {name}={val} {unit}', flush=True)
def pair(f, observed, perturbed, unit='count'):
    rid = f[2:]; out(f'{rid}_observed', observed, unit); out(f'{rid}_perturbed', perturbed, unit)
NOW = datetime(2027, 1, 11, 12, tzinfo=timezone.utc)  # a Monday

def _coord(states=None, **cfg):
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    return HeatPumpOptimizerCoordinator(FakeHass(states), FakeEntry(data={'tibber_token': 'x', 'weather_entity': 'weather.home', **cfg}))

def _opt(c=None):
    """The optimizer the coordinator cuts with (its ``cutter``): the live model and config."""
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    c = c or _coord()
    return HeatPumpOptimizer(c._thermal_model, c._ctx._opt_config)

def _planner(c=None):
    """The hot-water planner ``optimize`` builds, over the live model and config."""
    from heatpump_optimizer.dhw_planner import DhwPlanner
    c = c or _coord()
    return DhwPlanner(c._thermal_model, c._ctx._opt_config)

def _st(state, **attr):
    from harness import FakeState
    unit = attr.pop('unit', None)
    return FakeState(state, attributes=attr, unit=unit)

def _inp(config=None, states=None, **kw):
    from harness import FakeHass
    from heatpump_optimizer import pump_arbiter as PA, thermal_model as TM
    params = kw.pop('params', TM.ThermalParameters())
    base = dict(hass=FakeHass(states), config=config or {}, mode='auto', plan=None, plan_stale=False, entry_released=False,
                state=NS(room_temperature=18.0, outdoor_temperature=0.0, dhw_temperature=45.0),
                thermal=TM.ThermalModel(params), params=params, action={}, measured_power_kw=None, disinfecting=False)
    return PA.ArbiterInputs(**{**base, **kw})

def _plan(room=21.0, space=2.0, dhw=0.0):
    return NS(timestamps=[NOW + timedelta(minutes=15 * i) for i in range(96)], power_schedule=[space] * 96,
              dhw_power_schedule=[dhw] * 96, optimal_setpoints=[room] * 96)

# ---- b06 ----
@probe
def p_ae6b156d42():
    """holiday_dhw_windows: 'Same grammar as the ordinary windows.'"""
    from heatpump_optimizer import thermal_model as TM, dhw_schedule as S
    spec = 'weekend 08:00-09:00'
    hol = TM._holiday_dhw_windows({'holiday_dhw_windows': spec})
    got = S.windows_for_day(None, 0, [], holiday_windows=hol, holiday=True)
    ordinary = S.windows_for_day(S.parse_weekly_windows(spec), 0, S.parse_windows(spec))
    pair('p_ae6b156d42', len(got), len(ordinary))  # Monday windows for a weekend-only spec: holiday field vs ordinary field

@probe
def p_488a781fc3():
    """valve_outlet_temp_entity: 'In a house with two floors, answer both emitter questions ... without them nothing changes.'"""
    from heatpump_optimizer import valve_store as V, thermal_model as TM
    def run(mode):
        p = replace(TM.ThermalParameters(), two_zone_enabled=True, mixing_valve_mode=mode, upper_floor_emitter=None, lower_floor_emitter=None)
        vals = {'valve_outlet_temp_entity': 45.0, 'buffer_tank_temp_entity': 55.0, 'indoor_temp_entity': 18.0, 'lower_floor_temp_entity': 18.0}
        reader = NS(read=lambda k: NS(ok=k in vals, ok_value=vals.get(k), problem=None, value=vals.get(k)), read_bool=lambda k, **a: NS(ok=False, flag=None))
        shift = V.ValveCurveShift()
        state = NS(upper_floor_temperature=18.0, lower_floor_temperature=18.0, room_temperature=18.0, outdoor_temperature=0.0)
        with mock.patch.object(V, 'loop_stopped', lambda r: False):
            return round(V.observe_valve_shift(shift, reader, TM.ThermalModel(p), state, 10.0), 2)
    pair('p_488a781fc3', run('manual'), run('none'), 'K')  # learned shift planned with no emitter answers; perturbed: gate shut (no valve mode)

@probe
def p_9a5d92c446():
    """wood valve_outlet_temp_entity: 'if it is not set, a fire earns no credit unless a combi tank's hot water probe reads.'"""
    from heatpump_optimizer import tank_memory as T, external_heat as E
    from heatpump_optimizer.inputs import InputReading
    def run(combi, dhw, buf):
        probe_of = lambda key, v: InputReading(key, f'sensor.{key}' if v is not None else None, v)
        hp = T.tank_levels(combi, probe_of('dhw', dhw), probe_of('buf', buf), None, NOW, read_lower=False)[1]
        d = E.ExternalHeatDetector(E.ExternalHeatConfig(enabled=True))
        s = None
        for i in range(6):
            s = d.update(E.ExternalHeatObservation(now=NOW + timedelta(minutes=15 * i), outlet_temp=50.0, wood_top=70.0, wood_bottom=60.0, hp_tank_temp=hp, space_demand_kw=4.0, override=True))
        print('note combi', combi, 'hp_tank_temp', hp, 'displacement', s.displacement)
        return round(float(s.free_heat_kw or 0.0), 2)
    pair('p_9a5d92c446', run(True, 45.0, None), run(False, None, 35.0), 'kW')  # combi hot-water probe only; perturbed: buffer probe instead

@probe
def p_8b9fa115cb():
    """hybrid_source_enabled: 'The plan buys heat from the pump only where it is cheaper than the source.'"""
    from heatpump_optimizer.coordinator import ForecastArrays
    def run(price):
        c = _coord(mixing_valve_mode='manual', buffer_tank_volume=750.0, hybrid_source_enabled=True, hybrid_source_cost=0.05, dhw_tank_volume=200.0, dhw_enabled=True)
        n = 96; z = np.zeros(n)
        hz = ForecastArrays(np.full(n, price), np.full(n, -5.0), z, z, z, np.ones(n, dtype=bool), z)
        c._ctx._current_state.dhw_temperature = 30.0
        inputs = c._solve_record(NOW, hz).inputs
        r = _opt(c).optimize(inputs=inputs)
        dt = c._ctx._opt_config.dt_hours
        print('note price', price, 'source', 0.05, 'space_kwh', round(sum(r.power_schedule) * dt, 2), 'dhw_kwh', round(sum(r.dhw_power_schedule or []) * dt, 2))
        return tuple(round(sum(x or []) * dt, 2) for x in (r.dhw_power_schedule, r.power_schedule))
    dear = run(5.0); run(0.01)
    pair('p_8b9fa115cb', dear[0], dear[1], 'kWh')  # pump energy at 100x the source price: hot water; perturbed circuit: space heat, which the source can serve

# ---- b09 ----
@probe
def p_4af9b25f4b():
    """heat_pump_power_source: 'only metered heat over metered power is shown and graded as a measured COP.'"""
    from heatpump_optimizer import thermal_model as TM
    cap = TM.probe_install({'heat_pump_cop_entity': 'sensor.cop'})
    print('note', cap.cop_sensor, cap.measured_heat)
    pair('p_4af9b25f4b', int(cap.cop_measured(False)), int(replace(cap, cop_sensor=False).cop_measured(False)))  # COP sensor, no meters at all

@probe
def p_91326792a6():
    """heat_pump_heat_energy_entity: '... without one, or in a combined mode, an hour that heated the tank is not read as space heating.'"""
    from heatpump_optimizer import heat_energy as H
    def run(rise):
        m = H.HeatEnergyMeter()
        with mock.patch.object(H.HeatEnergyMeter, 'unplanned_charge', lambda self, split, cap=None: H.unplanned_charge(self.attribution(split), rise, cap)):
            return m.interval_space_heat_kw(5.0, (3.0, 0.0))
    pair('p_91326792a6', run(None), run(10.0), 'kW')  # unplanned tank charge: no tank thermometer vs a 10 K rise seen

@probe
def p_6add90f7e6():
    """house_flow_meter_entity: 'heat the radiators or floor actually received, which the house heat-loss learners read in place of the modelled delivery.'"""
    from heatpump_optimizer import thermal_model as TM
    def run(mode):
        m = TM.ThermalModel(replace(TM.ThermalParameters(), mixing_valve_mode=mode))
        s = TM.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0, buffer_tank_temperature=45.0)
        t = [m.simulate_step(s, 2.0, 0.0, dt_hours=1.0, house_heat_kw=kw) for kw in (1.0, 8.0)]
        return round(abs(t[1].room_temperature - t[0].room_temperature) + abs(t[1].slab_temperature - t[0].slab_temperature), 3)
    pair('p_6add90f7e6', run('none'), run('manual'), 'K')  # model state difference between 1 and 8 kW metered: unvalved vs valved

@probe
def p_45e0caec97():
    """pump_duty_mode: 'Control also holds that switch on inside a silent window and off outside one.'"""
    from heatpump_optimizer import pump_arbiter as PA
    cfg = {'heat_pump_capacity_limited_entity': 'switch.silent', 'quiet_silent_windows': '11:00-14:00'}
    c = NS()
    with mock.patch.object(PA.boost, 'held_for', lambda _c: NS(active=lambda ch, now: False)):
        a = PA._silent_target(c, _inp(cfg, mode='boost'), NOW); b = PA._silent_target(c, _inp(cfg), NOW)
    pair('p_45e0caec97', int(bool(a)), int(bool(b)))  # switch target inside the window: boost mode vs auto

@probe
def p_fcaf9a1e69():
    """pump_duty_mode: 'While Optimizer active is on, any change to those entities the optimizer did not make is written back at once.'"""
    from heatpump_optimizer import pump_arbiter as PA
    def run(hand):
        opts = ['Heating', 'Cooling', 'Heating + DHW', 'DHW']
        c = _coord({'select.mode': _st('Heating', options=opts)}, pump_duty_mode='control', heat_pump_mode_entity='select.mode')
        async def go():
            await PA.apply(c, NOW)
            first = len(c.hass.services.calls)
            c.hass.states.set('select.mode', _st(hand, options=opts))
            for m in (1, 10): await PA.apply(c, NOW + timedelta(minutes=m))
            print('note first pass writes', first, 'after hand set to', hand, c.hass.services.calls[first:])
            return len(c.hass.services.calls) - first
        return asyncio.run(go())
    pair('p_fcaf9a1e69', run('Cooling'), run('DHW'))  # writes back after a hand change to cooling; perturbed: to DHW

@probe
def p_dd93311387():
    """heat_pump_fault_text_entities: 'Any text other than OK, normal or an idle word is recorded as a code.'"""
    from heatpump_optimizer import fault_log as F
    words = ['running', 'heating', 'off', 'none', 'no fault']
    a = sum(F.code_text([w]) is not None for w in words)
    with mock.patch.object(F, 'HEALTHY', frozenset({'ok', 'normal', 'idle', ''})):
        b = sum(F.code_text([w]) is not None for w in words)
    pair('p_dd93311387', a, b)  # of 5 words that are not OK/normal/idle, how many are recorded

@probe
def p_33026f2fd8():
    """no_cooling_circuit: 'Off, a cooling mode is left alone and raises a repair.'"""
    from heatpump_optimizer import supply_hold as H
    def run(asks):
        raised = []
        inp = _inp({'heat_pump_mode_entity': 'select.mode'}, {'select.mode': _st('Cooling', options=['Cooling', 'Heating'])})
        with mock.patch.object(H.issues, 'set_issue', lambda *a, **k: raised.append(a)):
            H.note_cooling(NS(cooling_asked=False, return_since=None), inp, None, asks)
        return len(raised)
    with mock.patch.object(H, '_end_return', lambda *a: None):
        pair('p_33026f2fd8', run(False), run(True))  # repairs with a cooling mode and no heat asked; perturbed: heat asked

@probe
def p_b3966f3f60():
    """pump_duty_mode: 'hot water only for the hot-water share of the step and then heating' and '35 C or the weather curve,
    whichever is higher, when the plan is not in charge' (also said for a Return set-point)."""
    from heatpump_optimizer import duty_legs as D, pump_arbiter as PA
    a = D.leg_rule((1.0, 0.0), (300.0, 300.0)).first; b = D.leg_rule((0.0, 0.0), (300.0, 300.0)).first
    pair('p_b3966f3f60', a, b, 'first_leg')  # learned stop on hot water to heating; perturbed: nothing learned
    cfg = {'space_setpoint_unit': 'return', 'space_setpoint_entity': 'number.sp'}
    def hold():
        inp = _inp(cfg, {'number.sp': _st('30', min=20, max=60, step=0.5, unit='°C')})
        with mock.patch.object(type(inp.thermal), 'curve_flow_temp', lambda self, t: None):
            return PA._space_target(inp, None, NOW, None, boosted=False)
    x = hold()
    with mock.patch.object(PA, 'RETURN_SUPPLY_OFFSET_K', 0.0): y = hold()
    out('b3966f3f60_return_hold_observed', x, 'C'); out('b3966f3f60_return_hold_perturbed', y, 'C')

@probe
def p_dd039b4a9c():
    """pump_duty_mode: 'A hot-water-only stretch is capped at 90 minutes ... unless the room is already at its planned temperature.'"""
    from heatpump_optimizer import pump_arbiter as PA
    def run(mode):
        inp = _inp(mode=mode, plan=_plan(room=21.0), action={'space_reason': 'manual_plan', 'power_normalized': 0.0})
        held = NS(dhw_since=NOW - timedelta(minutes=120))
        return PA._leased(inp, held, 'dhw', NOW)
    pair('p_dd039b4a9c', run('comfort'), run('auto'), 'served')  # 120 min, room 18 under plan 21: pin holding space off vs plan

# ---- b10 ----
@probe
def p_ad5cf5c7aa():
    """heat_pump_supply_temp_entity: 'On its own the learned offset is recorded only.'"""
    from heatpump_optimizer import pump_arbiter as PA, thermal_model as TM
    def run(bias):
        p = replace(TM.ThermalParameters(), flow_curve_cop=False, flow_curve_bias=bias, mixing_valve_mode='none')
        inp = _inp({'space_setpoint_unit': 'flow', 'space_setpoint_entity': 'number.sp'},
                   {'number.sp': _st('30', min=20, max=70, step=0.1, unit='°C')}, params=p,
                   state=NS(room_temperature=20.0, outdoor_temperature=-30.0, dhw_temperature=45.0))
        print('note curve', inp.thermal.curve_flow_temp(-30.0), 'bias', bias)
        return PA._space_target(inp, None, NOW, None, boosted=False)
    pair('p_ad5cf5c7aa', run(8.0), run(0.0), 'C')  # not-in-charge flow set-point written, toggle off: learned bias 8 vs 0

@probe
def p_206f34a662():
    """dhw_disinfection_mode: 'Observe reads the switch and never writes it.'"""
    from heatpump_optimizer import disinfection as D
    def run(owned):
        calls = []
        async def svc(domain, service, *a, **k): calls.append(service)
        sw = D.DisinfectionSwitch({'dhw_disinfection_switch_entity': 'switch.x', 'dhw_disinfection_mode': 'observe'}, svc, lambda e: None)
        sw.load({'disinfection_owned': owned}); sw._readings = {'switch.x': (True, None)}
        with mock.patch.object(D.DisinfectionSwitch, '_flag_now', lambda self, e: not calls):
            asyncio.run(sw.release(NOW))
        return len(calls)
    pair('p_206f34a662', run(['switch.x']), run([]))  # writes in observe: a switch left owned from control vs none owned

@probe
def p_6d1aa0f5fe():
    """dhw_quantile_targets_enabled: 'Needs ... a couple of weeks of evidence.'"""
    from heatpump_optimizer import dhw_learning as L, dhw_planner as D, dhw_schedule as S, thermal_model as TM
    wins = [(2.0, 2.5), (6.0, 9.0), (17.0, 22.0)]
    def run(count):
        stats = NS(count=lambda l: count, quantile=lambda l, q: 8.0)
        label = D.draw_window_label(2.0, wins, 0.25)
        t = L.quantile_window_targets(stats, [label])
        p = replace(TM.ThermalParameters(), dhw_enabled=True, dhw_windows=wins, dhw_weekly_windows=None, dhw_window_ready_energy=t or {})
        opt = _planner(); opt.model.params = p
        floors = opt._dhw_window_floors(p, wins, np.arange(96) * 0.25, None, 0.25, 96, None)
        return round(float(floors[6][7]), 2)  # the step before the 02:00 window
    pair('p_6d1aa0f5fe', run(1), run(0), 'C')  # 02:00 window's ready temperature after one single observed window vs none

@probe
def p_67e487bf17():
    """peak_guard_enabled: 'holds back what it can for the rest of that window.'"""
    from heatpump_optimizer import power_guard as G
    def run(seq):
        g = G.GuardState()
        for i, kw in enumerate(seq):
            g.update(NOW + timedelta(minutes=i), 'w1', kw, 5.0, 0.0, floor_hold=False)
        return int(g.suppressing)
    pair('p_67e487bf17', run([9, 9, 1, 1]), run([9, 9, 9, 9]))  # still suppressing in the same window after two readings under

@probe
def p_4feb9046a6():
    """capacity_curve_enabled: 'a cold-snap plan stops promising output the machine has never produced.'"""
    from heatpump_optimizer import coordinator as C
    def run(samples):
        c = _coord(capacity_curve_enabled=True)
        c._learned.capacity_envelope.clear(); c._learned.capacity_envelope[-7] = [1.0, samples]
        caps = c._capacity_caps(np.array([-20.0] * 4), None)
        p_max = c._ctx._thermal_params.max_electrical_power
        print('note caps', None if caps is None else caps[0], 'p_max', p_max)
        return round(float(p_max if caps is None else caps[0]), 2)
    pair('p_4feb9046a6', run(C.CAPACITY_MIN_SAMPLES - 1), run(C.CAPACITY_MIN_SAMPLES), 'kW')  # cap at -20 C with 4 samples vs 5

# ---- b15 ----
@probe
def p_95c3044fe1():
    """set_boost.block: 'channel all with a duration (15 to 480 minutes) or extend blocks space heating, cooling and hot water together.'"""
    from heatpump_optimizer import boost as B
    def run(**kw):
        c = _coord()
        async def go():
            await B.set_block(c, B.CHANNEL_ALL, True, refresh=False, **kw)
            return len(B.held_for(c).blocked)
        return asyncio.run(go())
    pair('p_95c3044fe1', run(extend=timedelta(hours=1)), run(duration=timedelta(hours=1)))  # channels blocked, none live before

@probe
def p_6b292606a5():
    """set_mode: 'comfort: Maintain comfort temperature, ignore price optimization'."""
    def run(room):
        c = _coord(); c._mode = 'comfort'; c._ctx._current_state.room_temperature = room
        return c._fixed_mode_action()
    a, b = run(15.0), run(28.0)
    out('6b292606a5_comfort_power_room15', a['power'], 'kW'); out('6b292606a5_comfort_power_room28', b['power'], 'kW')
    out('6b292606a5_comfort_setpoint', a['setpoint'], 'C'); out('6b292606a5_comfort_normalized', a['power_normalized'], 'share')
    from heatpump_optimizer import pump_arbiter as PA
    def sp(plan_room):  # the indoor set-point the arbiter writes in comfort mode; action target is 21
        inp = _inp({'space_setpoint_entity': 'number.sp'}, {'number.sp': _st('20', min=5, max=30, step=0.5, unit='°C')},
                   mode='comfort', plan=_plan(room=plan_room), action=a)
        return PA._space_target(inp, inp.plan, NOW, None, boosted=False)
    pair('p_6b292606a5', sp(18.0), sp(21.0), 'C')  # follows the last plan's room trajectory; perturbed: plan room equals the comfort target

@probe
def p_e0fb76273a():
    """house_thermal_mass: 'Roughly 0.02 kWh/C per m2 ... for a timber house; heavy floors are counted under slab_thermal_mass instead.'"""
    from heatpump_optimizer import presets as R
    def run(lower):
        pr = R.BuildingPreset(structure=R.STRUCTURE_TIMBER_SLAB, lower_emitter=lower, two_zone=False, heated_area_m2=100.0)
        return R.derive(pr)['house_thermal_mass'] / 100.0
    pair('p_e0fb76273a', round(run(R.EMITTER_RADIATORS), 4), round(run(R.EMITTER_FLOOR), 4), 'kWh/C/m2')  # radiator house vs floor-heated

@probe
def p_0a5ba24a96():
    """radiator_power_fraction: 'Fraction of heat pump output going to radiators (upper floor).'"""
    from heatpump_optimizer import emitters as E, thermal_model as TM, const as K
    def run(upper):
        p = replace(TM.ThermalParameters(), two_zone_enabled=True, radiator_power_fraction=0.6, upper_floor_emitter=upper, lower_floor_emitter=K.EMITTER_RADIATORS)
        return round(sum(s for s, kind in zip(E.heat_shares(p), (upper, K.EMITTER_RADIATORS)) if kind == K.EMITTER_RADIATORS), 2)
    pair('p_0a5ba24a96', run(K.EMITTER_FLOOR), run(K.EMITTER_RADIATORS), 'share')  # radiators' actual share with the value at 0.6

@probe
def p_6903ffc04c():
    """radiator_power_fraction: '0.0 = all floor heating, 1.0 = all radiators.'"""
    from heatpump_optimizer import thermal_model as TM, const as K
    def run(answered):
        cfg = {'two_zone_mode': 'on', 'radiator_power_fraction': 0.0}
        if answered: cfg.update({K.CONF_UPPER_EMITTER: K.EMITTER_FLOOR, K.CONF_LOWER_EMITTER: K.EMITTER_FLOOR})
        return TM.ThermalParameters.from_config(cfg).radiator_power_fraction
    pair('p_6903ffc04c', run(True), run(False), 'share')  # stored 0.0 as loaded: both floor emitters answered vs unanswered

@probe
def p_ec4b0f7a9d():
    """buffer_cooling_rate: 'Learned automatically when a buffer tank temperature sensor is configured.'"""
    def run(mode):
        c = _coord({'sensor.buf': _st('45', unit='°C')}, mixing_valve_mode=mode, buffer_tank_temp_entity='sensor.buf', buffer_tank_volume=500.0)
        from heatpump_optimizer import thermal_learning as T
        L = c._learned; L._ports = replace_ports(L._ports)
        t0 = datetime.now(timezone.utc)
        async def go():
            with mock.patch.object(T.dt_util, 'now', lambda: t0): await L.async_learn_buffer(50.0)
            with mock.patch.object(T.dt_util, 'now', lambda: t0 + timedelta(hours=1)): await L.async_learn_buffer(49.8)
        asyncio.run(go())
        return L.buffer_cooling_samples
    pair('p_ec4b0f7a9d', run('manual'), run('none'))  # samples after two quiet readings: throttling valve vs none

class replace_ports:
    """The learner's ports with nothing frozen; every other port is production's."""
    def __init__(self, real): self._real = real
    def frozen(self, *a, **k): return None
    def __getattr__(self, n): return getattr(self._real, n)

@probe
def p_64552bdfa7():
    """dhw_schedule_enabled: 'When off, hot water is required around the clock.'"""
    from heatpump_optimizer import dhw_planner as D, thermal_model as TM
    def run(overrides):
        p = replace(TM.ThermalParameters(), dhw_schedule_enabled=False, dhw_windows=[(6.0, 8.0)], dhw_day_windows=overrides)
        opt = _planner(); opt.model.params = p
        win, _ = opt._effective_dhw_windows()
        return sum(e - s for s, e in D._dhw_windows_at(p, [0], 0, win, None))
    pair('p_64552bdfa7', run([[(6.0, 7.0)]] + [None] * 6), run(None), 'h')  # Monday's required hours, schedule off: weekday override vs none

@probe
def p_d30018eaa5():
    """set_thermal_parameters.dhw_windows: 'Leave empty to derive them from the learned usage profile.'"""
    from heatpump_optimizer import coordinator as C
    def run(params):
        c = _coord(); opt = _planner(c)
        p = replace(c._ctx._thermal_params, dhw_windows=[(6.0, 8.0)], dhw_schedule_enabled=True)
        opt.model.params = replace(p, **C._thermal_param_changes(params))
        return int(opt._effective_dhw_windows()[1])
    pair('p_d30018eaa5', run({}), run({'dhw_windows': ''}))  # 1 = learned windows in force: field left out vs explicit empty string

def _cap(frac, measured_kw):
    from heatpump_optimizer import quiet_windows as Q
    states = {'switch.lim': _st('on'), 'sensor.p': _st(str(measured_kw), unit='kW')}
    cfg = {'heat_pump_capacity_limited_entity': 'switch.lim', 'heat_pump_power_entity': 'sensor.p', 'power_entity': 'sensor.p', 'silent_mode_power_fraction': frac}
    from heatpump_optimizer import const as K
    cfg[K.CONF_POWER_ENTITY] = 'sensor.p'
    return Q.silent_cap_kw(cfg, states.get, 10.0)

@probe
def p_1005a90cdd():
    """quiet_silent_windows: 'caps electrical power inside them at the pump's measured silent-mode ceiling'."""
    from heatpump_optimizer import quiet_windows as Q
    a = _cap(0.8, 3.0)
    with mock.patch.object(Q, 'CAPACITY_FLOOR_FRACTION', 0.0): b = _cap(0.8, 3.0)
    pair('p_1005a90cdd', a, b, 'kW')  # cap for a 3 kW measured ceiling on 10 kW nameplate; perturbed: no floor

@probe
def p_701514bb21():
    """silent_mode_power_fraction: 'a measured silent-mode ceiling, where the pump exposes one, takes its place.'"""
    pair('p_701514bb21', _cap(0.8, 3.0), _cap(0.8, 7.0), 'kW')  # cap with measured 3 kW; perturbed: measured 7 kW (above the floor)

@probe
def p_1180963ad2():
    """simulate_plan.silent_mode_power_fraction: '1.0 caps nothing'."""
    from heatpump_optimizer import quiet_windows as Q
    a = _cap(1.0, 7.0)
    with mock.patch.object(Q, 'measured_ceiling_kw', lambda *a, **k: None): b = _cap(1.0, 7.0)
    pair('p_1180963ad2', a, b, 'kW')  # cap at fraction 1.0 with a measured ceiling; perturbed: none measured

@probe
def p_a07cad54e1():
    """simulate_plan.dhw_windows: 'An empty string simulates having no windows configured: ... or the whole day when the hot water schedule is off.'"""
    from heatpump_optimizer import whatif as W, dhw_planner as D, thermal_model as TM
    def run(overrides):
        c = _coord()
        p = replace(TM.ThermalParameters(), dhw_schedule_enabled=False, dhw_day_windows=overrides)
        _, sim = W.scratch_copies(c._ctx._opt_config, p, {'dhw_windows': ''})
        opt = _planner(c); opt.model.params = sim
        win, _ = opt._effective_dhw_windows()
        return sum(e - s for s, e in D._dhw_windows_at(sim, [0], 0, win, None))
    pair('p_a07cad54e1', run([[(6.0, 7.0)]] + [None] * 6), run(None), 'h')  # Monday's required hours in the what-if

@probe
def p_6b9c72a817():
    """quiet_off_windows example: '"weekend 23:00-07:00".' against the default hot water windows."""
    from heatpump_optimizer import quiet_windows as Q, const as K
    def run(spec):
        o = Q.overlap_problem(None, spec, K.DEFAULT_DHW_WINDOWS)
        if o: print('note', o.kind, o.window, o.other, o.day)
        return int(o is not None)
    pair('p_6b9c72a817', run('weekend 23:00-07:00'), run('weekend 23:00-06:00'))  # 1 = save refused

if __name__ == '__main__':
    for n in sys.argv[1:] or list(P):
        try: P[n]()
        except Exception as e: print('FAILED', n, repr(e)[:300], flush=True)
