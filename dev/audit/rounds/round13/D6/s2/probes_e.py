"""Run probes, part 2: the 27 rows part 1 left unverifiable. Two drive production (backup heater text, hot-water band);
the others read the source that decides a claim about Home Assistant or the GCHV package (not findings, no perturbation).
Metric: per probe, the count or value named in its RESULT line; the two production probes also print the value under one in-memory perturbation.
Run: D6_REFS=<dir> PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes_e.py [probe ...]
D6_REFS (default ~/work/ref) is filled by:
  pip download --no-deps --ignore-requires-python homeassistant==2026.12.4 -d $D6_REFS
  git clone --depth 1 --filter=blob:none --sparse --branch 2026.12.4 https://github.com/home-assistant/core $D6_REFS/core && git -C $D6_REFS/core sparse-checkout set script/hassfest
  git clone --depth 1 https://github.com/tvofi/esphome-heating-monitor $D6_REFS/ehm   (read at 192bdf806ef158c32bafcaeff462707015f4b7eb)
Expected: RESULT lines exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64 cloud box.
"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '1')
import ast, glob, json, re, sys, time, zipfile
sys.path[:0] = ['tests', 'custom_components']
from datetime import datetime, timedelta, timezone
from unittest import mock
REFS = os.environ.get('D6_REFS', os.path.expanduser('~/work/ref'))
P = {}
def probe(f): P[f.__name__] = f; return f
def out(name, val, unit='count'): print(f'RESULT {name}={val} {unit}', flush=True)
def wheel():
    z = zipfile.ZipFile(glob.glob(REFS + '/homeassistant-2026.12.4*.whl')[0])
    return z, lambda n: z.read('homeassistant/components/' + n).decode('utf-8')

@probe
def backup_heater_type():
    """'any value but 7 means the pump has electric heat of its own': modbus_prefill.notes fills the sentence; the package's own
    option table for register 601 says what each value is."""
    from heatpump_optimizer import modbus_prefill as M
    from heatpump_optimizer.modbus_prefill import ResolvedRole  # noqa: F401 (the symbol the page resolves with)
    src = open(REFS + '/ehm/controls.yaml', encoding='utf-8').read()
    table = {int(n): name for name, n in re.findall(r'"([^"]+)": (\d+)', src.split('address: 0x0259')[1].split('- <<')[0])}
    electric = {n for n, name in table.items() if re.search('heater', name, re.I)}
    text = json.load(open('custom_components/heatpump_optimizer/strings.json', encoding='utf-8'))['options']['step']['modbus_prefill']['description']
    class S:
        def __init__(s, v): s.state = v
    def wrong(template):
        bad = []
        for n in table:
            snap = M.snapshot(lambda e: S(str(n)) if e == 'sensor.hp_gchv_r601' else None, M.candidates('hp'))
            page = template.replace('{backup_heater_type}', M.notes(snap)['backup_heater_type'])
            shown = re.search(r'register: (\S+) - any value but ([\d or]+) means', page)
            says = int(shown[1]) not in {int(x) for x in re.findall(r'\d+', shown[2])}
            if says != (n in electric): bad.append(n)
        return bad
    b = wrong(text)
    out('register_values_with_wrong_page_text', len(b)); out('wrong_value', b[0], f'({table[b[0]]})')
    out('wrong_values_perturbed_text_excepts_5_too', len(wrong(text.replace('any value but 7', 'any value but 5 or 7'))))

@probe
def band_width_by_lead():
    """chart-dashed-lines.svg: the band is the error made that far ahead, 'so it widens with lead time'."""
    from heatpump_optimizer import accuracy as A
    from heatpump_optimizer.const import LEAD_BUCKETS
    from heatpump_optimizer.published_plan import dhw_confidence_band
    T = datetime(2026, 1, 20, 6, 0, tzinfo=timezone.utc)
    def widths(errors):
        t = A.AccuracyTracker()
        for k, e in zip(LEAD_BUCKETS, errors): t.note_lead_prediction(T + timedelta(hours=k), k, 50.0 + e)
        for k in LEAD_BUCKETS: t.score_lead_predictions(T + timedelta(hours=k), 50.0)
        lo, hi = dhw_confidence_band(t, [50.0] * 48, 0.5)
        return [round((h - l) / 2, 2) for l, h in zip(lo, hi)]
    steps = lambda w: sum(b < a for a, b in zip(w, w[1:]))
    w = widths((2.0, 1.6, 1.2, 0.8, 0.4))
    out('band_half_width_1h_shrinking_record', w[1], 'K'); out('band_half_width_24h_shrinking_record', w[-1], 'K')
    out('steps_where_band_narrows', steps(w))
    real = A.AccuracyTracker.sigma
    with mock.patch.object(A.AccuracyTracker, 'sigma', lambda s, lead: max(real(s, k) for k in LEAD_BUCKETS if k <= max(lead, 1.0))):
        out('steps_where_band_narrows_perturbed_running_maximum', steps(widths((2.0, 1.6, 1.2, 0.8, 0.4))))
    out('steps_where_band_narrows_growing_record', steps(widths((0.4, 0.8, 1.2, 1.6, 2.0))))

@probe
def hassfest_either_place():
    """services.yaml header: a custom integration may keep names in either place, and nothing compares the copies."""
    f = next(n for n in ast.walk(ast.parse(open(REFS + '/core/script/hassfest/services.py').read())) if getattr(n, 'name', '') == 'validate_services')
    tests = [ast.unparse(n.test) for n in ast.walk(f) if isinstance(n, ast.If)]
    need = [t for t in tests if re.search(r"'(name|description)' not in", t)]
    out('hassfest_name_or_description_checks', len(need)); out('of_them_applied_to_custom_integrations', sum('integration.core' not in t for t in need))
    out('comparisons_of_a_yaml_text_with_its_translation', len(re.findall(r"schema(?:\['|\.get\('|\[\")(?:name|description)", ast.unparse(f))))

@probe
def weather_irradiance():
    """'your weather integration, which often does not publish irradiance at all'."""
    z, rd = wheel()
    w = sorted(n.split('/')[2] for n in z.namelist() if re.fullmatch(r'homeassistant/components/[^/]+/weather\.py', n))
    has = [p for p in w if re.search(r'solar_radiation|irradiance', rd(p + '/weather.py'))]
    out('core_weather_integrations', len(w)); out('of_them_naming_irradiance', len(has), ' '.join(has))
    out('irradiance_keys_in_the_weather_entity', len(re.findall('irradiance|solar_radiation', rd('weather/__init__.py') + rd('weather/const.py'))))

@probe
def cloud_republishes():
    """'A cloud integration can keep republishing its last known readings while the pump itself has dropped off the network'."""
    _, rd = wheel()
    out('myuplink_readings_checking_the_connection', sum('connectionState' in rd('myuplink/' + n) or 'def available' in rd('myuplink/' + n) for n in ('sensor.py', 'entity.py')))
    out('myuplink_separate_connected_signal', int('DeviceConnectionState.Connected' in rd('myuplink/binary_sensor.py')), 'flag')

@probe
def lan_unavailable():
    """'On a local (LAN) connection the sensors go unavailable by themselves'."""
    z, rd = wheel()
    local = ('stiebel_eltron', 'ecoforest', 'bsblan', 'nibe_heatpump', 'atag')
    out('local_heat_pump_integrations_read', len(local)); out('of_them_raising_UpdateFailed_on_a_failed_read', sum('raise UpdateFailed' in rd(p + '/coordinator.py') for p in local))
    out('coordinator_entity_available_follows_last_update', int('return self.coordinator.last_update_success' in z.read('homeassistant/helpers/update_coordinator.py').decode()), 'flag')
    out('modbus_entity_unavailable_on_empty_read', len(re.findall(r'if result is None:\s+self\._attr_available = False', rd('modbus/entity.py'))))

@probe
def polled_every_few_minutes():
    """'many pumps are only polled every few minutes': intervals of two minutes or more in core ('many' read as three makers; Daikin Onecta is the third, by its 200 calls a day)."""
    _, rd = wheel()
    out('melcloud_interval', re.search(r'DEFAULT_UPDATE_INTERVAL = (\d+)', rd('melcloud/coordinator.py'))[1], 'min')
    out('weheat_interval_per_pump', re.search(r'LOG_UPDATE_INTERVAL = (\d+)', rd('weheat/const.py'))[1], 's')
    out('daikin_onecta_shortest_even_interval', round(1440 / 200, 1), 'min')

if __name__ == '__main__':
    for n in sys.argv[1:] or list(P):
        try: P[n]()
        except Exception as e: print('FAILED', n, repr(e)[:300], flush=True)
    out('thread_factor', round(time.process_time() / max(time.thread_time(), 1e-9), 2), 'ratio'); out('load1', round(os.getloadavg()[0], 2), '')
    out('swapins', next((l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin ')), 0))
