"""Run probes, rows of batches b12-b14 and b16: each drives a named production symbol and prints what it does against the quoted sentence.
Metric: per probe, the observed production value named in its RESULT line, and the same value under one in-memory perturbation under which the sentence holds.
Run: PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes_d.py [probe ...]
Expected: RESULT lines exact (counts, flags, temperatures). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64 cloud box.
"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '1')
import asyncio, logging, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), 'tests', 'custom_components']
from datetime import timedelta
from types import SimpleNamespace
from unittest import mock
logging.disable(logging.CRITICAL)
P = {}
def probe(f): P[f.__name__] = f; return f
def out(name, val, unit='count'): print(f'RESULT {name}={val} {unit}', flush=True)

def _coord(states=None, **cfg):
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    return HeatPumpOptimizerCoordinator(FakeHass(states), FakeEntry(data={'tibber_token': 'x', 'weather_entity': 'weather.home', **cfg}))

def _state(value, **attrs):
    from harness import FakeState
    s = FakeState(value); s.attributes = attrs
    return s

@probe
def p_05514f0615():
    """issues.solve_failures: 'still showing -- and until recently acting on -- a plan computed at {last_success}.'"""
    from heatpump_optimizer import coordinator as C
    from homeassistant.util import dt as dt_util
    c = _coord(optimization_interval=15)
    c._pipeline.hub.solved_at = dt_util.now() - timedelta(minutes=15 * C.SOLVE_FAILURE_ISSUE_COUNT + 1)
    out('05514f0615_still_acting_when_notice_rises_15min', int(not c._plan_is_stale()), 'flag')
    with mock.patch.object(C, 'PLAN_STALE_FLOOR_MINUTES', 0.0):
        out('05514f0615_still_acting_perturbed_no_floor', int(not c._plan_is_stale()), 'flag')

@probe
def p_faf976461b():
    """issues.no_plan_after_start: 'has not finished its first plan ..., so the heat pump follows its own heating curve.'"""
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import heat_curve as H, off_restore as O
    from heatpump_optimizer.entry_config import EntryConfig
    async def go():
        hass = FakeHass({'number.curve': _state('3', min=-10, max=10, step=1)})
        entry, cfg = FakeEntry(), EntryConfig.from_mapping({'heat_curve_displace_entity': 'number.curve'})
        held = await O._armed_record(hass, entry); held.armed[H.CONSUMER] = None
        await O.async_let_go(hass, entry, cfg, 'stop')
        held.closing = False  # the next start, no plan yet: off=False, stale=False
        await O.async_cycle(hass, entry, cfg, False, False)
        return len([c for c in hass.services.calls if (c[2] or {}).get('entity_id') == 'number.curve']), int(H.CONSUMER in held.armed)
    w, armed = asyncio.run(go())
    out('faf976461b_curve_restore_writes_at_stop_and_planless_start', w); out('faf976461b_optimizer_offset_still_owed', armed, 'flag')
    with mock.patch.dict(O._STOP_RESTORES, {H.CONSUMER: True}):
        out('faf976461b_curve_restore_writes_perturbed_stop_true', asyncio.run(go())[0])

@probe
def p_3358b15d95():
    """options.error.pv_forecast_no_unit: 'That forecast series has no recognised power or energy unit (..., kWh or MWh).'"""
    from heatpump_optimizer import pv_forecast as F
    rows = [{'start': f'2027-01-01T{h}:00:00+00:00', 'value': 1.0} for h in (10, 11)]
    async def go(kind):
        state = _state('1', forecast=rows, forecast_unit='kWh', forecast_kind=kind)
        hass = SimpleNamespace(states=SimpleNamespace(get=lambda e: state))
        return (await F.save_errors(hass, ['sensor.pv'])).get(F.CONF_PV_FORECAST_ENTITIES, 'none')
    out('3358b15d95_error_for_kWh_sample_series', asyncio.run(go('sample')), 'key')
    out('3358b15d95_error_perturbed_kWh_period_series', asyncio.run(go('period')), 'key')

@probe
def p_726bdbc231():
    """options.error.prefill_nothing_suggested: 'no entity it maps holds a value, or every value is already set here.'"""
    from heatpump_optimizer import config_flow as F
    snap = {'r406': ('sensor.dhw_min', '63', 1.0)}  # a held value, unset here, above the field's maximum
    out('726bdbc231_suggestions_for_held_unset_63C', len(F._suggestions(snap, {})))
    with mock.patch.object(F, '_prefill_fits', lambda k, v: True):
        out('726bdbc231_suggestions_perturbed_no_range_filter', len(F._suggestions(snap, {})))

@probe
def p_87e25dbf50():
    """issues.dhw_disinfection_reverted: 'The optimizer turned on {entity_id} ..., and the heat pump switched it back off or did not accept it, twice'."""
    from heatpump_optimizer import disinfection as D
    def run(reading):
        calls = []
        async def svc(*a, **k): calls.append(a)
        sw = D.DisinfectionSwitch({'dhw_disinfection_switch_entity': 'switch.x', 'dhw_disinfection_mode': 'control'}, svc, lambda e: reading)
        async def go():
            for _ in range(2): await sw.turn_on(dhw_blocked=False)
        asyncio.run(go())
        return len(calls), int(sw.unhonoured)
    n, u = run('unavailable'); out('87e25dbf50_writes_when_switch_unavailable', n); out('87e25dbf50_notice_condition_when_unavailable', u, 'flag')
    n, u = run('off'); out('87e25dbf50_writes_perturbed_switch_reads_off', n)

@probe
def p_5cda3fbd5a():
    """issues.pump_mode_unreadable_heat: 'until now the plan was still being held to what that mode can deliver.'"""
    from heatpump_optimizer import pump_arbiter as A, pump_mode as M
    from heatpump_optimizer.pump_signals import PumpSignals
    sig = PumpSignals(mode=M.capability(M.MODE_HEAT), mode_observed=True)
    def blocked(duty):
        inp = SimpleNamespace(mode='auto', config={'pump_duty_mode': duty})
        return int(A.own(SimpleNamespace(arbiter_inputs=lambda: inp), sig).dhw_blocked)
    out('5cda3fbd5a_plan_held_to_Heating_under_duty_control', blocked(A.DUTY_CONTROL), 'flag')
    out('5cda3fbd5a_plan_held_to_Heating_perturbed_duty_off', blocked('off'), 'flag')

def _judge(**kw):
    from heatpump_optimizer import running_cycle as R
    base = dict(peak=50.0, target=60.0, why=None, cause='bound', unhonoured=False, probe=True, pending=False, attempt_peak=None, margin_k=1.0)
    return R.judge(**{**base, **kw})

@probe
def p_cdc4fdc43f():
    """issues.dhw_legionella_overdue: 'tried again about a day after each try that falls short, or after a whole interval where the tank stopped warming; a separate notice says what ended the last one.'"""
    v = _judge(limits_c=(55.0, None))  # cause 'bound': the tank was still warming
    out('cdc4fdc43f_whole_interval_although_still_warming', int(v.stalled), 'flag')
    out('cdc4fdc43f_attempts_stamped_after_cut_off', int(_judge(why='cut_off').stamp))
    out('cdc4fdc43f_notice_after_hand_end', _judge(why='hand').notice, 'key')
    out('cdc4fdc43f_notice_after_unhonoured_end', _judge(unhonoured=True).notice, 'key')
    out('cdc4fdc43f_whole_interval_perturbed_no_limit', int(_judge().stalled), 'flag')

@probe
def p_eba01f8118():
    """issues.dhw_legionella_overdue: 'Where off windows leave the pump no unbroken stretch long enough to hold the temperature, no cycle is planned until one opens'."""
    import numpy as np
    from heatpump_optimizer.dhw_charges import place_legionella_step
    prices = np.ones(96); off = np.ones(96, bool); off[40] = False  # one free 15-min step
    out('eba01f8118_step_placed_with_one_free_step', place_legionella_step(prices, 0, 96, off), 'index')
    off[40] = True
    out('eba01f8118_step_placed_perturbed_no_free_step', place_legionella_step(prices, 0, 96, off), 'index')

def _off_step_write(temp, headroom):
    from harness import FakeHass
    from heatpump_optimizer import pump_arbiter as A
    from heatpump_optimizer.thermal_model import ThermalParameters
    hass = FakeHass({'number.dhw': _state('50', min=30, max=75, step=5, unit_of_measurement='°C')})
    params = ThermalParameters(dhw_setpoint=50.0, dhw_legionella_temp=temp, dhw_cycle_headroom_c=headroom)
    return A.cycle_write(hass, {'pump_duty_mode': A.DUTY_CONTROL, 'dhw_setpoint_entity': 'number.dhw'}, params)

@probe
def p_e9c5066437():
    """issues.dhw_legionella_off_step: 'the cycle never writes above the temperature you chose, so it writes {written} C.'"""
    out('e9c5066437_written_for_chosen_58_free_disinfection_headroom_5', _off_step_write(58.0, 5.0).written_c, 'C')
    out('e9c5066437_written_perturbed_headroom_0', _off_step_write(58.0, 0.0).written_c, 'C')

@probe
def p_9968584d08():
    """issues.dhw_legionella_off_step: 'retried about a day later, or only after a whole anti-legionella interval if no tank temperature sensor is set.'"""
    from heatpump_optimizer import running_cycle as R
    from homeassistant.util import dt as dt_util
    written = _off_step_write(58.0, 0.0).written_c
    def run(hours_at_written):
        t = dt_util.now(); c = R.RunningCycle(t, t, shown=True)
        for m in range(0, int(hours_at_written * 60) + 1, 5): c.note_peak(written, t + timedelta(minutes=m))
        cause = c.cause(None, True, t + timedelta(minutes=int(hours_at_written * 60)))
        return cause, int(_judge(peak=written, target=58.0, cause=cause).stalled)
    cause, whole = run(4); print('note cause', cause, 'written', written)
    out('9968584d08_whole_interval_with_probe_tank_parked', whole, 'flag')
    cause, whole = run(0.25); print('note cause', cause)
    out('9968584d08_whole_interval_perturbed_tank_not_stalled', whole, 'flag')

@probe
def p_b287b6a5f4():
    """issues.dhw_legionella_above_setpoint: 'the rest of the time it is never charged above {setpoint} C.'"""
    from heatpump_optimizer.thermal_model import ThermalParameters, dhw_step_target_c
    def run(one_store):
        p = ThermalParameters(one_store=one_store, dhw_setpoint=45.0, dhw_min_temp=45.0)
        return round(dhw_step_target_c(p, False), 1)
    out('b287b6a5f4_everyday_charge_combi_setpoint_45', run(True), 'C')
    out('b287b6a5f4_everyday_charge_perturbed_separate_tank', run(False), 'C')

@probe
def p_6b697a6be8():
    """issues.comfort_band_contradiction*: 'the plan keeps running, just in permanent slight violation of a band it can never satisfy.'"""
    from heatpump_optimizer import comfort_band as B
    from heatpump_optimizer.optimizer import OptimizationConfig
    def run(cfg):
        codes = [v.code for v in B.violations({}, cfg)]
        bounds = [OptimizationConfig.from_mapping(cfg).get_temp_bounds(h) for h in range(24)]
        return codes, sum(lo > hi for lo, hi in bounds)
    base = {'comfort_temp_day': 21.0, 'comfort_temp_night': 21.0, 'min_temperature': 18.0, 'max_temperature': 24.0}
    for name, cfg in (('min_above_target', {**base, 'min_temperature': 20.0, 'target_temperature': 19.0}),
                      ('max_below_target', {**base, 'target_temperature': 24.0, 'max_temperature': 23.0}),
                      ('day_outside_band', {**base, 'comfort_temp_day': 25.0, 'target_temperature': 21.0})):
        codes, empty = run(cfg); print('note', name, codes)
        out(f'6b697a6be8_{name}_hours_with_unsatisfiable_band', empty, 'hours')
    codes, empty = run({**base, 'min_temperature': 22.0, 'max_temperature': 20.0, 'target_temperature': 21.0})
    out('6b697a6be8_hours_unsatisfiable_perturbed_min_above_max', empty, 'hours')

@probe
def p_cf29adcf2f():
    """issues.pump_mode_cooling_cool: 'while the mode reads cooling, the optimizer does not switch the pump on or off'."""
    from heatpump_optimizer import boost as B
    from homeassistant.util import dt as dt_util
    now = dt_util.now()
    def run(channels):
        held = B.BoostState(blocked={c: now + timedelta(hours=1) for c in channels})
        return B.supply_link(held, None, cooling=True, switch_on=True, now=now)
    out('cf29adcf2f_switch_write_cooling_full_block', run(B.CHANNELS), 'value')
    out('cf29adcf2f_switch_write_perturbed_no_block', run(()), 'value')

@probe
def p_e8ed8239e4():
    """issues.setup_check_outlet_limit: 'its hottest water is then {value} each time.'"""
    import numpy as np
    from heatpump_optimizer import setup_check as S
    def run(tops):
        hw, tank, supply = [], [], []
        for t in tops:
            hw += [0, 1, 1, 0]; tank += [40, 42, 44, 45]; supply += [30, t, t, 30]
        e = S.Evidence(entity={}, c={'hot_water': np.array(tank, float), 'pump_supply': np.array(supply, float)}, dhw=True,
                       hot_water=np.array(hw, float), set_point=np.full(len(hw), 55.0))
        v = next(iter(S.outlet_limit(e)))
        return v.state, v.value, sum(abs(t - v.value) <= S.SENSORS_DIFFER_K for t in tops)
    for label, tops in (('', [52, 52, 52, 52, 47, 47, 47, 47]), ('perturbed_equal_tops_', [52] * 8)):
        state, value, near = run(tops); print('note', state)
        out(f'e8ed8239e4_{label}value', value, 'C'); out(f'e8ed8239e4_{label}runs_of_8_within_1K_of_value', near)

@probe
def p_0c20eecb7a():
    """services.run_optimization: 'recomputes the optimal heat pump schedule ..., actuates it and publishes it'."""
    from heatpump_optimizer import boost, solve_gate
    def run(mode):
        c = _coord(); c._mode = mode; acted, solved = [], []
        async def solve():
            solved.append(1); boost.adopt_plan(c, {'mode': 'optimized', 'heat_pump_on': True}); return None
        async def nothing(*a, **k): return []
        async def actuate(): acted.append(boost.plan_base(c)['mode']); return []
        async def refresh():
            with mock.patch.object(c, '_async_read_inputs', nothing), mock.patch.object(c, '_actuate_plan', actuate):
                await c._async_update_data()
            c.last_update_success = True
        with mock.patch.object(c, 'async_run_optimization', solve), mock.patch.object(c, 'async_refresh', refresh), \
                mock.patch.object(c, '_get_current_price', lambda: 1.0):
            asyncio.run(solve_gate.async_optimize_now(c))
        return len(solved), acted[-1] if acted else 'nothing'
    n, a = run('comfort'); out('0c20eecb7a_solves_in_comfort', n); out('0c20eecb7a_action_actuated_in_comfort', a, 'mode')
    n, a = run('auto'); out('0c20eecb7a_action_actuated_perturbed_auto', a, 'mode')

@probe
def p_3c779c805e():
    """services.set_away.return_time: 'Omit to leave the stored time.'"""
    from homeassistant.util import dt as dt_util
    def run(active):
        c = _coord(); when = (dt_util.now() + timedelta(days=3)).isoformat()
        async def go():
            await c.async_set_away(True, when, refresh=False)
            assert c._away_state.override_return_iso
            await c.async_set_away(active, refresh=False)
        asyncio.run(go())
        return int(c._away_state.override_return_iso is not None)
    out('3c779c805e_time_kept_active_false_time_omitted', run(False), 'flag')
    out('3c779c805e_time_kept_perturbed_active_omitted', run(None), 'flag')

@probe
def p_b535b915ef():
    """services.apply_schedule.dhw_setpoint: 'Tank temperature the plan heats toward.'"""
    import numpy as np
    from heatpump_optimizer.dhw_planner import DhwPlanner
    from heatpump_optimizer.optimizer import OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
    def run(litres):
        p = ThermalParameters(dhw_setpoint=60.0, dhw_min_temp=40.0, dhw_daily_consumption=litres)
        d = DhwPlanner(ThermalModel(p), OptimizationConfig())
        ready = d._dhw_window_floors(p, [(6.0, 8.0)], np.arange(96) * 0.25, None, 0.25, 96, None)[6]
        return round(float(ready.max()), 1)
    out('b535b915ef_max_ready_temp_setpoint_60_draw_100l', run(100.0), 'C')
    out('b535b915ef_max_ready_temp_perturbed_draw_2000l', run(2000.0), 'C')

@probe
def p_96082facf4():
    """services.apply_schedule.target_temperature: 'Indoor temperature the plan holds.'"""
    from heatpump_optimizer import optimizer as O
    def aimed(**kw):
        cfg = O.OptimizationConfig.from_mapping({'comfort_temp_day': 21.0, 'comfort_temp_night': 20.0, **kw})
        t, lo, hi, _ = O._comfort_bounds(cfg, [(h, None) for h in range(24)], None, None, None)
        return t, lo, hi
    def moved(a, b): return round(float(max(abs(x - y).max() for x, y in zip(a, b))), 2)
    base = aimed(target_temperature=19.0)
    out('96082facf4_max_move_of_targets_and_bounds_target_19_to_23', moved(base, aimed(target_temperature=23.0)), 'K')
    out('96082facf4_max_move_perturbed_comfort_day_21_to_23', moved(base, aimed(target_temperature=19.0, comfort_temp_day=23.0)), 'K')

@probe
def p_0313b8b4de():
    """services.restore_learned_snapshot: 'the most recent weekly snapshot that was captured while all inputs were healthy'."""
    from homeassistant.util import dt as dt_util
    def run(bad):
        states = {e: _state('5', unit_of_measurement=u) for e, u in (('sensor.in', '°C'), ('sensor.out', '°C'), ('sensor.kw', 'kW'), ('sensor.tank', '°C'))}
        states[bad] = _state('unavailable')
        for s in states.values(): s.last_updated = s.last_reported = s.last_changed = dt_util.utcnow()
        c = _coord(states, indoor_temp_entity='sensor.in', outdoor_temp_entity='sensor.out', power_entity='sensor.kw', dhw_temp_entity='sensor.tank')
        async def go():
            async def nothing(*a, **k): return None
            with mock.patch.object(c, '_fetch_tibber_prices', nothing), mock.patch.object(c, '_fetch_weather_forecast', nothing, create=True):
                await c._async_read_inputs()
            return c._inputs_unhealthy()
        why = asyncio.run(go()); print('note', bad, why)
        return int(why is None)
    out('0313b8b4de_snapshot_tagged_healthy_tank_probe_unavailable', run('sensor.tank'), 'flag')
    out('0313b8b4de_snapshot_tagged_healthy_perturbed_indoor_unavailable', run('sensor.in'), 'flag')

@probe
def p_339253722b():
    """services.restore_learned_snapshot: 'Nothing is lost permanently: learning simply continues from the restored point.'"""
    from homeassistant.util import dt as dt_util
    def run(snapshot_first):
        c = _coord(); c._snapshots_loaded = True
        async def go():
            ring = c._snapshot_ring
            ring.take(dt_util.now() - timedelta(days=7), c._learner_snapshot_payloads(), {}, True)
            c._learned.house_heat_loss_scale, c._learned.house_heat_loss_samples = 1.37, 137
            if snapshot_first: ring.take(dt_util.now(), c._learner_snapshot_payloads(), {}, False)
            with mock.patch.object(ring, 'undo_target', lambda: ring.snapshots[0]):
                assert await c.async_restore_learned_snapshot()
        asyncio.run(go())
        kept = [s['learners']['thermal_learning'] for s in c._snapshot_ring.snapshots] + [c._learned.payload()]
        return sum(137 in p.values() for p in kept)
    out('339253722b_copies_of_pre_restore_learning_left', run(False))
    out('339253722b_copies_left_perturbed_snapshot_taken_first', run(True))

@probe
def p_c31b4ad4e1():
    """services.reset_heat_loss_learners: 'Only these two are reset: ... are left as they are.'"""
    from heatpump_optimizer import thermal_learning as T, zone_learning as Z
    def run(group):
        c = _coord(); L = c._learned
        if group: L.splits['upstairs'] = Z.Split(1.3, 40)
        seen = []
        real = L._apply_split
        def apply(zone, split): seen.append(zone); real(zone, split) if zone == Z.LOWER else L.splits.__setitem__(zone, split)
        with mock.patch.object(L, '_apply_split', apply): asyncio.run(L.async_reset())
        return len([z for z in seen if z != Z.LOWER]), L.splits['upstairs'].ratio if group else None
    n, r = run(True); out('c31b4ad4e1_extra_group_ratios_reset', n); out('c31b4ad4e1_group_ratio_after_reset_was_1.3', r, 'ratio')
    out('c31b4ad4e1_extra_ratios_reset_perturbed_no_groups', run(False)[0])

if __name__ == '__main__':
    for n in sys.argv[1:] or list(P):
        try: P[n]()
        except Exception as e: print('FAILED', n, repr(e)[:300], flush=True)
