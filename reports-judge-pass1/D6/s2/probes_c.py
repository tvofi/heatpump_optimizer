"""Run probes, third set: each executes a named production symbol and prints what it does against one user-facing sentence,
then the same value under one in-memory perturbation (or alternative input) that makes the sentence hold.
Metric: per probe, the observed production value named in its RESULT line.
Run: PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes_c.py [p_<row id> ...]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64 cloud box.
"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '1')
import asyncio, logging, sys
from datetime import datetime, timedelta, timezone
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), 'tests', 'custom_components']
from unittest import mock
import numpy as np
logging.disable(logging.CRITICAL)
P = {}
def probe(f): P[f.__name__] = f; return f
def out(name, val, unit='count'): print(f'RESULT {name}={val} {unit}', flush=True)
def r(x, n=3): return round(float(x), n)

def _coord(**cfg):
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    return HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={'tibber_token': 'x', 'weather_entity': 'weather.home', **cfg}))

def _solve(**spec):
    """One 24 h plan on tests/golden.py's builder; returns (built, result)."""
    import golden as G
    b = G.make(**spec)
    res = b['optimizer'].optimize(inputs=G.solve_inputs(
        initial_state=b['state'], prices=b['prices'], outdoor_temps=b['outdoor'], wind_speeds=b['wind'],
        precipitation=b['rain'], solar_radiation=b['solar'], start_time=G.START))
    return b, res

@probe
def p_2786fb5a5f():
    """slab_thermal_mass: 'Heat stored per degree in whatever the heat is delivered through: ... or, with radiators, the water and steel of the radiator circuit'."""
    for zones, two in (('one_zone', False), ('two_zone', True)):
        def diff(kind):
            runs = []
            for mass in (0.2, 20.0):
                over = {'slab_thermal_mass': mass, 'lower_floor_emitter': kind}
                if two: over['upper_floor_emitter'] = 'radiators'
                _, res = _solve(two_zone=two, dhw=False, param_overrides=over)
                runs.append((np.asarray(res.power_schedule), np.asarray(res.room_temp_trajectory)))
            return r(np.abs(runs[0][0] - runs[1][0]).max(), 6), r(np.abs(runs[0][1] - runs[1][1]).max(), 6)
        p, t = diff('radiators'); out(f'{zones}_radiators_max_plan_change_mass_0.2_vs_20', p, 'kW'); out(f'{zones}_radiators_max_room_change', t, 'K')
        p, t = diff('floor'); out(f'{zones}_perturbed_floor_max_plan_change', p, 'kW'); out(f'{zones}_perturbed_floor_max_room_change', t, 'K')

@probe
def p_b3a2c02938():
    """comfort_weight: 'Around 5 lets the house drift freely ... for the biggest savings; 10 ... closer to target; 20 behaves almost like an ordinary thermostat'."""
    from heatpump_optimizer import config_flow as CF
    for case, two in (('one_zone', False), ('two_zone', True)):
        money = {}
        for w in (0.5, 5.0, 10.0, 20.0):
            b, res = _solve(dhw=False, two_zone=two, opt_overrides={'comfort_weight': w})
            room = np.asarray(res.room_temp_trajectory)[1:]
            money[w] = res.predicted_cost + res.deferred_energy_cost
            out(f'{case}_weight_{w}_cost', r(res.predicted_cost), 'SEK'); out(f'{case}_weight_{w}_cost_plus_unstored_heat', r(money[w]), 'SEK')
            out(f'{case}_weight_{w}_thermostat_baseline_cost', r(res.baseline_cost), 'SEK')
            out(f'{case}_weight_{w}_mean_abs_dev_from_target', r(np.mean(np.abs(room - b['optimizer'].config.target_temp))), 'K')
            out(f'{case}_weight_{w}_room_min_max', f'{r(room.min(), 2)}/{r(room.max(), 2)}', 'degC')
        out(f'{case}_cheapest_solved_weight', min(money, key=money.get), 'weight')
        out(f'{case}_cheapest_perturbed_offer_floor_5', min((w for w in money if w >= 5), key=money.get), 'weight')
    low = [row.widget.config['min'] for row in CF._OPTION_FIELDS if row.key == 'comfort_weight']
    out('comfort_weight_offered_minimum', low[0] if low else 'not found', 'weight')

@probe
def p_470fde94de():
    """min_temperature: 'breaching it costs far more than the electricity saved, at prices a couple of orders of magnitude beyond real ones, so the plan holds above it'."""
    from heatpump_optimizer import optimizer as O, zone_solver as Z
    b, _ = _solve(dhw=False)
    p = b['optimizer'].model.params
    zones, n = Z.zone_table(p), 96
    def price_of_breach(l1):
        air = np.full((2, 1, n), 17.0); air[1, 0, 40] = 16.0
        pen, _pull = Z.comfort_terms(air, (21.0, 17.0, 23.0, 4.0), zones, b['optimizer'].config.comfort_weight, (l1, 0.0))
        return float(pen[1] - pen[0])
    saved_kwh = p.heat_loss_coefficient * 1.0 * 0.25 / p.cop_nominal_floored
    stored_kwh = (p.room_thermal_mass + p.slab_thermal_mass) / p.cop_nominal_floored
    cost = price_of_breach(O._COMFORT_FLOOR_L1)
    out('breach_penalty_one_quarter_1K', r(cost), 'SEK')
    out('breakeven_price_vs_loss_saved_that_quarter', r(cost / saved_kwh, 1), 'SEK/kWh')
    out('ratio_to_2.85_SEK_peak', r(cost / saved_kwh / 2.85, 1), 'x')
    out('breakeven_price_vs_1K_of_air_and_slab_not_stored', r(cost / stored_kwh, 2), 'SEK/kWh')
    def depth(scale, l1=O._COMFORT_FLOOR_L1):
        import golden as G
        real = G.prices
        with mock.patch.object(G, 'prices', lambda a, s: real(a, s) * scale), mock.patch.object(O, '_COMFORT_FLOOR_L1', l1):
            _, res = _solve(dhw=False, price_profile='winter_extreme', opt_overrides={'min_temp': 20.0},
                            state_overrides={'room_temperature': 21.0, 'slab_temperature': 23.0})
        room = np.asarray(res.room_temp_trajectory)[1:]
        return r(max(0.0, 20.0 - room.min())), int((room < 19.95).sum())
    for s in (1, 10, 100):
        k, steps = depth(s); out(f'plan_depth_under_floor_20_prices_x{s}', k, 'K'); out(f'plan_steps_under_floor_prices_x{s}', steps)
    k, steps = depth(1, 2000.0); out('plan_depth_x1_perturbed_floor_price_x1000', k, 'K'); out('plan_steps_x1_perturbed', steps)

@probe
def p_c06080b451():
    """dhw_legionella_enabled: 'Because the tank is now allowed to stay cool for long stretches, it is periodically heated'."""
    from heatpump_optimizer import const
    from heatpump_optimizer.thermal_model import ThermalParameters
    p = ThermalParameters(one_store=True, combi_potable_volume_l=2.0, dhw_enabled=True, dhw_legionella_enabled=True)
    out('combi_2L_enabled_cycle_active', int(p.legionella_cycle_active)); out('combi_2L_enabled_cycle_temp', p.dhw_cycle_temp, 'degC')
    with mock.patch.object(const, 'COMBI_LEGIONELLA_POTABLE_LIMIT_L', 0.0):
        out('perturbed_no_potable_limit_cycle_active', int(p.legionella_cycle_active))

@probe
def p_11843342e8():
    """buffer_tank_temp_entity: 'When set, the integration learns how fast the buffer tank loses heat'."""
    from harness import learners_of
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import mixing_valve as MV
    t0 = datetime(2026, 1, 10, 0, 0, tzinfo=timezone.utc)
    def run(mode):
        c = _coord(buffer_tank_temp_entity='sensor.buffer', mixing_valve_mode=mode)
        L = learners_of(c); before = L.buffer_cooling_rate
        async def go():
            for h in range(6):
                dt_util.freeze(t0 + timedelta(hours=h)); await L.async_learn_buffer(48.0 - 2.0 * h)
        try: asyncio.run(go())
        finally: dt_util.freeze(None)
        return L.buffer_cooling_samples, r(before, 4), r(L.buffer_cooling_rate, 4)
    n, a, b = run(MV.MODE_SMART_WRITE); out('throttling_valve_buffer_samples_after_5h', n); out('throttling_valve_rate_before_after', f'{a}/{b}', 'rate')
    with mock.patch.object(MV, 'is_throttling', lambda m: False):
        n, a, b = run(MV.MODE_SMART_WRITE)
    out('perturbed_not_throttling_samples', n); out('perturbed_rate_before_after', f'{a}/{b}', 'rate')

@probe
def p_4f28428cad():
    """buffer_tank_temp_entity: 'without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads'."""
    from heatpump_optimizer import external_heat as E, tank_memory as T
    from heatpump_optimizer.inputs import InputReading
    now = datetime(2026, 1, 10, 6, 0, tzinfo=timezone.utc)
    dhw = InputReading('dhw_temp_entity', 'sensor.dhw', value=40.0)
    level = T.tank_levels(True, dhw, InputReading('buffer_tank_temp_entity', None, problem='not_configured'), None, now)[1]
    def credit(hp):
        d = E.ExternalHeatDetector()
        d.state.active = True
        d._update_displacement(E.ExternalHeatObservation(now=now, outlet_temp=55.0, wood_top=70.0, wood_bottom=50.0, hp_tank_temp=hp, space_demand_kw=3.0))
        return r(d.state.displacement)
    out('combi_dhw_probe_only_buffer_level', level, 'degC'); out('combi_dhw_probe_only_wood_displacement', credit(level), 'fraction')
    out('perturbed_buffer_level_from_dhw_probe_displacement', credit(40.0), 'fraction')

@probe
def p_1f998f1ac8():
    """dhw_setpoint: '... the tank is brought to the temperature the expected hot water use needs ...; it is filled higher than that only when storing extra cheap heat pays off'."""
    def peak(pmin):
        _, res = _solve(price_profile='flat', config_overrides={
            'heat_pump_min_power': pmin, 'dhw_tank_volume': 300.0, 'dhw_daily_consumption': 60.0,
            'dhw_legionella_enabled': False, 'dhw_setpoint': 60.0}, state_overrides={'dhw_temperature': 45.0})
        dhw = np.asarray(res.dhw_power_schedule)
        return r(max(res.dhw_temp_trajectory[1:]), 2), r(dhw.sum() * 0.25, 2), r(res.dhw_heating_cost, 2)
    t, kwh, cost = peak(4.0); out('flat_price_min_4kW_peak_tank', t, 'degC'); out('flat_price_min_4kW_dhw_energy', kwh, 'kWh')
    t, kwh, cost = peak(0.3); out('perturbed_min_0.3kW_peak_tank', t, 'degC'); out('perturbed_min_0.3kW_dhw_energy', kwh, 'kWh')

@probe
def p_7d95be3796():
    """radiator_power_fraction: '0 means all heat goes to the floor slab, 1 means all of it goes to the radiators'."""
    from heatpump_optimizer import emitters as E
    from heatpump_optimizer.thermal_model import ThermalParameters
    def shares(upper, lower, f):
        p = ThermalParameters(two_zone_enabled=True, upper_floor_emitter=upper, lower_floor_emitter=lower, radiator_power_fraction=f)
        c = E.emitter_circuits(p)
        return r(sum(x.share for x in c if x.slab is not None)), r(sum(x.share for x in c if x.slab is None))
    for f in (0.0, 1.0):
        out(f'radiators_both_floors_fraction_{f}_slab_radiator_share', '%s/%s' % shares('radiators', 'radiators', f), 'share')
        out(f'perturbed_radiators_up_floor_down_fraction_{f}_slab_radiator_share', '%s/%s' % shares('radiators', 'floor', f), 'share')

def _loop_verdict(over_k, tempered, hours=12):
    from heatpump_optimizer import setup_check as S
    n = int(hours / S.SAMPLE_H)
    e = S.Evidence(c={'loop_return': np.full(n, 21.0 + over_k), 'indoor': np.full(n, 21.0)}, entity={}, floor_loop=True, loop_tempered=tempered)
    v = next(iter(S.loop_level(e)))
    return f'{v.state}:{v.why or "-"}'

@probe
def p_8b2455d121():
    """floor_return_temp_entity: 'With a floor loop, a reading more than 12 K above the room is ignored and raises a repair notice; a loop set to radiators ... has no such limit ..., except with radiators on both floors of a two-zone house'."""
    from heatpump_optimizer import slab_seed as Z, presets, zone_groups as G
    from heatpump_optimizer.thermal_model import ThermalParameters
    out('floor_loop_24K_over_ignored', int(Z.refusal(45.0, 21.0, None) == Z.REFUSED_ABOVE_ROOM))
    out('floor_loop_24K_unblended_tank_verdict', _loop_verdict(24.0, False), 'state')
    out('perturbed_tempered_loop_verdict', _loop_verdict(24.0, True), 'state')
    cfg = {'lower_floor_emitter': 'radiators'}
    light = ThermalParameters(slab_thermal_mass=0.05, lower_floor_emitter='radiators')
    out('radiator_loop_one_zone_limit', Z.above_room_limit(cfg, light), 'K')
    spec = G.ZoneGroupSpec(group_id='a', label='a', thermal_mass_kwh_per_k=2.0, ua_share=1.0)
    grouped = ThermalParameters(slab_thermal_mass=0.05, lower_floor_emitter='radiators', zone_groups=(spec,))
    out('radiator_loop_with_zone_groups_limit', Z.above_room_limit(cfg, grouped), 'K')

@probe
def p_4731fb898d():
    """floor_return_temp_entity: 'Do not use the heat pump's own return sensor: ... far warmer ..., and the plan would believe it is already full and plan no heating'."""
    from heatpump_optimizer import slab_seed as Z
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    from heatpump_optimizer.pump_signals import PumpSignals
    def slab(ret, limit):
        s = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=-5.0)
        Z.seed(ThermalModel(ThermalParameters()), s, ret, PumpSignals(), limit_k=limit)
        return r(s.slab_temperature, 2)
    out('slab_after_return_45_floor_loop', slab(45.0, Z.SLAB_SEED_MAX_ABOVE_ROOM_K), 'degC')
    out('slab_after_return_32_floor_loop', slab(32.0, Z.SLAB_SEED_MAX_ABOVE_ROOM_K), 'degC')
    out('perturbed_no_limit_slab_after_return_45', slab(45.0, float('inf')), 'degC')

@probe
def p_3697806818():
    """exceptions.process_worker_timeout: 'The optimization worker gave no answer within {minutes} minutes and was restarted'."""
    from harness import FakeHass
    from heatpump_optimizer import coordinator as C, worker_pipe as W
    def stalled():
        rd, wr = os.pipe()
        with os.fdopen(wr, 'wb', buffering=0) as stream, mock.patch.object(W, 'REPLY_FRAME_TIMEOUT_S', 0.2):
            try: W.send_job(stream, b'x' * 4_000_000)
            except W.ProcessWorkerTimeout as err: return err
            finally: os.close(rd)
    def minutes(err):
        async def boom(*a, **k): raise err
        async def go():
            with mock.patch.object(C, '_await_process', boom): await C._await_optimize(FakeHass(), None, None)
        try: asyncio.run(go())
        except Exception as e: return getattr(e, 'translation_placeholders', None) or repr(e)
    err = stalled()
    out('stall_deadline_in_production', W.REPLY_FRAME_TIMEOUT_S, 's')
    out('stalled_send_message_placeholders', minutes(err), 'min')
    with mock.patch.object(C, 'PROCESS_REPLY_TIMEOUT_S', W.REPLY_FRAME_TIMEOUT_S):
        out('perturbed_reply_deadline_equal_to_stall_placeholders', minutes(err), 'min')

@probe
def p_547628eacd():
    """space_setpoint_entity: 'turning Optimizer active off writes back the value it read before its first write'."""
    import plants as PL
    from harness import FakeState
    from heatpump_optimizer import pump_arbiter as A, off_restore
    def run(hand):
        c = PL._PaCoord(PL._PA_TUYA, duties='s' * 12)
        def at(m): asyncio.run(A.apply(c, PL._PA_T0 + timedelta(minutes=m)))
        at(1); first = c.hass.states.get('number.water_set').state
        sent = [v for d, _s, v in c.writes() if d == 'number']
        c.hass.states.set('number.water_set', FakeState(str(sent[-1]), attributes={'min': 25, 'max': 63}))
        if hand is not None:
            at(5)
            c.hass.states.set('number.water_set', FakeState(str(hand), attributes={'min': 25, 'max': 63}))
            at(10)
        n = len(c.writes()); c._mode = PL._PA_OFF
        async def off():
            await A.apply(c, PL._PA_T0 + timedelta(minutes=11))
            await off_restore.async_restore(c.hass, c.entry, c._config, 'off')
        asyncio.run(off())
        return sent, [v for d, _s, v in c.writes()[n:] if d == 'number']
    sent, back = run(45); out('value_before_first_write', 53, 'degC'); out('first_writes', sent, 'degC'); out('written_back_after_hand_edit_45', back, 'degC')
    with mock.patch.object(A, '_edited', lambda *a: False):
        _s, back = run(45)
    out('perturbed_no_edit_adoption_written_back', back, 'degC')

@probe
def p_7cea118361():
    """flow_min_lift_k: 'With Pump duty control at Control, the water set-point written at the plan's lowest power is the measured inlet water plus this'."""
    import plants as PL
    from harness import FakeState, SEPARATE_TANK, with_config
    def run(feedback):
        c = PL._PaCoord(PL._PA_TUYA, duties='s' * 12)
        c.hass.states.set('number.water_set', FakeState('40', attributes={'min': 25, 'max': 60}))
        c.hass.states.set('sensor.ret', FakeState('30', attributes={'unit_of_measurement': '°C'}))
        c.hass.states.set('sensor.sup', FakeState('38', attributes={'unit_of_measurement': '°C'}))
        c.hass.states.set('sensor.hp_power', FakeState('1.0', attributes={'unit_of_measurement': 'kW'}))
        c._optimization_result.power_schedule = [0.4] * 12
        c._measured_power = 1.0
        c._thermal_params = PL._PaNS(dhw_setpoint=48.0, dhw_tank_setpoint=48.0, dhw_max_temp=48.0, dhw_cycle_temp=None,
                                     min_electrical_power=0.4, max_electrical_power=2.0, **SEPARATE_TANK)
        with_config(c, {'flow_min_lift_k': 3.0, 'heat_pump_return_temp_entity': 'sensor.ret', 'heat_pump_supply_temp_entity': 'sensor.sup',
                        'heat_pump_power_entity': 'sensor.hp_power', 'space_setpoint_power_feedback': feedback})
        for m in (1, 2): PL._pa_run(c, m)
        return [v for d, _s, v in c.writes() if d == 'number' and v != 48.0]
    out('inlet_plus_lift', 33.0, 'degC'); out('writes_with_power_sensor_default_loop', run(True), 'degC')
    out('perturbed_feedback_off_writes', run(False), 'degC')

@probe
def p_8d92a152d8():
    """confidence_margins_enabled: 'the comfort floor rises by exactly that expected error — capped at 0.8 °C and shrinking ... as accuracy improves'."""
    c = _coord(confidence_margins_enabled=True)
    def margin(sigma, trust):
        with mock.patch.object(c._accuracy, 'sigma', lambda h: sigma), mock.patch.object(c._accuracy, 'trust', lambda: trust):
            m = c._confidence_margins(4)
        return None if m is None else r(m[0])
    out('margin_for_expected_error_0.6_trust_0.5', margin(0.6, 0.5), 'K')
    out('perturbed_trust_0_margin', margin(0.6, 0.0), 'K'); out('margin_for_expected_error_2.0_trust_0', margin(2.0, 0.0), 'K')

@probe
def p_07e768ef57():
    """price_tiles_enabled: 'After each scheduled optimization, price one what-if tile'."""
    from heatpump_optimizer import price_tiles as T
    from heatpump_optimizer.optimizer import OptimizationConfig
    specs = T.specs(OptimizationConfig(), 6.0)
    def empty(n=24):
        turn, t0 = T.Rotation(), datetime(2026, 1, 10, tzinfo=timezone.utc)
        return sum(T.take(turn, specs, t0 + timedelta(minutes=30 * i)) is None for i in range(n))
    out('tiles_in_rotation', len(specs)); out('solves_with_no_tile_of_24_at_30min', empty())
    with mock.patch.object(T, 'STEADY_REFRESH_HOURS', 0.0):
        out('perturbed_no_steady_clock_solves_with_no_tile', empty())

@probe
def p_89975886d7():
    """building_preset: 'starting values only — the self-learning model refines them from how your house actually behaves'. Drives every apply seam of the coordinator's thermal learner."""
    from harness import learners_of
    from heatpump_optimizer import presets, zone_learning
    derived = presets.derive(presets.BuildingPreset())
    names = {'house_thermal_mass': 'room_thermal_mass', 'house_heat_loss_coefficient': 'heat_loss_coefficient',
             'slab_thermal_mass': 'slab_thermal_mass', 'slab_heat_transfer': 'slab_heat_transfer'}
    def moved(preset):
        c = _coord(**preset); L = learners_of(c)
        def eff():
            p = c._thermal_params
            return {k: getattr(p, names[k]) * (p.house_heat_loss_scale if k == 'house_heat_loss_coefficient' else 1.0) for k in preset if k in names}
        start = eff()
        L._apply_house_scale(1.3); L._apply_cop_scale(1.2); L._apply_buffer_rate(1.5 * L.buffer_cooling_rate)
        L._apply_split('lower', zone_learning.Split()._replace(ratio=1.2))
        end = eff()
        return sorted(k for k in start if start[k] != end[k]), sorted(start)
    changed, have = moved(derived)
    out('preset_values_on_the_model', len(have)); out('preset_values_the_learner_seams_move', len(changed)); out('moved_keys', changed, 'keys')
    out('unmoved_keys', sorted(set(have) - set(changed)), 'keys')
    changed, have = moved({'house_heat_loss_coefficient': derived['house_heat_loss_coefficient']})
    out('perturbed_preset_gives_loss_only_moved_of', f'{len(changed)}/{len(have)}')

@probe
def p_6faecf948b():
    """upper_radiators_size: 'Radiators give much more heat from hotter water, and the plan counts on it'."""
    from heatpump_optimizer import emitters as E, mixing_valve as MV
    from heatpump_optimizer.thermal_model import ThermalParameters
    def bend(mode, evidence):
        p = ThermalParameters(two_zone_enabled=True, upper_floor_emitter='radiators', lower_floor_emitter='floor',
                              mixing_valve_mode=mode, emitter_evidence=evidence,
                              zone_emitters=E.read_zone_emitters({'upper': [{'kind': 'radiators', 'size': 8.0}]})[0])
        return r(max(c.bend for c in E.emitter_circuits(p) if c.kind == 'radiators'))
    def plan_change(mode, evidence):
        runs = [np.asarray(_solve(two_zone=True, dhw=False, param_overrides={
            'upper_floor_emitter': 'radiators', 'lower_floor_emitter': 'floor', 'mixing_valve_mode': mode, 'emitter_evidence': evidence,
            'zone_emitters': E.read_zone_emitters({'upper': [{'kind': 'radiators', 'size': s}]})[0]})[1].power_schedule) for s in (3.0, 30.0)]
        return r(np.abs(runs[0] - runs[1]).max(), 4)
    out('no_valve_radiator_bend_exponent_over_linear', bend(MV.MODE_NONE, 1.0))
    out('no_valve_plan_change_radiators_3kW_vs_30kW', plan_change(MV.MODE_NONE, 1.0), 'kW')
    out('valve_but_nothing_learned_bend', bend(MV.MODE_SMART_WRITE, 0.0))
    out('perturbed_valve_and_evidence_bend', bend(MV.MODE_SMART_WRITE, 1.0))
    out('perturbed_valve_and_evidence_plan_change', plan_change(MV.MODE_SMART_WRITE, 1.0), 'kW')

if __name__ == '__main__':
    for n in sys.argv[1:] or list(P):
        try: P[n]()
        except Exception as e: print('FAILED', n, repr(e)[:300], flush=True)
        else: print('done', n, flush=True)
