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

@probe
def page_names():
    """options.error.freq_control_needs_modulating: 'set Compressor runs below min power, under House and heating system'."""
    import labels
    seen, menus, _ = asyncio.run(labels.render())
    O = S['options']['step']; where = [st for (fk, st), r in seen.items() if fk == 'options' and any(k == 'compressor_modulation' for _, k in r)]
    names = {t for b in O.values() for t in [b.get('title'), *b.get('menu_options', {}).values(), *[x.get('name') for x in b.get('sections', {}).values()]] if t}
    out('pages_named_House_and_heating_system', sum(n.lower() == 'house and heating system' for n in names))
    print('note field is on', where, [m['menu_options'][w] for w in where for m in O.values() if w in m.get('menu_options', {})])
    out('pages_named_control_Thermal_model_(expert)', sum(n == 'Thermal model (expert)' for n in names))

@probe
def thermal_page_asked_in_setup():
    """options.thermal_model.description: 'The raw numbers behind the thermal model, otherwise only asked during setup.'"""
    import labels
    seen, _, _ = asyncio.run(labels.render())
    page = {k for _, k in seen[('options', 'thermal_model')]} - {'after_save'}; setup = {k for (fk, st), r in seen.items() if fk == 'config' for _, k in r}
    print('note never asked', sorted(page - setup)); out('thermal_fields', len(page)); out('thermal_fields_never_asked_in_setup', len(page - setup))

@probe
def stale_screenshot():
    """docs/img/card/options-hot-water-by-day.png against the page production renders. SHOT is the picture's text, read by eye."""
    SHOT = {'dhw_windows': "Times hot water must be available, e.g. 06:00-08:30, 17:00-22:00. Different days can get different times with a day selector: 'weekdays 06:00-08:30, weekend 08:00-09:30', or specific days: 'Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30'. Without a selector the times apply every day.",
            'dhw_windows_by_day': 'On: each weekday field below overrides both the holiday and the ordinary windows for its day. Off: the holiday windows apply on days the holiday calendar is on, the ordinary windows everywhere else. Precedence, in one line: weekday field, then holiday windows, then the ordinary windows.',
            'holiday_dhw_windows': 'Same grammar as the ordinary windows. Used on days the holiday calendar is on, instead of weekday/weekend. Leave empty to keep the ordinary schedule.'}
    now = S['options']['step']['hot_water']['sections']['schedule']['data_description']
    n = lambda t: ' '.join(t.replace('"', "'").split())
    miss = [x for k, t in SHOT.items() for x in n(now[k]).replace('. ', '.\n').split('\n') if x not in n(t)]
    print('note shown by the page, absent from the picture:', miss); out('screenshot_sentences_missing', len(miss)); out('screenshot_fields_matching', sum(n(now[k]) == n(t) for k, t in SHOT.items()))
    out('after_save_option_shown_as_menu', int('menu' in S['selector']['after_save']['options'].values()))

@probe
def stale_setup_screens():
    """docs/img/setup/*.png: a sentence each picture shows, read by eye, looked up in the step production renders now."""
    norm = lambda o: ' '.join(json.dumps(o, ensure_ascii=False).split())
    T = S['config']['step']
    SHOWN = {'01-first-screen': ('user', 'Tibber uses your API token. Entity reads a Home Assistant price sensor such as Nord Pool.'),
             '03-menu': ('finish_setup', 'An entry is created only when this flow finishes.'),
             '04-quick-setup': ('quick_setup', "The next screen offers to read a heat pump device's entities"),
             '05-prefill-offer': ('device_prefill', 'A heat pump device in this install can answer several of these settings from its own entities.'),
             '06-prefill-result': ('device_prefill', "Read from the pump's DHW normal setpoint register (0194H), times 0.1."),
             '07-wizard-temperatures': ('temperature', 'Priced the same way as the minimum, and just as firm at any real price.')}
    stale = [k for k, (st, t) in SHOWN.items() if t not in norm(T[st]).replace('\\"', '"')]
    print('note sentence gone from the product:', stale)
    NOW = {'04-quick-setup': 'An answer that a sensor you chose already gives is switched on', '06-prefill-result': "Suggested from the device's hot water set-point entity", '07-wizard-temperatures': 'Priced less firmly than the minimum'}
    out('setup_screens_with_a_sentence_gone_perturbed_current_wording', sum(NOW.get(k, t) not in norm(T[st]) for k, (st, t) in SHOWN.items() if k in stale))
    out('setup_screens_with_a_sentence_gone', len(stale)); out('setup_screens_still_matching', len(SHOWN) - len(stale))
    out('02_switch_help_ends_with_restore_sentence_now', int('it is turned back on when Home Assistant stops' in norm(T['user_sensors'])))

@probe
def soft_floors():
    """make_model_figures.py 'guaranteed inside a frame'; make_readme_figures.py 'subject to comfort floor'."""
    import numpy as np, probes_b as B
    from heatpump_optimizer.coordinator import ForecastArrays
    def run(pmax):
        c = B._coord(heat_pump_max_power=pmax, heat_pump_min_power=0.5, dhw_enabled=True, dhw_tank_volume=300.0, house_heat_loss_coefficient=0.3)
        z = np.zeros(96); c._ctx._current_state.dhw_temperature = 20.0
        r = B._opt(c).optimize(inputs=c._solve_record(B.NOW, ForecastArrays(np.full(96, 1.0), np.full(96, -15.0), z, z, z, np.ones(96, dtype=bool), z)).inputs)
        keys = [k for k in vars(r) if 'temp' in k]; dhw = next((getattr(r, k) for k in keys if 'dhw' in k and getattr(r, k)), None); room = next(getattr(r, k) for k in keys if ('room' in k or 'indoor' in k or 'predicted' in k) and 'dhw' not in k and getattr(r, k))
        h = (12 + np.arange(len(dhw)) * 0.25) % 24; inside = (h >= 17) & (h < 22)
        return round(float(np.min(np.array(dhw)[inside])), 1), round(float(np.min(room)), 1), c
    lo = run(1.0); hi = run(9.0)
    out('tank_min_inside_frame_1kW_pump', lo[0], 'C (minimum 45)'); out('tank_min_inside_frame_perturbed_9kW_pump', hi[0], 'C')
    out('room_min_1kW_pump', lo[1], 'C (floor 18.5)'); out('room_min_perturbed_9kW_pump', hi[1], 'C')

@probe
def service_wood_price():
    """services.yaml simulate_plan.wood_price_sek_m3: selector 1 to 10000."""
    from heatpump_optimizer import services as V
    n = 0
    for v in (0, 20000, 50000):
        try: V.SERVICE_SCHEMA_SIMULATE_PLAN({'wood_price_sek_m3': v}); n += 1
        except Exception as e: print('note', v, repr(e)[:80])
    out('prices_outside_the_selector_the_action_accepts', n, 'of 3')
    import voluptuous as vol
    tight = V.SERVICE_SCHEMA_SIMULATE_PLAN; inner = tight if hasattr(tight, 'schema') and isinstance(tight.schema, dict) else None
    sch = vol.Schema({**inner.schema, vol.Optional('wood_price_sek_m3'): vol.All(vol.Coerce(float), vol.Range(1, 10000))}); k = 0
    for v in (0, 20000, 50000):
        try: sch({'wood_price_sek_m3': v}); k += 1
        except vol.Invalid: pass
    out('prices_accepted_perturbed_schema_1_to_10000', k, 'of 3')

@probe
def solar_paint_order():
    """make_card_figures.mjs 'Solar irradiance, a relative curve behind the price': order of the two paths in the drawn figure."""
    import re  # HPO_ANATOMY_SVG: the figure drawn by a card that paints its series in reverse (perturbation)
    t = open(os.environ.get('HPO_ANATOMY_SVG', 'docs/img/card/chart-anatomy.svg')).read(); ps = re.findall(r'<path[^>]*>', t)
    dash = [i for i, p in enumerate(ps) if 'dasharray' in p]; print('note', [p[:110] for p in ps[:4]])
    key = [re.search(r'data-key="(\w+)"', p) for p in ps]; key = [k and k[1] for k in key]
    out('solar_painted_after_price', int(key.index('solar') > key.index('price')), 'flag')

@probe
def preheat_before_off():
    """quiet_off_windows: 'The plan pre-heats before them.' Heat planned in the 6 h before an off window, with and without it."""
    import numpy as np, probes_b as B
    from heatpump_optimizer.coordinator import ForecastArrays
    def run(win):
        c = B._coord(heat_pump_max_power=6.0, heat_pump_min_power=0.5, house_heat_loss_coefficient=0.2, dhw_enabled=False, **({'quiet_off_windows': win} if win else {}))
        z = np.zeros(96)
        r = B._opt(c).optimize(inputs=c._solve_record(B.NOW, ForecastArrays(np.full(96, 1.0), np.full(96, -10.0), z, z, z, np.ones(96, dtype=bool), z)).inputs)
        q = np.array(r.power_schedule); h = (12 + np.arange(96) * 0.25) % 24
        return round(float(q[(h >= 12) & (h < 18)].sum() * 0.25), 2), round(float(q[(h >= 18) & (h < 23)].sum() * 0.25), 2)
    a, b = run('18:00-23:00'), run('')
    out('space_kwh_6h_before_the_off_window', a[0], 'kWh'); out('space_kwh_inside_the_off_window', a[1], 'kWh'); out('space_kwh_same_6h_without_a_window', b[0], 'kWh')

@probe
def knobs():
    """comfort_weight: 'the most effective knob you have' and 'almost like an ordinary thermostat' at 20."""
    import numpy as np, probes_c as K
    def run(**kw):
        b, r = K._solve(dhw=False, two_zone=False, opt_overrides=kw)
        room = np.asarray(r.room_temp_trajectory)[1:]
        return float(r.predicted_cost), float(r.baseline_cost), float(np.mean(np.abs(room - b['optimizer'].config.target_temp)))
    cw = {w: run(comfort_weight=w) for w in (0.1, 5.0, 20.0, 2000.0)}; pw = {w: run(price_weight=w) for w in (0.1, 1.0, 10.0)}
    out('cost_span_comfort_weight_0.1_to_20', round(cw[20.0][0] - cw[0.1][0], 2), 'SEK'); out('cost_span_price_weight_0.1_to_10', round(pw[0.1][0] - pw[10.0][0], 2), 'SEK')
    for w in (5.0, 20.0, 2000.0): out(f'cost_share_of_thermostat_at_{w:g}', round(cw[w][0] / cw[w][1], 2), 'ratio'); out(f'mean_distance_from_target_at_{w:g}', round(cw[w][2], 2), 'K')

@probe
def typed_heat_loss():
    """setup_check_reason.heat_loss_typed: 'the heat loss is typed in, not taken from the building answers'."""
    from heatpump_optimizer import setup_history as H, thermal_model as TM
    ok, _ = H._loss({}, TM.ThermalParameters()); out('never_typed_loss_counts_as_answered', int(ok), 'flag (0: reported as typed in)')

@probe
def future_stamp_text():
    """notifications.yaml input stale text for a time ahead of the clock on an input without an age limit."""
    import jinja2
    from heatpump_optimizer import inputs as I, notifier as N, const as K
    lim = I.max_age_for(K.CONF_POWER_ENTITY, on_change=True); d = N._inputs({'input_problems': [{'input': 'power', 'problem': 'stale', 'age_minutes': None, 'max_age_minutes': lim}]})
    data = next(iter(d.values())).data
    try: jinja2.Environment().from_string('{{ data.max_age_minutes | round(0) }}').render(data=data); r = 1
    except TypeError: r = 0
    print('note limit', lim); out('text_renders_without_a_limit', r, 'flag')

@probe
def stale_other_pictures():
    """A text read by eye from README and setup pictures, looked up in what makes it now."""
    gen = open('docs/img/readme/make_readme_figures.py').read(); import glob
    topo = ''.join(open(f).read() for f in glob.glob('custom_components/heatpump_optimizer/topology.py'))
    out('how_it_works_price_text_still_generated', int('Tibber + learned prior' in gen)); out('how_it_works_price_text_now_generated', int('Tibber or price entity' in gen))
    out('overview_line_still_generated', int('modelled as heat into the heat-pump tank' in topo)); out('overview_line_now_generated', int('modelled as wood heat into the buffer' in topo))

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    for n in sys.argv[1:] or list(P):
        try: P[n]()
        except Exception as e: print('FAILED', n, repr(e)[:300], flush=True)
