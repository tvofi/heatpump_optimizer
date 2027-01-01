"""Run probes: each drives a named production symbol and prints what it does against what a text of this seat says.
Metric: per probe, the observed production value named in its RESULT line.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s2/probes.py [probe ...]
Expected: RESULT lines as in REPORT.md, exact (counts). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64 cloud box.
"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '1')
import asyncio, json, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), 'tests', 'custom_components']
from unittest import mock
S = json.load(open('custom_components/heatpump_optimizer/strings.json'))
P = {}
def probe(f): P[f.__name__] = f; return f
def out(name, val, unit='count'): print(f'RESULT {name}={val} {unit}', flush=True)

@probe
def disinfection_retries():
    """issues.dhw_disinfection_write_failed: 'The write is retried on every update'."""
    from heatpump_optimizer import disinfection as D
    def run(cap):
        calls = []
        async def svc(*a, **k): calls.append(a); raise RuntimeError('refused')
        sw = D.DisinfectionSwitch({'dhw_disinfection_switch_entity': 'switch.x', 'dhw_disinfection_mode': 'control'}, svc, lambda e: 'off')
        async def go():
            for _ in range(10): await sw.turn_on(dhw_blocked=False)
        with mock.patch.object(D, 'ON_ATTEMPTS_PER_BOOST', cap): asyncio.run(go())
        return len(calls)
    out('disinfection_writes_in_10_updates', run(D.ON_ATTEMPTS_PER_BOOST)); out('disinfection_writes_perturbed_cap_100', run(100))

@probe
def breach_attribute():
    """issues.plan_below_*: the plan sensor's floor_breach_causes attribute."""
    from heatpump_optimizer import plan_breach as B
    d = {'mode': 'auto', 'predictive_info': {B._FIGURE['space']: 1.2, B._CAUSES['space']: ['idle_fuse', 'quiet_off']}}
    out('breach_attribute_present', int('floor_breach_causes' in B.breach_of(d, 'space')))

@probe
def frost_help_hidden():
    """options.entities: Frost hold help is filed under section `indoor`, the field renders in section `frost`."""
    import labels
    seen, _, _ = asyncio.run(labels.render())
    sec = S['options']['step']['entities']['sections']
    def shown(s): return sum(1 for (q, k) in seen[('options', 'entities')] if k.startswith('frost_hold') and k in s.get(q, {}).get('data_description', {}))
    out('frost_fields_rendered', sum(k.startswith('frost_hold') for _, k in seen[('options', 'entities')]))
    out('frost_fields_with_help', shown(sec))
    moved = json.loads(json.dumps(sec)); moved['frost']['data_description'] = {k: v for k, v in moved['indoor']['data_description'].items() if k.startswith('frost')}
    out('frost_fields_with_help_perturbed', shown(moved))

@probe
def curve_weekly_creep():
    """options.learning_features curve_learning_enabled: 'at most six tenths of a degree per week'."""
    from heatpump_optimizer import curve_learning as L
    from datetime import datetime, timedelta, timezone
    c = L.CurveLearner(); t = datetime(2027, 1, 1, 12, tzinfo=timezone.utc); b = []
    for d in range(60): c.record_day(t + timedelta(days=d), 1.0); b.append(c.bias)
    out('curve_max_creep_in_7_days', round(max(b[i] - b[i + 7] for i in range(53)), 2), 'K')
    c.observe(t + timedelta(days=61), -0.1); out('curve_bias_after_miss', c.bias, 'K')

@probe
def assistant_notes_cut():
    """assistant_setup_ai_task: 'the description you type' is sent / 'Free text added to the prompt above'."""
    from heatpump_optimizer import assistant as A
    for n in (150, 500):
        try: text = A.render_setup_prompt({}, 'en', 'x' * n)
        except Exception as e: text = ''; print('note', repr(e)[:200])
        out(f'assistant_notes_sent_of_{n}', text.count('x' * 1) - A.render_setup_prompt({}, 'en', '').count('x') if text else -1, 'chars')

@probe
def quick_setup_device_page():
    """config.device_prefill: 'A heat pump device in this install can answer several of these settings'."""
    import labels
    C = labels.C
    async def go():
        f = C.fresh_flow()
        await C.submit_first_screen(f, C.FIRST_SCREEN)
        return await f.async_step_quick_setup(None)
    r = asyncio.run(go())
    out('prefill_page_opened_without_any_device', int(r.get('step_id') == 'device_prefill'))

def _coord(**cfg):
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    return HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={'tibber_token': 'x', 'weather_entity': 'weather.home', **cfg}))

@probe
def headroom():
    """charge_ev blueprint: 'minus the current house draw'; 'enable a capacity tariff, and it reports'."""
    from datetime import date
    m = date.today().month; off = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][(m + 5) % 12]
    c = _coord(peak_tariff_enabled=True, peak_tariff_months=off); out('headroom_available_tariff_on_off_season', int(c._power_headroom()['available']))
    c = _coord(peak_tariff_enabled=True); out('headroom_available_tariff_on_in_season', int(c._power_headroom()['available']))
    c = _coord(main_fuse_amperes=20); c._measured_power = 2.0; c._measured_house_power = None
    a = c._power_headroom(); c._measured_house_power = 9.0; b = c._power_headroom()
    print('note', a['baseline_source'], '|', b['baseline_source'])
    out('headroom_without_house_meter', a['headroom_kw'], 'kW'); out('headroom_with_house_meter_9kW', b['headroom_kw'], 'kW')

@probe
def notification_texts():
    """notifications blueprint, rendered with payloads of production's notifier."""
    import jinja2, yaml
    from datetime import datetime
    from heatpump_optimizer import notifier as N
    class L(yaml.SafeLoader): pass
    L.add_constructor('!input', lambda l, n: 'INPUT:' + n.value)
    doc = yaml.load(open('blueprints/automation/notifications.yaml'), L)
    env = jinja2.Environment(); env.globals['as_timestamp'] = lambda v: datetime.fromisoformat(v).timestamp()
    env.filters['timestamp_custom'] = lambda v, f: datetime.fromtimestamp(v).strftime(f)
    msg = {c['alias']: c['sequence'][0]['data']['message'] for a in doc['action'] for c in a.get('choose', [])}
    with mock.patch.object(N, 'saving_includes_wood', lambda d: True):
        def receipt(**row):
            d = {'currency': 'SEK', 'insight': {'monthly_report': {'month': '2026-12', 'total_sek': 900.0}}, 'savings_months': [{'month': '2026-12', **row}]}
            return env.from_string(msg['Monthly receipt']).render(data=N._monthly_receipt(d)['receipt'].data)
        bad = receipt(savings_sek=None, savings_pct=None, saving_wood_cost='not_counted'); good = receipt(savings_sek=120.0, savings_pct=12.0, saving_wood_cost='estimated')
    print('note', bad)
    out('receipt_names_a_saving_it_did_not_state', int('less than' not in bad and 'The saving includes' in bad)); out('receipt_names_a_saving_control', int('less than' not in good and 'The saving' in good))
    occ = N._comfort({'min_temperature': 19.0, 'mode': 'auto', 'horizon': {'t': ['2027-01-12T03:00:00'], 'room': [18.7], 'space_reason': ['idle_coasting']}})
    text = env.from_string(msg['Comfort at risk']).render(data=occ['comfort'].data); print('note', ' '.join(text.split()))
    out('alert_below_minimum_and_above_floor', int('below your' in text and 'above the floor' in text))
    out('notifications_blueprint_entry_id_filters', str(doc).count('entry_id') - doc['blueprint']['description'].count('entry_id'))

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    for n in sys.argv[1:] or list(P):
        try: P[n]()
        except Exception as e: print('FAILED', n, repr(e)[:300], flush=True)
