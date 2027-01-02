"""Every notice and every kind of house against the line. No healthy house may read a fault.

usage: PYTHONPATH=.:tests/hastub:<this folder> python3 kinds.py
"""
import itertools, json, pathlib, sys
import all_well as aw
from custom_components.heatpump_optimizer import const as K, messages, notifier
from custom_components.heatpump_optimizer.entry_config import EntryConfig
from custom_components.heatpump_optimizer.thermal_model import probe_install

ROOT = pathlib.Path(__file__).resolve().parents[7]
COMP = ROOT / 'custom_components' / 'heatpump_optimizer'
texts = json.loads((pathlib.Path(__file__).parent / 'texts.json').read_text('utf-8'))
issues = json.loads((COMP / 'strings.json').read_text('utf-8'))['issues']

print('== 1. every notice text through the line, a house that is otherwise well')
by = {}
for key in issues:
    got = aw.line(aw.Facts(notices={key: False})).state
    quiet = aw.line(aw.Facts(notices={key: True})).state
    by.setdefault((got, quiet), []).append(key)
for (got, quiet), keys in sorted(by.items(), key=lambda kv: aw.STATES.index(kv[0][0])):
    print(f'{got:11s} ignored: {quiet:9s} {len(keys):3d}  {" ".join(keys)}')
urgent = [k for k in issues if messages.row_of(k).urgency == 'act_now']
bad = [k for k in urgent if aw.says(k) not in ('too_cold', 'act_now')]
print('act_now rows', len(urgent), 'of them not told as such:', bad or 'none')
print('texts of settings questions that change the line:', [k for k in issues if messages.row_of(k).group == 'settings' and aw.says(k) is not None] or 'none')
unused = [p for p in aw.SAYS if not any(k.startswith(p) for k in issues)]
print('words of the table no notice uses:', unused or 'none')

print('== 2. languages')
for lang, t in texts.items():
    miss = set(aw.STATES) ^ set(t['state'])
    print(lang, 'states', len(t['state']), 'missing or extra:', miss or 'none', '| longest', max((len(v), k) for k, v in t['state'].items()))

print('== 3. kinds of house, nothing wrong, in each mode; the room from the production rule of what the cold alarm can see')
KINDS = {
    'one zone, room sensor': {K.CONF_INDOOR_TEMP_ENTITY: 'sensor.r'},
    'one zone, listed rooms': {K.CONF_ROOM_TEMPERATURE_ENTITIES: ['sensor.a', 'sensor.b']},
    'two floors, both measured': {K.CONF_INDOOR_TEMP_ENTITY: 'sensor.r', K.CONF_TWO_ZONE_MODE: 'on', K.CONF_LOWER_FLOOR_TEMP_ENTITY: 'sensor.l'},
    'two floors, the lower modelled': {K.CONF_INDOOR_TEMP_ENTITY: 'sensor.r', K.CONF_TWO_ZONE_MODE: 'on'},
    'two floors, rooms listed, no group': {K.CONF_ROOM_TEMPERATURE_ENTITIES: ['sensor.a', 'sensor.b'], K.CONF_TWO_ZONE_MODE: 'on'},
    'no room sensor': {},
    'room sensor, pump off most of the day': {K.CONF_INDOOR_TEMP_ENTITY: 'sensor.r', K.CONF_QUIET_OFF_WINDOWS: '05:00-23:00'},
    'room sensor, a switch': {K.CONF_INDOOR_TEMP_ENTITY: 'sensor.r', K.CONF_HEAT_PUMP_SWITCH_ENTITY: 'switch.p'},
    'no power or heat meter': {K.CONF_INDOOR_TEMP_ENTITY: 'sensor.r', K.CONF_POWER_ENTITY: None},
    'no hot water': {K.CONF_INDOOR_TEMP_ENTITY: 'sensor.r', K.CONF_DHW_ENABLED: False},
}
for name, value in (('CONF_BUFFER_TANK_VOLUME', 500), ('CONF_WOOD_FURNACE_ENABLED', True), *(('CONF_MIXING_VALVE_MODE', v) for v in ('manual', 'smart_read', 'smart_write'))):
    KINDS[f"{name.removeprefix('CONF_').lower()} {value}"] = {K.CONF_INDOOR_TEMP_ENTITY: 'sensor.r', getattr(K, name): value}
MODES = ('auto', 'economy', 'comfort', 'boost', 'off')
faults = cases = 0
print(f'{"":38s}' + ''.join(f'{m:>19s}' for m in MODES) + f'{"away":>19s}{"first weeks":>19s}{"just started":>19s}')
for kind, conf in KINDS.items():
    conf = {K.CONF_POWER_ENTITY: 'sensor.p', **conf}
    meter = probe_install(conf); learns = meter.measured_power or meter.measured_heat     # the Health page's own rule (#2499)
    gap = notifier.cold_gap(EntryConfig.from_mapping(conf))
    measured = None if gap == 'cold_unwatched' else True
    base = {'measured': measured, 'notices': {gap: False} if gap else {}}
    row = []
    for m in MODES:
        row.append(aw.line(aw.Facts(solving=m in K.SOLVING_MODES, off=m == 'off', planned=m in K.SOLVING_MODES, **base)).state)
    row.append(aw.line(aw.Facts(away=True, **base)).state)
    row.append(aw.line(aw.Facts(learned=not learns, **base)).state)
    row.append(aw.line(aw.Facts(planned=False, tried=False, **base)).state)
    faults += sum(s in aw.ASKS for s in row); cases += len(row)
    print(f'{kind:38s}' + ''.join(f'{s:>19s}' for s in row))
print(len(KINDS), 'kinds,', cases, 'healthy cases; that ask something of the owner:', faults)

print('== 4. the six recorded payloads of the gate: what the line reads from each, the plan given and not given')
for p in sorted((ROOT / 'tests' / 'golden').glob('coord_*.json')):
    d = json.loads(p.read_text('utf-8'))['data']
    silent = tuple(sorted({q.get('key') or q.get('input') or '?' for q in d.get('input_problems') or []}))
    weather = ('weather_entity',) if d.get('weather_forecast_stale_hours') is not None else ()
    kw = dict(solving=d['mode'] in K.SOLVING_MODES, off=d['mode'] == 'off', silent=silent + weather, away=bool(d.get('away_active')),
              measured=True if d.get('indoor_temperature') is not None else None,
              learned=bool(d.get('house_heat_loss_learned')))
    print(f'{p.stem:28s} mode {d["mode"]:8s} silent {silent + weather}',
          '| no plan, not tried:', aw.line(aw.Facts(planned=False, tried=False, **kw)).state, '| a plan:', aw.line(aw.Facts(**kw)).state)

print('== 5. all facts together: every state is reached, and "well" only when nothing asks')
seen, wrong, n = set(), 0, 0
for solving, off, heard, planned, tried, measured, silent, away, learned, note in itertools.product(
        (True, False), (True, False), (True, False), (True, False), (True, False), (True, False, None), ((), ('x',)), (True, False), (True, False),
        ({}, {'house_cold': True}, {'pump_fault_hold': True}, {'no_plan_after_start': False}, {'no_plan_after_start': True}, {'price_feed_stale': False}, {'solve_failures': False},
         {'setup_check_order': False}, {'freq_watchdog': True})):
    if off and solving: continue
    s = aw.line(aw.Facts(solving, off, heard, planned, tried, measured, silent, note, away, learned)).state
    n += 1; seen.add(s)
    blind = not heard or silent or measured is False or 'price_feed_stale' in note
    if s in ('well', 'learning', 'away') and (blind or measured is None or off or solving and not planned or {'house_cold', 'pump_fault_hold', 'solve_failures'} & set(note)): wrong += 1
    if s == 'starting' and 'no_plan_after_start' in note: wrong += 1     # Ignore must not turn 'no plan' back into 'starting'
    if s == 'off' and {'house_cold', 'pump_fault_hold'} & set(note): wrong += 1
print(n, 'combinations; states reached', len(seen), 'of', len(aw.STATES), '; a calm line over something that is wrong or unseen:', wrong)
